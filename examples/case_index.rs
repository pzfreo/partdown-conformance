//! Join the latest recorded judge marks to reviews and separate fallback probes.
use std::{collections::BTreeMap, fs};

// Keep one latest diagnostic per ID. These are not judge verdicts.
fn fallback_probes() -> BTreeMap<String, String> {
    let mut original = BTreeMap::new();
    for row in include_str!("../pilots/v3/outcomes.csv").lines().skip(1) {
        let fields: Vec<_> = row.split(',').collect();
        assert_eq!(&fields[1..5], &["3", "0.2.5", "build", "1"]);
        assert!(original.insert(fields[0], fields[7]).is_none());
    }
    assert_eq!(original.len(), 27);
    let mut latest = BTreeMap::new();
    for (group, previous, result) in [
        ("chamfers", "expected run_on", "expected face group"),
        ("drafts", "unsupported solid operation draft", "draft expects a named start or end cap"),
        ("shells", "expected open", "canonical shell measured"),
    ] {
        let data = fs::read_to_string(format!("pilots/v3/{group}-2e65.csv")).unwrap();
        for row in data.lines().skip(1) {
            let (id, details) = row.split_once(',').unwrap();
            let dir = match original.remove(id) {
                Some(diagnostic) => {
                    assert_eq!(diagnostic, previous, "{id}");
                    group
                }
                None => {
                    assert_eq!(group, "shells");
                    "remaining/shells"
                }
            };
            let src = fs::read_to_string(format!("pilots/v3/{dir}/{id}.part")).unwrap();
            assert_eq!(src.lines().next(), Some("partdown 3"));
            if group == "shells" {
                // The dimension and boundary checks are in tests/results.rs.
                assert_eq!(details.split(',').count(), 7);
            } else {
                assert_eq!(details, result);
            }
            let label = format!("0.2.5+2e65acf4 {result}");
            assert!(latest.insert(id.to_owned(), label).is_none());
        }
    }
    assert!(original.is_empty());
    assert_eq!(latest.len(), 32);
    latest
}

fn main() {
    let mut fallback = fallback_probes();
    let mut rows = BTreeMap::new();
    for entry in fs::read_dir("results").unwrap() {
        let dir = entry.unwrap().path();
        if !dir.is_dir() || !dir.file_name().unwrap().to_str().is_some_and(|name| {
            name.starts_with("pilot") || name.starts_with("round")
        }) {
            continue;
        }
        let group = dir.strip_prefix("results").unwrap().display();
        let mut marks = BTreeMap::new();
        for file in [
            "record.json",
            "retest/record.json",
            "sections/record.json",
            "curved/record.json",
            "assembly/record.json",
            "spheres/record.json",
            "radial/record.json",
            "straight/record.json",
            "visibility/record.json",
            "pole/record.json",
            "point-retest/record.json",
            "spindle/record.json",
            "membership/record.json",
            "residual/record.json",
            "residual-extra/record.json",
            "clipped/record.json",
            "axis/record.json",
            "rigid/record.json",
            "plane/record.json",
            "left/record.json",
            "side/record.json",
            "main30aa/record.json",
            "main2e65/record.json",
            "center/record.json",
            "tube/record.json",
            "tube/ranges/record.json",
            "tube/profiles/record.json",
            "tube/seams/record.json",
            "tube/chains/record.json",
            "tube/fillets/record.json",
            "tube/rims/record.json",
            "tube/crossings/record.json",
            "tube/rods/record.json",
            "tube/ends/record.json",
            "tube/queries/record.json",
            "tube/bounds/record.json",
            "tube/clearance/record.json",
            "tube/junctions/record.json",
            "tube/voids/record.json",
            "tube/pins/record.json",
            "tube/mixed/record.json",
            "parabolic/record.json",
            "single/record.json",
            "single/last/record.json",
            "one-wall/record.json",
            "one-wall/last/record.json",
            "closed-rim/record.json",
            "closing/record.json",
            "polygon/record.json",
            "translated/record.json",
            "translated/last/record.json",
            "tube-repeat/record.json",
            "tube-repeat/last/record.json",
            "main1ce7/pilot/record.json",
            "main1ce7/remaining/record.json",
        ] {
            if !dir.join(file).exists() {
                continue;
            }
            let data: serde_json::Value =
                serde_json::from_slice(&fs::read(dir.join(file)).unwrap()).unwrap();
            let version = data["kernel"]["version"].as_str().unwrap();

            let version = if matches!(file, "main2e65/record.json" | "center/record.json" | "tube/record.json" | "tube/ranges/record.json" | "tube/profiles/record.json" | "tube/seams/record.json" | "tube/chains/record.json" | "tube/fillets/record.json" | "tube/rims/record.json" | "tube/crossings/record.json" | "tube/rods/record.json" | "tube/ends/record.json" | "tube/queries/record.json" | "tube/bounds/record.json" | "tube/clearance/record.json" | "tube/junctions/record.json" | "tube/voids/record.json" | "tube/pins/record.json" | "tube/mixed/record.json" | "parabolic/record.json") {
                assert_eq!(version, "partup 0.2.5 / Quiddity 0.7.3");
                "partup 0.2.5+2e65acf4 / Quiddity 0.7.3"
            } else if matches!(file, "single/record.json" | "single/last/record.json" | "one-wall/record.json" | "one-wall/last/record.json" | "closed-rim/record.json" | "closing/record.json") {
                assert_eq!(version, "partup 0.2.6 / Quiddity 0.7.3");
                "partup 0.2.6+16b827ee / Quiddity 0.7.3"
            } else if file.starts_with("main1ce7/") {
                assert_eq!(version, "partup 0.2.7 / Quiddity 0.7.3");
                "partup 0.2.7+1ce74656 / Quiddity 0.7.3"
            } else if file == "main30aa/record.json" {
                assert_eq!(version, "partup 0.2.5 / Quiddity 0.7.3");
                "partup 0.2.5+30aa4c30 / Quiddity 0.7.3"
            } else {
                version
            };
            assert!(data["kernel"]["name"]
                .as_str()
                .unwrap()
                .contains("Partdown 2"));
            for case in data["cases"].as_array().unwrap() {
                let id = case["id"].as_str().unwrap();
                let old = marks.insert(
                    id.to_owned(),
                    (
                        version.to_owned(),
                        file,
                        case["outcome"].as_str().unwrap().to_owned(),
                    ),
                );
                assert_eq!(old.is_some(), file != "record.json", "{id}");
            }
        }
        let reviews = fs::read_to_string(dir.join("outcomes.csv")).unwrap();
        for line in reviews.lines().skip(1) {
            let fields: Vec<_> = line.split(',').collect();
            let [id, judge, review, evidence] = fields[..] else {
                panic!("{line}")
            };
            let (version, file, mark) = marks.remove(id).unwrap();
            assert_eq!(judge, mark);
            assert!(dir.join(evidence).is_file());
            let review = if review.is_empty() {
                "Under review"
            } else {
                review
            };
            let probe = fallback.remove(id).unwrap_or_default();
            if !probe.is_empty() {
                assert_eq!(judge, "unsupported");
                assert_eq!(review, "B - No public evidence either way");
            }
            let row = format!(
                "{id},2,{version},{judge},{review},{group}/{file},{group}/{evidence},{probe}"
            );
            assert_eq!(row.split(',').count(), 8);
            assert!(rows.insert(id.to_owned(), row).is_none());
        }
        assert!(marks.is_empty());
    }
    assert!(fallback.is_empty());
    println!("id,primary_language,worker,judge,review,record,evidence,v3_probe,family,request,programs,translation_gap");
    let inventory = std::env::args_os().nth(1).unwrap_or_else(|| "suite/inventory.csv".into());
    for line in fs::read_to_string(inventory)
        .unwrap()
        .lines()
        .skip(1)
    {
        let (id, details) = line.split_once(',').unwrap();
        println!("{},{details}", rows.remove(id).unwrap());
    }
    assert!(rows.is_empty());
}
