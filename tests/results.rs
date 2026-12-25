//! Check publication records without invoking a compiler or changing any verdict.
use std::{
    collections::{BTreeMap, BTreeSet},
    fs,
    path::Path,
};

#[test]
fn reviewed_outcomes_match_original_reports() {
    let inventory = fs::read_to_string("suite/inventory.csv").unwrap();
    let ids: BTreeSet<_> = inventory
        .lines()
        .skip(1)
        .map(|line| line.split_once(',').unwrap().0)
        .collect();
    assert_eq!(ids.len(), 5217);
    let mut recorded = BTreeSet::new();
    let mut totals = BTreeMap::new();
    for entry in fs::read_dir("results").unwrap() {
        let dir = entry.unwrap().path();
        if !dir.is_dir() {
            continue;
        }
        let selection = if dir == Path::new("results/pilot") {
            "pilot.ids".into()
        } else {
            dir.join("selection.ids")
        };
        let selection = fs::read_to_string(selection).unwrap();
        let mut latest = BTreeMap::new();
        if dir.join("retest/record.json").exists() {
            let repeated: serde_json::Value =
                serde_json::from_slice(&fs::read(dir.join("retest/record.json")).unwrap()).unwrap();
            let repeated_ids = fs::read_to_string(dir.join("retest/selection.ids")).unwrap();
            let repeated_cases = repeated["cases"].as_array().unwrap();
            assert_eq!(repeated_cases.len(), repeated_ids.lines().count());
            for (id, row) in repeated_ids.lines().zip(repeated_cases) {
                assert_eq!(id, row["id"]);
                assert!(latest.insert(id.to_string(), row.clone()).is_none());
            }
        }
        let data = fs::read(dir.join("record.json")).unwrap();
        let report: serde_json::Value = serde_json::from_slice(&data).unwrap();
        let cases = report["cases"].as_array().unwrap();
        assert_eq!(selection.lines().count(), cases.len());
        let csv = fs::read_to_string(dir.join("outcomes.csv")).unwrap();
        let mut lines = csv.lines();
        assert_eq!(lines.next(), Some("id,judge,outcome,evidence"));
        for (id, case) in selection.lines().zip(cases) {
            assert!(ids.contains(id) && recorded.insert(id.to_owned()), "{id}");
            assert_eq!(case["id"], id);
            let row = lines.next().unwrap().split(',').collect::<Vec<_>>();
            assert_eq!(row.len(), 4);
            assert_eq!(row[0], id);
            if let Some(new) = latest.remove(id) {
                assert_eq!(case["outcome"], "unsupported");
                assert_eq!(new["outcome"], row[1], "{id}");
            } else {
                assert_eq!(case["outcome"], row[1], "{id}");
            }
            assert!(dir.join(row[3]).is_file(), "{id}");
            match row[2] {
                "Pass" => assert_eq!(row[1], "pass", "{id}"),
                "PartUp issue" | "Partdown expressivity issue" => {
                    if row[1] == "pass" {
                        // Two empty intersections conceal the direction error confirmed below.
                        assert_eq!(row[2], "PartUp issue");
                        assert!(matches!(
                            id,
                            "revolutions-31f50c04e9e64412" | "revolutions-afea45e01d7dabc0"
                        ));
                        for op in ["a ∩ b", "moved a ∩ moved b"] {
                            let check = case["ops"]
                                .as_array()
                                .unwrap()
                                .iter()
                                .find(|x| x["op"] == op)
                                .unwrap();
                            assert_eq!(check["volume"], 0.0);
                        }
                    }
                    assert_ne!(row[3], "record.json", "{id}");
                }
                "" => continue, // Under investigation, no final outcome.
                other => panic!("unknown outcome {other} for {id}"),
            }
            *totals.entry(row[2].to_string()).or_insert(0usize) += 1;
        }
        assert!(lines.next().is_none());
        assert!(latest.is_empty());
    }
    eprintln!(
        "{totals:?}, awaiting review {}",
        ids.len() - totals.values().sum::<usize>()
    );
}

// Check the specific reason for #20 against the saved source. No STEP or
// compiler implementation is involved. A positive distance along a unit
// normal gives distinct planes. Identical axes imply parallel planes.
#[test]
fn rejected_lofts_have_parallel_distinct_planes() {
    let mut count = 0;
    for batch in ["pilot", "round1"] {
        for entry in fs::read_dir(format!("results/{batch}/lofts")).unwrap() {
            let source = fs::read_to_string(entry.unwrap().path()).unwrap();
            let planes: Vec<Vec<Vec<&str>>> = source
                .lines()
                .filter(|line| line.contains(" on place("))
                .map(|line| {
                    line.split('[')
                        .skip(1)
                        .map(|field| field.split_once(']').unwrap().0.split(", ").collect())
                        .collect()
                })
                .collect();
            assert_eq!(planes.len(), 2);
            let (a, b) = (&planes[0], &planes[1]);
            assert_eq!(&a[1..], &b[1..]);
            let height = b[0][0]
                .split_once(" + (")
                .unwrap()
                .1
                .split_once(')')
                .unwrap()
                .0;
            assert!(height.parse::<f64>().unwrap() > 0.0);
            for j in 0..3 {
                assert_eq!(b[0][j], format!("{} + ({height}) * ({})", a[0][j], a[1][j]));
            }
            let dot = |i: usize, j: usize| {
                (0..3)
                    .map(|k| a[i][k].parse::<f64>().unwrap() * a[j][k].parse::<f64>().unwrap())
                    .sum::<f64>()
            };
            assert!((dot(1, 1) - 1.).abs() < 1e-14);
            assert!((dot(2, 2) - 1.).abs() < 1e-14);
            assert!(dot(1, 2).abs() < 1e-14);
            assert!(source.contains("loft([plan0_0, plan0_1])"));
            count += 1;
        }
    }
    assert_eq!(count, 30);
}

#[test]
fn partial_turn_centroids_reverse_the_transverse_component() {
    for (folder, expected) in [("pilot4", 3), ("round4b", 20)] {
        let base = Path::new("results").join(folder);
        let report: serde_json::Value =
            serde_json::from_slice(&fs::read(base.join("record.json")).unwrap()).unwrap();
        let mut count = 0;
        for case in report["cases"].as_array().unwrap() {
            let id = case["id"].as_str().unwrap();
            if !id.starts_with("revolutions-")
                || case["a"]["angle"].as_f64().unwrap() == std::f64::consts::TAU
            {
                continue;
            }
            let path = base.join("moved").join(id);
            let centroid: [f64; 3] =
                serde_json::from_slice(&fs::read(path.with_extension("json")).unwrap()).unwrap();
            let source = fs::read_to_string(path.with_extension("part")).unwrap();
            let coords = |label: &str| -> [f64; 3] {
                let field = source
                    .split_once(label)
                    .unwrap()
                    .1
                    .split_once(']')
                    .unwrap()
                    .0;
                serde_json::from_str(&format!("{field}]")).unwrap()
            };
            let origin = coords("origin: ");
            let normal = coords("z: ");
            // In the XZ meridian the positive transverse axis is -normal.
            let transverse: f64 = (0..3).map(|i| (origin[i] - centroid[i]) * normal[i]).sum();
            let initial = case["ops"][0]["centroid"][1].as_f64().unwrap();
            assert!(initial > 0. && transverse < 0., "{id}");
            assert!((transverse + initial).abs() < 1e-7, "{id}");
            count += 1;
        }
        assert_eq!(count, expected);
    }
}

#[test]
fn paired_reports_retain_both_marks_and_hashes() {
    for batch in [
        "round2",
        "pilot4",
        "pilot4/before-correction",
        "round4b",
        "round8",
    ] {
        let read = |name: &str| -> serde_json::Value {
            serde_json::from_slice(&fs::read(format!("results/{batch}/{name}.json")).unwrap())
                .unwrap()
        };
        let primary = read("record");
        let second = read("occt");
        let comparison = read("comparison");
        let misses: Vec<_> = primary["cases"]
            .as_array()
            .unwrap()
            .iter()
            .filter(|c| c["outcome"] == "fail")
            .collect();
        assert_eq!(misses.len(), second["cases"].as_array().unwrap().len());
        assert_eq!(misses.len(), comparison["cases"].as_array().unwrap().len());
        for (i, a) in misses.iter().enumerate() {
            let b = &second["cases"][i];
            let row = &comparison["cases"][i];
            assert_eq!(a["id"], b["id"]);
            assert_eq!(a["id"], row["id"]);
            for key in ["outcome", "result", "why"] {
                assert_eq!(a[key], row["quiddity"][key]);
                assert_eq!(b[key], row["occt"][key]);
            }
            assert_eq!(
                row["marks_differ"],
                a["outcome"] != b["outcome"] || a["result"] != b["result"]
            );
            assert_eq!(row["reasons_differ"], a["why"] != b["why"]);
            let exports = row["exports"].as_object().unwrap();
            assert!(!exports.is_empty());
            for file in exports.values() {
                let hash = file["sha256"].as_str().unwrap();
                assert!(hash.len() == 64 && hash.bytes().all(|c| c.is_ascii_hexdigit()));
                assert!(file.get("quiddity").is_some() && file.get("occt").is_some());
            }
        }
    }
}

#[test]
fn direct_step_rejections_keep_original_inputs() {
    use sha2::{Digest, Sha256};
    let digest = |path: &Path| {
        Sha256::digest(fs::read(path).unwrap())
            .iter()
            .map(|b| format!("{b:02x}"))
            .collect::<String>()
    };
    let mut counts = [0; 3];
    for batch in ["pilot6", "round6", "pilot7", "round7"] {
        let base = Path::new("results").join(batch);
        let report: serde_json::Value =
            serde_json::from_slice(&fs::read(base.join("record.json")).unwrap()).unwrap();
        let cases = report["cases"].as_array().unwrap();
        let hashes = fs::read_to_string(base.join("sources.csv")).unwrap();
        assert_eq!(cases.len() + 1, hashes.lines().count());
        for (case, line) in cases.iter().zip(hashes.lines().skip(1)) {
            let cols: Vec<_> = line.split(',').collect();
            let [id, fixture, program] = cols[..] else {
                panic!("bad input manifest")
            };
            assert_eq!(case["id"], id);
            assert_eq!(case["outcome"], "unsupported");
            let op = case["ops"].as_array().unwrap().last().unwrap();
            assert_eq!(
                op["error"],
                "unsupported: PartUp declined source: expected sibling .part file: input.step"
            );
            let source = Path::new("suite/cases").join(id);
            let roundtrip = id.starts_with("chain-round-trip");
            let name = if roundtrip {
                "step-02.part"
            } else {
                "read.part"
            };
            assert_eq!(digest(&source.join(name)), program);
            if roundtrip {
                assert_eq!(case["ops"][1]["outcome"], "done");
                assert_eq!(op["op"], "2 write_step+read_step");
                assert!(fixture.len() == 64 && fixture.bytes().all(|b| b.is_ascii_hexdigit()));
                counts[0] += 1;
            } else {
                assert_eq!(op["op"], "read_step");
                let index: serde_json::Value =
                    serde_json::from_slice(&fs::read(source.join("index.json")).unwrap()).unwrap();
                let path = if let Some(path) = index["external_input"].as_str() {
                    counts[1] += 1;
                    assert!(path.starts_with("upstream/nist/"));
                    Path::new(path).to_owned()
                } else {
                    counts[2] += 1;
                    source.join("input.step")
                };
                assert_eq!(digest(&path), fixture, "{id}");
            }
        }
    }
    assert_eq!(counts, [20, 33, 110]);
}
