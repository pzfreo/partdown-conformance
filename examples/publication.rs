//! Read-only accounting. Never select cases for execution from a hold register.
use partdown_corpus::clauses::differences;
use serde_json::Value;
use std::{
    collections::{BTreeMap, BTreeSet},
    fs,
};

fn records(path: &str) -> (bool, Vec<Value>) {
    let mut data: Value = serde_json::from_slice(&fs::read(path).unwrap()).unwrap();
    if data["kernel"]["version"] == "partup 0.2.7 / Quiddity 0.7.3"
        || path.starts_with("pilots/v027/")
    {
        assert_eq!(data["suite"], "3.1.1");
        assert_eq!(data["contract"], "3.1.1");
        assert_eq!(data["tolerance"], 1e-7);
    }
    if path.starts_with("pilots/v027/") {
        assert_eq!(data["kernel"]["version"], "partup 0.2.7 / Quiddity 0.7.3");
    }
    (
        data["kernel"]["version"] == "partup 0.2.7 / Quiddity 0.7.3",
        std::mem::take(data["cases"].as_array_mut().unwrap()),
    )
}

fn failed(row: &Value) -> String {
    row["checks"]
        .as_array()
        .unwrap()
        .iter()
        .filter(|check| check["ok"] == false)
        .map(|check| check["clause"].as_str().unwrap())
        .collect::<Vec<_>>()
        .join(" ")
}

fn issue(row: &Value) -> &'static str {
    match row["family"].as_str().unwrap() {
        "inscribed" | "line-contact" => "113",
        "lofts-smooth" => "114",
        "fillet-crowned-bar-on-a-hub-in-two-calls" => "135",
        family => panic!("Review issue attribution for {family}"),
    }
}

type Evidence = BTreeMap<String, (String, Value)>;

fn second_opinions() -> Evidence {
    let mut opinions = BTreeMap::new();
    for prefix in ["pilots/v027", "pilots/v027/confirm"] {
        let path = format!("{prefix}/occt.json");
        let data: Value = serde_json::from_slice(&fs::read(&path).unwrap()).unwrap();
        assert_eq!(
            data["kernel"]["version"],
            "partup 0.2.7 / OCCT 7.8.1 (Gauss-Kronrod)"
        );
        assert_eq!(data["suite"], "3.1.1");
        assert_eq!(data["contract"], "3.1.1");
        assert_eq!(data["tolerance"], 1e-7);
        for row in data["cases"].as_array().unwrap() {
            let id = row["id"].as_str().unwrap().to_owned();
            assert!(opinions.insert(id, (path.clone(), row.clone())).is_none());
        }
    }
    opinions
}

fn confirmations() -> Evidence {
    let mut retests = BTreeMap::new();
    for name in [
        "record",
        "confirm/record",
        "invalid/pilot",
        "invalid/remaining",
        "rejections/pilot",
        "rejections/remaining",
        "limits/pilot",
        "fillet-limits/repeat",
        "fillet-limits/remaining",
        "curved-refusals/repeat",
        "curved-refusals/remaining",
        "curved-refusals/confirmed",
        "positive/pilot",
        "positive/remaining",
    ] {
        for c in records(&format!("pilots/v027/{name}.json")).1 {
            let id = c["id"].as_str().unwrap().to_owned();
            assert!(
                retests
                    .insert(id, (format!("pilots/v027/{name}.json"), c))
                    .is_none()
            );
        }
    }
    retests
}

fn verify_retest(id: &str, c: &Value, new: &Value) {
    for key in [
        "family",
        "test",
        "kind",
        "asset",
        "asset_step",
        "a",
        "b",
        "feature",
        "file",
        "outcome",
        "result",
    ] {
        assert_eq!(c[key], new[key], "{id} {key}");
    }
    let changes = differences(c, new).unwrap();
    // Only the lofts gained a STEP round trip relative to their ledger records.
    if c["family"] == "lofts-smooth" {
        assert_eq!(changes.len(), 1, "{id}");
        let extra = new["checks"]
            .as_array()
            .unwrap()
            .iter()
            .find(|x| x["clause"] == "B17")
            .unwrap();
        assert_eq!(extra["ok"], true);
        assert_eq!(changes[0]["clause"], "B17");
        assert!(changes[0]["quiddity"].is_null());
    } else {
        assert!(changes.is_empty(), "{id}: {changes:?}");
    }
}

fn release_row(
    current: &Value,
    kind: &str,
    ledger: &str,
    source: &str,
    ticket: &str,
    opinions: &mut Evidence,
) -> String {
    let id = current["id"].as_str().unwrap();
    let mut fields = vec![
        id.to_owned(),
        kind.into(),
        ledger.into(),
        source.to_owned(),
        current["result"].as_str().unwrap().to_owned(),
        failed(current),
        ticket.into(),
    ];
    if ticket == "114" {
        let (other_path, other) = opinions.remove(id).unwrap();
        for key in ["a", "b", "feature", "asset", "family", "test"] {
            assert_eq!(current[key], other[key], "{id} {key}");
        }
        let differences = differences(current, &other).unwrap();
        let clauses = differences
            .iter()
            .map(|x| x["clause"].as_str().unwrap())
            .collect::<Vec<_>>()
            .join(" ");
        for mark in [current, &other] {
            assert!(failed(mark).split_whitespace().any(|k| k == "Q7"));
        }
        fields.extend([
            other_path,
            other["result"].as_str().unwrap().to_owned(),
            failed(&other),
            clauses,
        ]);
    } else {
        assert_ne!(current["outcome"], "fail", "missing opinion for {id}");
        fields.extend([
            String::new(),
            if ticket.is_empty() {
                "not requested"
            } else {
                "no final STEP"
            }
            .into(),
            String::new(),
            String::new(),
        ]);
    }
    assert!(fields.iter().all(|s| !s.contains([',', '\n', '"'])));
    fields.join(",")
}

fn main() {
    let mut release = BTreeMap::new();
    let mut opinions = second_opinions();
    let mut retests = confirmations();
    let overlap = include_str!("../evidence/holds/lead-overlap.csv");
    let mut held = BTreeSet::new();
    for row in overlap.lines().skip(1) {
        let (id, _) = row.split_once(',').unwrap();
        assert!(held.insert(id));
    }
    assert_eq!(held.len(), 21);
    assert!(
        held.iter().all(|id| !retests.contains_key(*id)),
        "review held retest"
    );
    let mut recovered = BTreeSet::new();
    let mut seen = BTreeSet::new();
    let mut reports = BTreeMap::new();
    let mut counts = [[0usize; 3]; 6];
    for line in include_str!("../results/cases.csv").lines().skip(1) {
        let f: Vec<_> = line.split(',').collect();
        assert_eq!(f.len(), 12);
        let id = f[0];
        assert!(seen.insert(id));
        reports
            .entry(f[5])
            .or_insert_with(BTreeMap::new)
            .insert(id, (f[3], f[4], f[2]));
    }
    assert_eq!(seen.len(), 5217);
    for (path, mut entries) in reports {
        let (on_release, cases) = records(&format!("results/{path}"));
        for c in cases {
            let id = c["id"].as_str().unwrap();
            let Some((mark, review, c_version)) = entries.remove(id) else {
                continue;
            };
            assert_eq!(c["outcome"], mark, "{id}");
            let index = match (review, mark, c["result"].as_str().unwrap()) {
                ("Pass", "pass", "1e-7") => 0,
                ("Pass", "pass", "refused-as-required") => 1,
                ("Pass", "pass", "refused-as-allowed") => 2,
                ("PartUp issue", _, _) => 3,
                ("B - No public evidence either way", _, _) => 4,
                _ => panic!("Review the new category for {id}"),
            };
            // The later main wheel prints the same CLI version as the tag.
            // Keep the release evidence tied to the earlier native-cylinder
            // record, and count the new mark only in the mixed-build ledger.
            let tagged = on_release && c_version == "partup 0.2.7 / Quiddity 0.7.3";
            let repeat = retests.remove(id);
            let fixed = path.contains("/main1ce7/") && repeat.is_some();
            if matches!(index, 1..=3) {
                assert!(
                    repeat.is_some()
                        || (on_release && c_version == "partup 0.2.7 / Quiddity 0.7.3"),
                    "missing 0.2.7 refusal or issue evidence for {id}"
                );
            }
            if let Some((_, new)) = &repeat {
                if fixed {
                    assert_eq!(index, 0);
                    assert_eq!(issue(new), "135");
                    assert_eq!(new["outcome"], "unsupported");
                    assert!(recovered.insert(id.to_owned()));
                    let prior = records("results/round43/tube/junctions/record.json").1
                        .into_iter().find(|p| p["id"] == id).unwrap();
                    verify_retest(id, &prior, new);
                    for key in ["a", "b", "family", "test"] {
                        assert_eq!(prior[key], c[key], "{id} {key}");
                    }
                } else {
                    verify_retest(id, &c, new);
                }
            }
            if repeat.is_some() || tagged {
                assert!(!held.contains(id), "held ID in release index: {id}");
                let ledger = format!("results/{path}");
                let (kind, source, current) = match &repeat {
                    Some((source, row)) => ("retest", source, row),
                    None => ("ledger", &ledger, &c),
                };
                let ticket = if index == 3 || fixed { issue(current) } else { "" };
                let row = release_row(current, kind, &ledger, source, ticket, &mut opinions);
                assert!(release.insert(id.to_owned(), row).is_none());
            }
            let flags = [1, held.remove(id) as usize, repeat.is_some() as usize];
            for i in [index, 5] {
                for (sum, n) in counts[i].iter_mut().zip(flags) {
                    *sum += n;
                }
            }
        }
        assert!(entries.is_empty(), "{path}");
    }
    assert_eq!(recovered, include_str!("../pilots/cylinders/junctions/declined.ids")
        .lines().map(str::to_owned).collect());
    assert!(held.is_empty() && retests.is_empty());
    assert!(opinions.is_empty());
    if std::env::args().nth(1).as_deref() == Some("--cases") {
        println!(
            "id,source,ledger_record,quiddity_record,quiddity_result,quiddity_failed,partup_issue,occt_record,occt_result,occt_failed,clauses_differing"
        );
        for row in release.values() {
            println!("{row}");
        }
        return;
    }
    println!("| Recorded result | All IDs | Priority overlap | 0.2.7 retest |");
    println!("|---|---:|---:|---:|");
    for (name, [n, h, r]) in [
        "Pass at 1e-7",
        "Required refusal passed",
        "Permitted refusal passed",
        "PartUp issue",
        "Open evidence question (B)",
        "Total",
    ]
    .into_iter()
    .zip(counts)
    {
        println!("| {name} | {n} | {h} | {r} |");
    }
}
