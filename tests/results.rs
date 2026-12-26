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
        for kind in [
            "retest",
            "sections",
            "curved",
            "assembly",
            "spheres",
            "radial",
            "straight",
            "visibility",
            "pole",
            "point-retest",
            "spindle",
            "membership",
            "residual",
            "residual-extra",
            "clipped",
            "axis",
            "rigid",
            "plane",
            "left",
            "side",
            "main30aa",
            "main2e65",
            "center",
            "tube",
            "tube/ranges",
            "tube/profiles",
            "tube/seams",
        ] {
            let retry = dir.join(kind);
            if !retry.join("record.json").exists() {
                continue;
            }
            let repeated: serde_json::Value =
                serde_json::from_slice(&fs::read(retry.join("record.json")).unwrap()).unwrap();
            let repeated_ids = fs::read_to_string(retry.join("selection.ids")).unwrap();
            let repeated_cases = repeated["cases"].as_array().unwrap();
            assert_eq!(repeated_cases.len(), repeated_ids.lines().count());
            for (id, row) in repeated_ids.lines().zip(repeated_cases) {
                assert_eq!(id, row["id"]);
                if let Some(previous) = latest.insert(id.to_string(), row.clone()) {
                    if kind == "center" {
                        assert_eq!(previous["a"], row["a"]);
                        assert_eq!(previous["test"], row["test"]);
                        assert_eq!(row["family"], "self-crossing-curved-profiles");
                        assert_eq!(row["outcome"], "pass");
                        assert_eq!(row["result"], "refused-as-required");
                        assert_eq!(row["checks"][0]["clause"], "B18");
                        assert!(row["checks"][0]["detail"].as_str().unwrap().starts_with(
                            "refused, invalid: invalid input: the region crosses itself"
                        ));
                        continue;
                    }
                    if kind == "main2e65" {
                        assert!(matches!(
                            previous["outcome"].as_str(),
                            Some("unsupported" | "refused")
                        ));
                        for key in ["a", "b", "test", "family", "feature"] {
                            assert_eq!(previous[key], row[key]);
                        }
                        continue;
                    }
                    if kind == "main30aa" {
                        assert_eq!(previous["outcome"], "refused");
                        assert_eq!(row["outcome"], "pass");
                        for key in ["a", "b", "test", "family", "feature"] {
                            assert_eq!(previous[key], row[key]);
                        }
                        continue;
                    }
                    assert!(matches!(kind, "radial" | "straight" | "visibility"));
                    assert_eq!(previous["a"], row["a"]);
                    assert_eq!(previous["test"], row["test"]);
                    if kind == "visibility" {
                        assert_eq!(previous["family"], "projections");
                        let was_miss = include_str!("../pilots/visibility/selection.ids")
                            .lines()
                            .any(|s| s == id);
                        assert_eq!(previous["outcome"], if was_miss { "fail" } else { "pass" });
                    } else {
                        assert_eq!(previous["outcome"], "fail");
                    }
                    assert_eq!(row["outcome"], "pass");
                }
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
                if dir.join("main30aa/selection.ids").is_file()
                    && fs::read_to_string(dir.join("main30aa/selection.ids"))
                        .unwrap()
                        .lines()
                        .any(|s| s == id)
                {
                    for key in ["a", "b", "test", "family", "feature"] {
                        assert_eq!(case[key], new[key], "{id} {key}");
                    }
                    let build = ["center", "main2e65", "main30aa"]
                        .into_iter()
                        .find(|kind| {
                            let ids = dir.join(kind).join("selection.ids");
                            ids.exists()
                                && fs::read_to_string(ids).unwrap().lines().any(|s| s == id)
                        })
                        .unwrap();
                    if row[1] == "pass" {
                        assert_eq!(row[3], format!("{build}/record.json"));
                        assert_eq!(row[2], "Pass");
                        assert!(matches!(
                            new["result"].as_str(),
                            Some("1e-7" | "refused-as-required")
                        ));
                    } else {
                        assert_eq!(row[2], "PartUp issue");
                        assert_eq!(row[3], format!("../{build}.md"));
                    }
                } else if id.starts_with("part-insert-")
                    || id.starts_with("part-gear-helical-left-")
                {
                    assert_eq!(case["outcome"], "unsupported");
                    for key in ["a", "b", "test", "family"] {
                        assert_eq!(case[key], new[key]);
                    }
                } else if row[3] == "../../pilots/cylinders/contact/README.md" {
                    for key in ["a", "b", "family", "test"] {
                        assert_eq!(case[key], new[key]);
                    }
                    assert_eq!(case["outcome"], "pass");
                    assert_eq!(row[2], "PartUp issue");
                    assert!(matches!(row[1], "unsupported" | "refused"));
                    assert!(new["why"].as_str().unwrap().contains(
                        "cannot export a retraced planar inner wire at a non-manifold contact"
                    ));
                } else if matches!(
                    row[3],
                    "tube/record.json"
                        | "tube/ranges/record.json"
                        | "tube/profiles/record.json"
                        | "tube/seams/record.json"
                ) {
                    for key in ["a", "b", "family", "test"] {
                        assert_eq!(case[key], new[key]);
                    }
                    assert_eq!(case["outcome"], "pass");
                    assert_eq!(new["result"], "1e-7");
                    assert_eq!(&row[1..3], &["pass", "Pass"]);
                } else if row[3] == "side/record.json" {
                    assert_eq!(case["outcome"], "unsupported");
                    assert_eq!(case["family"], "offset-faces");
                    for key in ["a", "b", "test", "family", "feature"] {
                        assert_eq!(case[key], new[key]);
                    }
                    assert_eq!(new["result"], "1e-7");
                    assert_eq!(&row[1..3], &["pass", "Pass"]);
                } else if case["family"] == "splits" {
                    assert_eq!(case["outcome"], "unsupported");
                    for key in ["a", "b", "test", "family"] {
                        assert_eq!(case[key], new[key]);
                    }
                } else if row[3] == "axis/record.json" {
                    assert_eq!(case["outcome"], "unsupported");
                    for key in ["a", "b", "test", "family"] {
                        assert_eq!(case[key], new[key]);
                    }
                    assert_eq!(new["result"], "refused-as-required");
                    assert_eq!(new["checks"][0]["clause"], "B18");
                    assert_eq!(
                        new["checks"][0]["detail"],
                        "refused, invalid: kernel: invalid input: revolve axis crosses the profile"
                    );
                    assert_eq!(&row[1..3], &["pass", "Pass"]);
                } else if row[3] == "clipped/record.json" {
                    assert_eq!(case["outcome"], "unsupported");
                    assert_eq!(case["family"], "fillet-groove-mouth");
                    for key in ["a", "b", "test", "feature"] {
                        assert_eq!(case[key], new[key]);
                    }
                    assert_eq!(new["result"], "1e-7");
                    assert_eq!(new["ops"][0]["op"], "fillet");
                    assert_eq!(&row[1..3], &["pass", "Pass"]);
                } else if matches!(
                    row[3],
                    "residual/record.json" | "residual-extra/record.json"
                ) {
                    assert_eq!(
                        case["outcome"],
                        if dir.ends_with("round74") || dir.ends_with("round85") {
                            "timeout"
                        } else {
                            "fail"
                        }
                    );
                    for key in ["a", "b", "test", "family", "feature"] {
                        assert_eq!(case[key], new[key]);
                    }
                    assert_eq!(new["result"], "1e-7");
                    assert_eq!(new["outcome"], "pass");
                    assert_eq!(&row[1..3], &["pass", "Pass"]);
                } else if row[3] == "membership/record.json" {
                    let clause = if id.starts_with("fillet-") || id.starts_with("chamfer-") {
                        "B15"
                    } else {
                        "B9"
                    };
                    let checks = new["checks"]
                        .as_array()
                        .unwrap()
                        .iter()
                        .filter(|v| v["clause"] == clause)
                        .collect::<Vec<_>>();
                    assert_eq!(checks.len(), if clause == "B15" { 2 } else { 1 });
                    assert!(checks.iter().all(|v| v["ok"] == true));
                    assert_eq!(case["outcome"], "fail");
                    for key in ["a", "b", "test", "family", "feature"] {
                        assert_eq!(case[key], new[key]);
                    }
                    assert_eq!(new["result"], "1e-7");
                    assert!(
                        include_str!("../pilots/membership/selection.ids")
                            .lines()
                            .any(|s| s == id)
                    );
                } else if dir.join("spindle/selection.ids").is_file() {
                    assert_eq!(case["outcome"], "fail");
                    for key in ["a", "b", "test", "family", "feature"] {
                        assert_eq!(case[key], new[key]);
                    }
                    assert_eq!(new["result"], "1e-7");
                    assert_eq!(row[3], "spindle/record.json");
                } else if dir.join("pole/selection.ids").is_file() {
                    assert_eq!(case["outcome"], "fail");
                    for key in ["a", "b", "test", "family", "feature"] {
                        assert_eq!(case[key], new[key]);
                    }
                    assert_eq!(new["result"], "1e-7");
                    let source = if include_str!("../pilots/pole-points/selection.ids")
                        .lines()
                        .any(|s| s == id)
                    {
                        "point-retest/record.json"
                    } else {
                        "pole/record.json"
                    };
                    assert_eq!(row[3], source);
                } else if dir.ends_with("round8") {
                    assert_eq!(case["outcome"], "unsupported");
                } else if dir.join("outcomes-before-drawings.csv").is_file() {
                    assert_eq!(case["outcome"], "unsupported");
                    assert!(
                        case["family"] == "assemblies"
                            || case["family"] == "projections"
                            || case["family"] == "displays"
                            || id.starts_with("sections-")
                    );
                    assert_eq!(case["family"], new["family"]);
                    assert_eq!(case["a"], new["a"]);
                    assert_eq!(case["test"], new["test"]);
                    assert!(fs::read_to_string(dir.join("outcomes-before-drawings.csv")).unwrap().lines().any(|l| l==format!("{id},unsupported,Harness measurement pending,../measurements.md")));
                    assert_eq!(row[2], if new["outcome"] == "pass" { "Pass" } else { "" });
                } else if dir.join("outcomes-before-placement.csv").is_file() {
                    assert_eq!(case["outcome"], "unsupported");
                    assert_eq!(new["family"], case["family"]);
                    assert_eq!(new["a"], case["a"]);
                    assert_eq!(new["b"], case["b"]);
                    let old =
                        fs::read_to_string(dir.join("outcomes-before-placement.csv")).unwrap();
                    assert!(
                        old.lines()
                            .any(|l| l.starts_with(&format!("{id},unsupported,B - ")))
                    );
                    if case["family"] == "transforms" {
                        assert_eq!(case["matrix"], new["matrix"]);
                        assert_eq!(row[3], "../pilot86/README.md");
                    } else if id.starts_with("chain-") || id.starts_with("mirror-joins-") {
                        assert_eq!(row[2], "Pass");
                        assert_eq!(new["result"], "1e-7");
                    } else {
                        assert_eq!(case["family"], "transform-limits");
                        assert_eq!(new["outcome"], "unsupported");
                    }
                } else if dir.join("outcomes-before-normals.csv").is_file() {
                    assert_eq!(case["outcome"], "pass");
                    assert_eq!(case["family"], new["family"]);
                    assert_eq!(case["a"], new["a"]);
                    assert_eq!(case["b"], new["b"]);
                    assert_eq!(case["feature"], new["feature"]);
                    let prior =
                        fs::read_to_string(dir.join("outcomes-before-normals.csv")).unwrap();
                    assert!(
                        prior
                            .lines()
                            .any(|old| old.starts_with(&format!("{id},pass,{},", row[2])))
                    );
                    if case["family"] == "lofts-smooth" {
                        assert_eq!(new["outcome"], "fail");
                        assert_eq!(row[2], "B - No public evidence either way");
                        assert_eq!(row[3], format!("joins/{id}.json"));
                    } else {
                        assert_eq!(new["outcome"], "pass");
                        assert_eq!(row[3], "retest/record.json");
                    }
                } else {
                    let previous = fs::read_to_string(dir.join("outcomes-0.2.4.csv")).unwrap();
                    let old = previous
                        .lines()
                        .find(|line| line.split(',').next() == Some(id))
                        .unwrap();
                    let fields: Vec<_> = old.split(',').collect();
                    assert_eq!(case["outcome"], fields[1]);
                    assert_eq!(fields[2], "PartUp issue");
                    assert_eq!(case["family"], new["family"]);
                    assert_eq!(case["a"], new["a"]);
                    assert_eq!(case["feature"], new["feature"]);
                    if row[2] == "Pass" {
                        assert_eq!(row[3], "retest/record.json");
                    }
                }
                assert_eq!(new["outcome"], row[1], "{id}");
            } else {
                assert_eq!(case["outcome"], row[1], "{id}");
            }
            assert!(dir.join(row[3]).is_file(), "{id}");
            match row[2] {
                "Pass" => assert_eq!(row[1], "pass", "{id}"),
                "PartUp issue"
                | "A - Documented language limit"
                | "B - No public evidence either way"
                | "C - Translator gap" => {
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
                "Harness measurement pending" => {
                    assert_eq!(row[1], "unsupported");
                    assert_eq!(row[3], "../measurements.md");
                }
                "" => continue, // Under investigation, no final outcome.
                other => panic!("unknown outcome {other} for {id}"),
            }
            *totals.entry(row[2].to_string()).or_insert(0usize) += 1;
        }
        assert!(lines.next().is_none());
        assert!(latest.is_empty());
    }
    for id in include_str!("../evidence/discovery/syntax-audit/legacy-cylinder-inputs.ids").lines()
    {
        assert!(recorded.contains(id), "{id}");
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
            let fixed: [f64; 3] = serde_json::from_slice(
                &fs::read(base.join("retest/moved").join(id).with_extension("json")).unwrap(),
            )
            .unwrap();
            let now: f64 = (0..3).map(|i| (origin[i] - fixed[i]) * normal[i]).sum();
            assert!((now - initial).abs() < 1e-7, "{id}");
            count += 1;
        }
        assert_eq!(count, expected);
    }
}

#[test]
fn paired_reports_retain_both_marks_and_hashes() {
    let folders = fs::read_dir("results")
        .unwrap()
        .map(|entry| entry.unwrap().path())
        .filter(|path| path.is_dir())
        .chain(
            [
                "pilot4/before-correction",
                "../pilots/main30aa/reader",
                "pilot44/retest",
                "round44/retest",
            ]
            .map(|batch| Path::new("results").join(batch)),
        );
    for folder in folders {
        let read = |name: &str| -> serde_json::Value {
            serde_json::from_slice(&fs::read(folder.join(format!("{name}.json"))).unwrap()).unwrap()
        };
        let primary = read("record");
        let misses: Vec<_> = primary["cases"]
            .as_array()
            .unwrap()
            .iter()
            .filter(|c| c["outcome"] == "fail" || c["outcome"] == "timeout")
            .collect();
        if misses.is_empty() {
            continue;
        }
        let second = read("occt");
        let comparison = read("comparison");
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
        let updated = fs::read_to_string(base.join("retest/sources.csv")).unwrap();
        assert_eq!(updated.lines().count(), hashes.lines().count());
        for ((case, line), repeat) in cases
            .iter()
            .zip(hashes.lines().skip(1))
            .zip(updated.lines().skip(1))
        {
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
            if roundtrip {
                let parts: Vec<_> = repeat.split(',').collect();
                assert_eq!(parts.len(), 3);
                assert_eq!(parts[0], id);
                assert_eq!(parts[2], program);
                assert!(parts[1].len() == 64 && parts[1].bytes().all(|b| b.is_ascii_hexdigit()));
            } else {
                assert_eq!(line, repeat, "{id}");
            }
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

fn recorded_cases(batch: &str) -> Vec<serde_json::Value> {
    let report: serde_json::Value =
        serde_json::from_slice(&fs::read(format!("results/{batch}/record.json")).unwrap()).unwrap();
    report["cases"].as_array().unwrap().clone()
}

#[test]
fn missing_profile_evidence_matches_requested_parameters() {
    let mut counts = [0; 5];
    for case in ["pilot14", "round14"].into_iter().flat_map(recorded_cases) {
        assert_eq!(case["outcome"], "unsupported");
        let seg = &case["a"]["profile"][0][0];
        if let Some(curve) = seg.get("spline") {
            let degree = curve["degree"].as_u64().unwrap() as usize;
            assert!((1..=3).contains(&degree));
            let ctrl = curve["ctrl"].as_array().unwrap();
            let knots = curve["knots"].as_array().unwrap();
            assert_eq!(knots.len(), ctrl.len() + degree + 1);
            assert_eq!(&ctrl[..degree], &ctrl[ctrl.len() - degree..]);
            counts[degree - 1] += 1;
            assert_eq!(
                case["why"],
                "making an operand: unsupported: periodic control spline"
            );
        } else {
            let w = seg["conic"]["w"].as_f64().unwrap();
            assert!(w >= 1.);
            counts[if w == 1. { 3 } else { 4 }] += 1;
            assert_eq!(
                case["why"],
                "making an operand: unsupported: rational conic"
            );
        }
    }
    assert_eq!(counts, [6, 3, 60, 6, 6]);
}

#[test]
fn requested_edits_require_more_than_region_offsets_or_equal_bevels() {
    let mut counts = [0; 3];
    for case in ["pilot17", "round17"].into_iter().flat_map(recorded_cases) {
        let edit = &case["feature"];
        assert_eq!(case["outcome"], "unsupported");
        assert!(case["ops"].as_array().unwrap().is_empty());
        let points = edit["points"].as_array().unwrap();
        let size = edit["size"].as_f64().unwrap();
        match edit["act"].as_str().unwrap() {
            "offset" => {
                assert!(points.is_empty() && size > 0.);
                counts[0] += 1;
            }
            "offset_faces" => {
                assert!(!points.is_empty() && size != 0.);
                counts[1] += 1;
            }
            "chamfer_two" => {
                assert_eq!(points.len(), 2);
                assert_ne!(size, edit["radii"][0].as_f64().unwrap());
                counts[2] += 1;
            }
            op => panic!("unexpected request {op}"),
        }
    }
    assert_eq!(counts, [30; 3]);
}

#[test]
fn shell_witness_is_in_the_planar_cap() {
    let mut count = 0;
    for case in ["pilot18", "round18b"].into_iter().flat_map(recorded_cases) {
        if case["family"] != "shelled-rounds" {
            continue;
        }
        let stock = &case["a"];
        assert_eq!(stock["kind"], "extrude");
        let segments = stock["profile"][0].as_array().unwrap();
        let radius = segments[0]["arc"]["radius"].as_f64().unwrap();
        let width = segments[3]["line"][0][0].as_f64().unwrap();
        let depth = segments[5]["line"][0][1].as_f64().unwrap();
        let height = stock["height"].as_f64().unwrap();
        let point = &case["feature"]["points"][0];
        assert!(radius > 0. && radius < width.min(depth) / 2.);
        for (i, expected) in [width / 2., depth / 2., height].into_iter().enumerate() {
            assert!((point[i].as_f64().unwrap() - expected).abs() < 1e-12);
        }
        assert_eq!(case["outcome"], "refused");
        let calls = case["ops"].as_array().unwrap();
        assert_eq!(calls.len(), 2);
        for call in calls {
            assert_eq!(
                call["error"],
                "failed: kernel: missing planar shell opening at witness"
            );
        }
        count += 1;
    }
    assert_eq!(count, 24);
}

#[test]
fn blend_evidence_matches_requested_controls() {
    let mut counts = BTreeMap::new();
    for round in [27, 29, 30] {
        for prefix in ["pilot", "round"] {
            for case in recorded_cases(&format!("{prefix}{round}")) {
                assert_eq!(case["outcome"], "unsupported");
                let edit = &case["feature"];
                let points = edit["points"].as_array().unwrap().len();
                let size = edit["size"].as_f64().unwrap();
                let extra = edit["radii"][0].as_f64();
                let act = edit["act"].as_str().unwrap();
                match act {
                    "fillet_conic" => {
                        assert!(points > 0 && size > 0. && (0.0..1.0).contains(&extra.unwrap()))
                    }
                    "fillet_g2" => assert!(points > 0 && size > 0. && extra.unwrap() > 0.),
                    "fillet_faces" => assert!(points == 2 && size > 0.),
                    "fillet_setback" | "fillet_setback_g2" => {
                        assert!(points == 3 && extra.unwrap() > size)
                    }
                    "full_round" => assert!(points == 3 && size == 0.),
                    "fillet_variable" => assert!(points == 2 && size != extra.unwrap()),
                    _ => panic!("unreviewed edit {act}"),
                }
                *counts.entry(round).or_insert(0) += 1;
            }
        }
    }
    assert_eq!(counts, BTreeMap::from([(27, 72), (29, 60), (30, 36)]));
}

#[test]
fn invalid_finish_retest_preserves_requests() {
    let old = recorded_cases("pilot31/before-correction");
    let new = recorded_cases("pilot31");
    assert_eq!((old.len(), new.len()), (9, 9));
    let mut changed = 0;
    for (before, after) in old.iter().zip(&new) {
        for field in ["id", "a", "feature"] {
            assert_eq!(before[field], after[field]);
        }
        if before["outcome"] != after["outcome"] {
            assert_eq!(before["outcome"], "unsupported");
            assert_eq!(before["feature"]["act"], "chamfer");
            assert!(before["feature"]["size"].as_f64().unwrap() <= 0.);
            changed += 1;
        }
    }
    assert_eq!(changed, 3);
    let mut required = 0;
    let mut allowed = 0;
    for case in new.into_iter().chain(recorded_cases("round31")) {
        assert_eq!(case["outcome"], "pass");
        match case["result"].as_str().unwrap() {
            "refused-as-required" => required += 1,
            "refused-as-allowed" => allowed += 1,
            other => panic!("unexpected result {other}"),
        }
    }
    assert_eq!((required, allowed), (43, 3));
}

#[test]
fn release_025_retests_cover_all_previous_compiler_issues() {
    let mut ids = BTreeSet::new();
    let mut passed = 0;
    let mut nist = 0;
    for batch in [
        "pilot", "round1", "pilot4", "round4b", "pilot6", "round6", "pilot7", "round7", "round8",
        "pilot18", "round18b",
    ] {
        let base = Path::new("results").join(batch);
        let previous = if batch == "round8" {
            "main30aa/before.csv"
        } else {
            "outcomes-0.2.4.csv"
        };
        let table = fs::read_to_string(base.join(previous)).unwrap();
        let expected: Vec<_> = table
            .lines()
            .filter(|row| row.contains(",PartUp issue,"))
            .map(|row| row.split(',').next().unwrap())
            .collect();
        let report: serde_json::Value =
            serde_json::from_slice(&fs::read(base.join("retest/record.json")).unwrap()).unwrap();
        assert_eq!(report["kernel"]["version"], "partup 0.2.5 / Quiddity 0.7.3");
        let cases = report["cases"].as_array().unwrap();
        assert_eq!(expected.len(), cases.len());
        for (id, case) in expected.into_iter().zip(cases) {
            assert_eq!(case["id"], id);
            assert!(ids.insert(id.to_owned()));
            match case["family"].as_str().unwrap() {
                "random-chains" | "shelled-rounds" => {
                    assert_eq!(case["outcome"], "refused");
                    let reason = if batch == "round8" {
                        "boolean removed all material"
                    } else {
                        "missing planar shell opening at witness"
                    };
                    assert!(case["why"].as_str().unwrap().ends_with(reason));
                }
                _ => {
                    assert_eq!(case["outcome"], "pass");
                    assert_eq!(case["result"], "1e-7");
                    passed += 1;
                }
            }
            if case["family"] == "step-nist" {
                assert_eq!(case["ops"][0]["op"], "read_step");
                assert_eq!(case["ops"][0]["outcome"], "done");
                assert_eq!(case["checks"][0]["clause"], "Q1");
                assert_eq!(case["checks"][1]["clause"], "Q2");
                assert_eq!(case["checks"][1]["counts"][0]["got"], 0);
                nist += 1;
            }
        }
    }
    assert_eq!((ids.len(), passed, nist), (245, 216, 33));
}

#[test]
fn rim_witnesses_match_the_measured_export_and_exact_section() {
    let mut count = 0;
    for batch in ["pilot37", "round37"] {
        let base = Path::new("results").join(batch);
        let comparison: serde_json::Value =
            serde_json::from_slice(&fs::read(base.join("comparison.json")).unwrap()).unwrap();
        for case in recorded_cases(batch) {
            if case["family"] != "fillet-rim-takes-the-whole-end" || case["outcome"] != "fail" {
                continue;
            }
            let id = case["id"].as_str().unwrap();
            let probe: serde_json::Value =
                serde_json::from_slice(&fs::read(base.join(format!("probes/{id}.json"))).unwrap())
                    .unwrap();
            let pair = comparison["cases"]
                .as_array()
                .unwrap()
                .iter()
                .find(|pair| pair["id"] == id)
                .unwrap();
            assert_eq!(probe["id"], id);
            assert_eq!(probe["sha256"], pair["exports"]["0002"]["sha256"]);
            let r = case["a"]["radius"].as_f64().unwrap();
            let h = case["a"]["height"].as_f64().unwrap();
            let f = case["feature"]["size"].as_f64().unwrap();
            for (key, reader) in [("first_quiddity", "quiddity"), ("first_occt", "occt")] {
                let witness = &probe[key];
                let [x, y, z]: [f64; 3] = serde_json::from_value(witness["point"].clone()).unwrap();
                assert!(z > 0. && z < h);
                // Solve for the horizontal cross-section radius at this height.
                let radius = if z <= h - f {
                    r
                } else {
                    r - f + (f * f - (z - h + f).powi(2)).sqrt()
                };
                let margin = radius - x.hypot(y);
                assert!(margin.abs() > 0.01);
                let side = if margin > 0. { "In" } else { "Out" };
                assert_eq!(witness["expected"], side);
                assert_ne!(witness[reader], side);
            }
            count += 1;
        }
    }
    assert_eq!(count, 6);
}

#[test]
fn sphere_and_rod_witnesses_match_original_b9_points() {
    let vector = |v: &serde_json::Value| serde_json::from_value::<[f64; 3]>(v.clone()).unwrap();
    let mut count = 0;
    for batch in ["pilot40", "round40"] {
        let base = Path::new("results").join(batch);
        let paired: serde_json::Value =
            serde_json::from_slice(&fs::read(base.join("comparison.json")).unwrap()).unwrap();
        for case in recorded_cases(batch) {
            if case["family"] != "ball-beside-rod" || case["outcome"] != "fail" {
                continue;
            }
            let id = case["id"].as_str().unwrap();
            let probe: serde_json::Value =
                serde_json::from_slice(&fs::read(base.join(format!("probes/{id}.json"))).unwrap())
                    .unwrap();
            let pair = paired["cases"]
                .as_array()
                .unwrap()
                .iter()
                .find(|pair| pair["id"] == id)
                .unwrap();
            for call in ["0004", "0014"] {
                assert_eq!(probe["sha256"], pair["exports"][call]["sha256"]);
            }
            let a = &case["a"];
            let b = &case["b"];
            let centre = vector(&a["frame"]["origin"]);
            let base = vector(&b["frame"]["origin"]);
            let first = case["ops"].as_array().unwrap().last().unwrap()["first"]
                .as_array()
                .unwrap();
            let samples = probe["judge_points"].as_array().unwrap();
            assert_eq!((first.len(), samples.len()), (5, 5));
            for (original, witness) in first.iter().zip(samples) {
                assert_eq!(witness["point"], original["point"]);
                let p = vector(&witness["point"]);
                let norm_squared: f64 = (0..3).map(|i| (p[i] - centre[i]).powi(2)).sum();
                // Project onto the two transverse axes rather than subtracting
                // squared lengths as in the independent grid control.
                let project = |axis: &str| {
                    let u = vector(&b["frame"][axis]);
                    (0..3).map(|i| (p[i] - base[i]) * u[i]).sum::<f64>()
                };
                let margins = [
                    a["radius"].as_f64().unwrap() - norm_squared.sqrt(),
                    b["radius"].as_f64().unwrap() - project("x").hypot(project("y")),
                    project("z"),
                    b["height"].as_f64().unwrap() - project("z"),
                ];
                assert!(margins.iter().all(|m| m.abs() > 1e-7));
                let inside = margins.iter().all(|m| *m > 0.);
                assert_eq!(original["inside"], inside);
                let expected = if inside { "In" } else { "Out" };
                assert_eq!(witness["expected"], expected);
                assert_eq!(witness["occt"], expected);
                assert_eq!(witness["quiddity"], if inside { "Out" } else { "In" });
                count += 1;
            }
        }
    }
    assert_eq!(count, 10);
}

#[test]
fn equal_loft_volumes_and_smooth_join_witnesses() {
    use sha2::{Digest, Sha256};
    let mut counts = [0; 4];
    for batch in ["pilot44", "round44"] {
        for case in recorded_cases(batch) {
            let id = case["id"].as_str().unwrap();
            assert_eq!(case["outcome"], "pass");
            let part = fs::read_to_string(format!("suite/cases/{id}/loft.part")).unwrap();
            let checks = case["checks"].as_array().unwrap();
            if case["family"] == "lofts-smooth" {
                assert!(
                    checks
                        .iter()
                        .any(|c| c["clause"] == "Q11" && c["ran"] == false)
                );
                let file = fs::read(format!("results/{batch}/joins/{id}.json")).unwrap();
                let result: serde_json::Value = serde_json::from_slice(&file).unwrap();
                let hash: String = Sha256::digest(part.as_bytes())
                    .iter()
                    .map(|b| format!("{b:02x}"))
                    .collect();
                assert_eq!(result["part_sha256"], hash);
                let joins = result["joins"].as_array().unwrap();
                assert_eq!(joins.len() + 2, part.matches(" = circle(").count());
                assert!(!joins.is_empty());
                for witness in joins {
                    let d: [f64; 2] = serde_json::from_value(witness["distance"].clone()).unwrap();
                    assert!(d.iter().all(|v| *v >= 0. && *v <= 1e-7));
                    let [a, b]: [[f64; 3]; 2] =
                        serde_json::from_value(witness["normals"].clone()).unwrap();
                    for n in [a, b] {
                        assert!((n.iter().map(|x| x * x).sum::<f64>() - 1.).abs() < 1e-12);
                    }
                    let dot: f64 = (0..3).map(|i| a[i] * b[i]).sum();
                    assert!(dot.abs() < 0.999, "{id}");
                    counts[3] += 1;
                }
                counts[2] += 1;
            } else {
                assert_eq!(
                    checks
                        .iter()
                        .filter(|c| c["clause"] == "B0" && c["ok"] == true)
                        .count(),
                    2
                );
                if case["family"] == "lofts-equal-holed-sections" {
                    let profile = case["a"]["profile"].as_array().unwrap();
                    let hole_area = match profile.len() {
                        2 => 36.,
                        3 => 18.,
                        _ => panic!("unexpected section"),
                    } * std::f64::consts::PI;
                    let expected = (576. - hole_area) * case["a"]["height"].as_f64().unwrap();
                    assert!((expected - case["ops"][0]["volume"].as_f64().unwrap()).abs() < 1e-7);
                    counts[0] += 1;
                } else {
                    counts[1] += 1;
                }
            }
        }
    }
    assert_eq!(counts, [8, 12, 24, 51]);
}

#[test]
fn operation_gaps_match_real_inputs_and_complete_families() {
    use serde_json::Value;
    fn contains(value: &Value, test: fn(&Value) -> bool) -> bool {
        test(value)
            || match value {
                Value::Object(o) => o.values().any(|v| contains(v, test)),
                Value::Array(a) => a.iter().any(|v| contains(v, test)),
                _ => false,
            }
    }
    let inventory = fs::read_to_string("suite/inventory.csv").unwrap();
    let mut counts = BTreeMap::new();
    for n in 45..=65 {
        let pilots = recorded_cases(&format!("pilot{n}"));
        let families: BTreeSet<_> = pilots
            .iter()
            .map(|c| c["family"].as_str().unwrap())
            .collect();
        assert_eq!((pilots.len(), families.len()), (9, 3));
        let mut expected = BTreeSet::new();
        for f in families {
            let ids: Vec<_> = inventory
                .lines()
                .filter(|line| line.split(',').nth(1) == Some(f))
                .map(|line| line.split(',').next().unwrap())
                .collect();
            let chosen: Vec<_> = pilots
                .iter()
                .filter(|c| c["family"] == f)
                .map(|c| c["id"].as_str().unwrap())
                .collect();
            assert_eq!(chosen, [ids[0], ids[ids.len() / 2], ids[ids.len() - 1]]);
            expected.extend(ids);
        }
        let mut cases = pilots;
        if expected.len() > 9 {
            cases.extend(recorded_cases(&format!("round{n}")));
        }
        for case in cases {
            let id = case["id"].as_str().unwrap();
            assert!(expected.remove(id));
            assert_eq!(case["outcome"], "unsupported");
            assert_eq!(case["ops"].as_array().unwrap().len(), 0);
            let index: Value =
                serde_json::from_slice(&fs::read(format!("suite/cases/{id}/index.json")).unwrap())
                    .unwrap();
            let gap = index["unsupported"].as_str().unwrap();
            match gap {
                "no direct slab constructor" => assert!(contains(&case["a"], |v| v["kind"]
                    == "slab"
                    && v["knots_u"].is_array()
                    && v["knots_v"].is_array()
                    && v["heights"].is_array())),
                "periodic control spline" => assert!(contains(&case["a"], |v| v["spline"]["ctrl"]
                    .is_array()
                    && v["spline"]["degree"].is_number()
                    && v["spline"]["knots"].is_array())),
                "no direct offset mapping" if case["feature"].is_null() => assert!(matches!(
                    index["request"].as_str(),
                    Some("offset" | "offset + offset")
                )),
                other => {
                    let feature = &case["feature"];
                    let act = feature["act"].as_str().unwrap();
                    assert_eq!(other, format!("no direct {act} mapping"));
                    if act != "offset" {
                        assert!(!feature["points"].as_array().unwrap().is_empty());
                    }
                    if act == "move_faces" {
                        assert_eq!(feature["matrix"].as_array().unwrap().len(), 3);
                    }
                    if act == "draft" {
                        assert!(
                            feature["pull"]["direction"].is_array()
                                && feature["pull"]["origin"].is_array()
                        );
                    }
                }
            }
            *counts.entry(gap.to_owned()).or_insert(0) += 1;
        }
        assert!(expected.is_empty());
    }
    assert_eq!(
        counts,
        BTreeMap::from([
            ("no direct slab constructor".into(), 121),
            ("periodic control spline".into(), 60),
            ("no direct offset mapping".into(), 119),
            ("no direct offset_faces mapping".into(), 48),
            ("no direct draft mapping".into(), 64),
            ("no direct move_faces mapping".into(), 56),
            ("no direct delete_faces mapping".into(), 60),
        ])
    );
}

// A pass on a query family must include the actual measurement. Checking
// the solid alone would miss disabled optional worker capabilities.
#[test]
fn query_passes_include_required_measurements() {
    for (round, families, op, clause, total) in [
        (66, &["normals"][..], "normal", "B30", 40),
        (
            67,
            &["nearest-points", "nearest-in-holes", "closest-past-apex"][..],
            "closest",
            "B40",
            46,
        ),
    ] {
        let mut count = 0;
        for prefix in ["pilot", "round"] {
            for case in recorded_cases(&format!("{prefix}{round}")) {
                if !families.contains(&case["family"].as_str().unwrap()) {
                    continue;
                }
                count += 1;
                if case["outcome"] == "pass" {
                    assert!(
                        case["ops"]
                            .as_array()
                            .unwrap()
                            .iter()
                            .any(|o| o["op"] == op && o["outcome"] == "done"),
                        "{}",
                        case["id"]
                    );
                    assert!(
                        case["checks"]
                            .as_array()
                            .unwrap()
                            .iter()
                            .any(|c| c["clause"] == clause && c["ok"] == true),
                        "{}",
                        case["id"]
                    );
                }
            }
        }
        assert_eq!(count, total);
    }
}

#[test]
fn historical_translation_groups_have_direct_programs() {
    let root = Path::new("evidence/discovery/syntax-audit");
    let mut counts = BTreeMap::new();
    let mut seen = BTreeSet::new();
    let programs = |id: &str| {
        fs::read_dir(Path::new("suite/cases").join(id))
            .unwrap()
            .map(|e| e.unwrap().path())
            .filter(|p| p.extension().is_some_and(|x| x == "part"))
            .map(|p| fs::read_to_string(p).unwrap())
            .collect::<Vec<_>>()
            .join("\n")
    };
    let csv = fs::read_to_string(root.join("translations.csv")).unwrap();
    for line in csv.lines().skip(1) {
        let row = line.split(',').collect::<Vec<_>>();
        let [id, group, syntax, _, state] = row[..] else {
            panic!("{line}")
        };
        assert!(seen.insert(id));
        let source = programs(id);
        assert_eq!(source.contains(syntax), state == "mapped", "{id}");
        if state == "mapped" {
            *counts.entry(group).or_insert(0) += 1;
        }
    }
    assert_eq!(counts["aligned arms"], 187);
    assert_eq!(counts["edge selection on a composite"], 142);
    assert_eq!(counts["nonpolygonal edge selection"], 124);
    assert_eq!(counts["Partial revolution"], 26);
    assert_eq!(counts["loft"], 82);
    assert_eq!(counts["constructions/helical-sweep"], 30);
    let csv = fs::read_to_string(root.join("resolved.csv")).unwrap();
    let mut ids = BTreeSet::new();
    for line in csv.lines().skip(1) {
        let row = line.split(',').collect::<Vec<_>>();
        let [id, _, _, label, form] = row[..] else {
            panic!("{line}")
        };
        assert!(ids.insert(id));
        assert_eq!(label, "C - Translator gap");
        let source = programs(id);
        match form {
            "sweep with helix" => assert!(source.contains("along: helix("), "{id}"),
            "complete ellipse" => assert!(
                source.contains("ellipse(12, 6)") && source.contains("loft(["),
                "{id}"
            ),
            _ => panic!("{form}"),
        }
    }
    assert_eq!(ids.len(), 57);
}

#[test]
fn oblique_split_probes_stay_out_of_standard_programs() {
    use sha2::{Digest, Sha256};
    let mut files = BTreeSet::new();
    for line in include_str!("../pilots/split/sources.csv").lines().skip(1) {
        let fields: Vec<_> = line.split(',').collect();
        let [id, stem, part, step] = fields[..] else {
            panic!("{line}")
        };
        let bytes = fs::read(format!("suite/cases/{id}/{stem}.part")).unwrap();
        let hash: String = Sha256::digest(bytes)
            .iter()
            .map(|x| format!("{x:02x}"))
            .collect();
        assert_eq!(hash, part);
        assert_eq!(step.len(), 64);
        assert!(step.bytes().all(|x| x.is_ascii_hexdigit()));
        assert!(files.insert((id.to_owned(), stem.to_owned())));
    }
    let mut pilots = recorded_cases("../pilots/split");
    assert_eq!(pilots.len(), 9);
    let mut count = 0;
    for row in ["pilot70/plane", "round70/plane"]
        .into_iter()
        .flat_map(recorded_cases)
    {
        let id = row["id"].as_str().unwrap();
        let path = Path::new("suite/cases").join(id);
        let index: serde_json::Value =
            serde_json::from_slice(&fs::read(path.join("index.json")).unwrap()).unwrap();
        let plane = &index["requested_plane"];
        let n: [f64; 3] = serde_json::from_value(plane["normal"].clone()).unwrap();
        assert!(n.iter().filter(|&&x| x != 0.).count() > 1);
        let vector = |v: &serde_json::Value| {
            let xyz: [f64; 3] = serde_json::from_value(v.clone()).unwrap();
            format!("[{}]", xyz.map(|x| x.to_string()).join(", "))
        };
        let frame = format!(
            "place(origin: {}, z: {}, x:",
            vector(&plane["origin"]),
            vector(&plane["normal"])
        );
        assert!(files.remove(&(id.to_owned(), "base".into())));
        assert_eq!(fs::read_dir(&path).unwrap().count(), 6);
        for (side, half) in [("positive", 1), ("negative", 0)] {
            let local = format!("{side}-local");
            assert!(files.remove(&(id.to_owned(), local.clone())));
            assert!(files.remove(&(id.to_owned(), side.to_owned())));
            let part = fs::read_to_string(path.join(format!("{local}.part"))).unwrap();
            assert!(part.contains(&frame), "{id}");
            assert!(part.contains(&format!("split(by: xy(0), half: {half})")));
            assert!(!part.contains("split(by: place"));
            assert_eq!(index["round_trip"][format!("{local}.part")], "base.part");
            assert_eq!(
                index["round_trip"][format!("{side}.part")],
                format!("{local}.part")
            );
        }
        assert_eq!(row["outcome"], "pass");
        assert_eq!(row["result"], "1e-7");
        let checks = row["checks"].as_array().unwrap();
        assert_eq!(checks.len(), 3);
        assert!(
            checks
                .iter()
                .all(|v| v["ok"] == true && v["clause"] == "B34")
        );
        for side in &checks[1..] {
            assert_eq!(side["counts"][0]["got"], 0);
        }
        if let Some(i) = pilots.iter().position(|p| p["id"] == id) {
            assert_eq!(pilots.swap_remove(i)["checks"], row["checks"]);
        }
        count += 1;
    }
    assert_eq!(count, 30);
    assert!(pilots.is_empty() && files.is_empty());
}

#[test]
fn documented_gap_counts_follow_the_case_reviews() {
    let mut expected = BTreeMap::<String, usize>::new();
    for row in fs::read_to_string("evidence/discovery/syntax-audit/families.csv")
        .unwrap()
        .lines()
        .skip(1)
    {
        let fields = row.split(',').collect::<Vec<_>>();
        *expected.entry(fields[1].into()).or_default() += fields[2].parse::<usize>().unwrap();
    }
    assert_eq!(expected.len(), 79);
    assert_eq!(expected.values().sum::<usize>(), 891);
    let mut resolved = ["pilot17/side", "round17/side"]
        .into_iter()
        .flat_map(recorded_cases)
        .map(|case| case["id"].as_str().unwrap().to_owned())
        .collect::<BTreeSet<_>>();
    assert_eq!(resolved.len(), 7);
    let mut observed = BTreeMap::<String, usize>::new();
    for entry in fs::read_dir("results").unwrap() {
        let path = entry.unwrap().path();
        if !path.is_dir() {
            continue;
        }
        let reviews = fs::read_to_string(path.join("outcomes.csv")).unwrap();
        for line in reviews.lines().skip(1) {
            let fields = line.split(',').collect::<Vec<_>>();
            let family = fields[0].rsplit_once('-').unwrap().0;
            if !expected.contains_key(family) {
                continue;
            }
            if resolved.remove(fields[0]) {
                assert_eq!(family, "offset-faces");
                assert_eq!(&fields[1..], &["pass", "Pass", "side/record.json"]);
            } else {
                assert_eq!(fields[2], "B - No public evidence either way");
            }
            *observed.entry(family.into()).or_default() += 1;
        }
    }
    assert!(resolved.is_empty());
    assert_eq!(observed, expected);
}

#[test]
fn cardinal_profile_audit_keeps_remaining_obstacles_visible() {
    let rows = fs::read_to_string("evidence/discovery/syntax-audit/ellipses.csv").unwrap();
    let mut totals = [0, 0];
    for line in rows.lines().skip(1) {
        let fields = line.split(',').collect::<Vec<_>>();
        let [id, family, old, label, remaining] = fields[..] else {
            panic!("{line}")
        };
        assert_eq!((old, label), ("rational conic", "C - Translator gap"));
        let path = Path::new("suite/cases").join(id);
        let index: serde_json::Value =
            serde_json::from_slice(&fs::read(path.join("index.json")).unwrap()).unwrap();
        assert_eq!(index["family"], family);
        assert_eq!(index["unsupported"].as_str().unwrap_or_default(), remaining);
        let mut ellipse = false;
        for file in fs::read_dir(&path).unwrap() {
            let file = file.unwrap().path();
            if file.extension().is_some_and(|x| x == "part") {
                let s = fs::read_to_string(&file).unwrap();
                ellipse |= s.contains("ellipse(");
                if family == "tangent-to-axis" && file.file_name().unwrap() != "b.part" {
                    assert!(s.contains("ellipse(8, 18, center: [4, 0])") && s.contains("angle: -"));
                }
            }
        }
        assert!(ellipse, "{id}");
        totals[usize::from(!remaining.is_empty())] += 1;
    }
    assert_eq!(totals, [32, 10]);
}

#[test]
fn quarter_turn_classification_is_bound_to_the_same_export() {
    let read = |file: &str| -> serde_json::Value {
        serde_json::from_slice(&fs::read(format!("results/pilot71/{file}.json")).unwrap()).unwrap()
    };
    let probe = read("witness");
    let pair = &read("comparison")["cases"][0];
    assert_eq!(pair["id"], probe["id"]);
    assert_eq!(pair["exports"]["0004"]["sha256"], probe["sha256"]);
    assert_eq!(probe["quiddity_unknown"], 2);
    assert_eq!(probe["occt_misses"], 0);
    let case = recorded_cases("pilot71")
        .into_iter()
        .find(|r| r["id"] == probe["id"])
        .unwrap();
    assert_eq!(
        case["a"]["angle"].as_f64().unwrap(),
        std::f64::consts::FRAC_PI_2
    );
    let p: [f64; 3] = serde_json::from_value(probe["first_quiddity"]["point"].clone()).unwrap();
    let local = |key: &str| {
        let frame = &case[key]["frame"];
        ["x", "y", "z"].map(|axis| {
            (0..3)
                .map(|i| {
                    (p[i] - frame["origin"][i].as_f64().unwrap()) * frame[axis][i].as_f64().unwrap()
                })
                .sum::<f64>()
        })
    };
    let [x, y, z] = local("a");
    assert!(x > 0. && y > 0. && ((x.hypot(y) - 4.) / 4.).powi(2) + (z / 9.).powi(2) < 1.);
    assert_eq!(case["b"]["size"], serde_json::json!([24.0, 24.0, 24.0]));
    assert!(local("b").iter().all(|&v| v > 0. && v < 24.));
}

#[test]
fn refused_shells_after_fillets_and_bores_have_interior_cap_points() {
    use brep_conformance::generate::{self, Act, Step};
    let witnesses: BTreeMap<_, _> = generate::cases(1)
        .into_iter()
        .filter(|c| c.family == "chain-shell-after-fillet")
        .map(|c| {
            let Step::Act(f) = c.exact.chain.as_ref().unwrap().last().unwrap() else {
                panic!("{}", c.id)
            };
            assert_eq!(f.act, Act::Shell);
            assert_eq!(f.points.len(), 1);
            (c.id, f.points[0])
        })
        .collect();
    let mut counts = [0; 2];
    for case in ["pilot78", "round78"].into_iter().flat_map(recorded_cases) {
        if case["outcome"] != "refused" {
            continue;
        }
        assert!(
            case["why"]
                .as_str()
                .unwrap()
                .ends_with("failed: kernel: missing planar shell opening at witness")
        );
        let stock = &case["a"];
        let id = case["id"].as_str().unwrap();
        let (name, point) = if case["family"] == "chain-shell-after-fillet" {
            let dims: [f64; 3] = serde_json::from_value(stock["size"].clone()).unwrap();
            let [w, d, h] = dims;
            let source = fs::read_to_string(format!("suite/cases/{id}/step-01.part")).unwrap();
            let line = source.lines().find(|s| s.contains(" = fillet(")).unwrap();
            assert_eq!(line.matches("edges(near:").count(), 4);
            let r = line
                .rsplit_once(", ")
                .unwrap()
                .1
                .strip_suffix(')')
                .unwrap()
                .parse::<f64>()
                .unwrap();
            assert!(r > 0. && r < w.min(d) / 2.);
            counts[0] += 1;
            // The generated witness uses the original dimensions. The
            // box is derived from rounded-profile bounds, which can differ
            // by one rounding step. Prove strict clearance from all corners.
            let [x, y, z] = witnesses[id];
            assert!(r < x && x < w - r && r < y && y < d - r);
            assert_eq!(z, h);
            ("step-02", witnesses[id])
        } else {
            assert_eq!(case["family"], "shells-open-at-two-faces");
            let bore = &stock["profile"][1][0]["arc"];
            assert_eq!(bore["center"], serde_json::json!([5., 2.]));
            assert_eq!(bore["radius"], 1.);
            assert_eq!(stock["height"], 2.);
            let frame = &stock["frame"];
            let p: [f64; 3] = serde_json::from_value(case["feature"]["points"][0].clone()).unwrap();
            for (i, x) in p.iter().enumerate() {
                let at = |key: &str| frame[key][i].as_f64().unwrap();
                let expected = at("origin") + at("x") + at("y") + 2. * at("z");
                assert!((x - expected).abs() < 1e-12);
            }
            counts[1] += 1;
            ("edit", p)
        };
        let file = fs::read_to_string(format!("suite/cases/{id}/{name}.part")).unwrap();
        let coords = file
            .split_once(".near(")
            .unwrap()
            .1
            .split_once("), wall:")
            .unwrap()
            .0;
        assert_eq!(serde_json::from_str::<[f64; 3]>(coords).unwrap(), point);
    }
    assert_eq!(counts, [20, 3]);
}

#[test]
fn cylinder_stand_ins_are_confined_to_archived_selections() {
    let archive = include_str!("../evidence/discovery/syntax-audit/legacy-cylinder-inputs.ids");
    let legacy: BTreeSet<_> = archive.lines().collect();
    assert_eq!(legacy.len(), 394);
    for row in include_str!("../suite/inventory.csv").lines().skip(1) {
        let id = row.split_once(',').unwrap().0;
        let index = fs::read_to_string(format!("suite/cases/{id}/index.json")).unwrap();
        assert_eq!(
            legacy.contains(id),
            index.contains("cylinder -> extrude"),
            "{id}"
        );
    }
}

#[test]
fn native_tube_operands_preserve_recorded_cylinder_parameters() {
    use serde_json::Value;
    fn check(shape: &Value, lines: &mut impl Iterator<Item = String>) -> usize {
        match shape["kind"].as_str() {
            Some("boolean") => check(&shape["a"], lines) + check(&shape["b"], lines),
            Some("cylinder") => {
                let line = lines.next().expect("missing tube");
                let (path, diameter) = line.strip_suffix(')').unwrap().split_once(", d: ").unwrap();
                let [start, end]: [[f64; 3]; 2] = serde_json::from_str(path).unwrap();
                let frame = &shape["frame"];
                let h = shape["height"].as_f64().unwrap();
                assert_eq!(
                    diameter.parse::<f64>().unwrap(),
                    2. * shape["radius"].as_f64().unwrap()
                );
                for i in 0..3 {
                    let origin = frame["origin"][i].as_f64().unwrap();
                    assert_eq!(start[i], origin);
                    assert_eq!(end[i], origin + h * frame["z"][i].as_f64().unwrap());
                }
                1
            }
            _ => 0,
        }
    }
    let mut cylinders = 0;
    for case in [
        "pilot105",
        "round105",
        "pilot106",
        "round106",
        "pilot3/tube",
        "round3/tube",
        "pilot4/tube",
        "round4/tube",
        "pilot9/tube",
        "round9/tube",
        "pilot13/tube",
        "round13/tube",
        "pilot15/tube",
        "round15/tube",
        "pilot5/tube",
        "round5/tube",
        "pilot25/tube",
        "round25/tube",
        "pilot33/tube",
        "round33/tube",
        "pilot12/tube",
        "round12/tube",
        "pilot21/tube",
        "round21/tube",
        "pilot39/tube",
        "round39/tube",
        "pilot2/tube/ranges",
        "round2/tube/ranges",
        "pilot15/tube/ranges",
        "round15/tube/ranges",
        "pilot40/tube/ranges",
        "round40/tube/ranges",
        "pilot4/tube/profiles",
        "round4/tube/profiles",
        "pilot33/tube/profiles",
        "round33/tube/profiles",
        "pilot84/tube/profiles",
        "round84/tube/profiles",
        "pilot2/tube/seams",
        "round2/tube/seams",
        "pilot8/tube/seams",
        "round8/tube/seams",
        "pilot84/tube/seams",
        "round84/tube/seams",
    ]
    .into_iter()
    .flat_map(recorded_cases)
    {
        let folder = Path::new("suite/cases").join(case["id"].as_str().unwrap());
        let operands = if folder.join("base.part").exists() {
            vec![("base", &case["a"])]
        } else {
            vec![("a", &case["a"]), ("b", &case["b"])]
        };
        for (file, shape) in operands {
            let source = fs::read_to_string(folder.join(format!("{file}.part"))).unwrap();
            let mut lines = source.lines().filter_map(|line| {
                line.split_once(" = tube(along: ")
                    .map(|(_, s)| s.to_owned())
            });
            cylinders += check(shape, &mut lines);
            assert!(lines.next().is_none());
        }
    }
    assert_eq!(cylinders, 24 + 220 + 150 + 74 + 120 + 50 + 93 + 36 + 38);
}

#[test]
fn step_fixtures_keep_opaque_inputs_and_separate_sewing() {
    use sha2::{Digest, Sha256};
    let mut hashes = BTreeMap::new();
    for line in include_str!("../results/pilot129/fixtures.sha256").lines() {
        let (digest, file) = line.split_once("  ").unwrap();
        assert!(hashes.insert(file, digest).is_none());
    }
    let mut counts = [0; 4];
    for case in ["pilot129", "round129"]
        .into_iter()
        .flat_map(recorded_cases)
    {
        let id = case["id"].as_str().unwrap();
        let folder = format!("suite/cases/{id}");
        if id.starts_with("fixture-sew-") {
            assert_eq!(case["outcome"], "unsupported");
            assert!(case["ops"].as_array().unwrap().is_empty());
            assert!(!Path::new(&folder).join("read.part").exists());
            counts[0] += 1;
            continue;
        }
        let path = format!("{folder}/input.step");
        let bytes = fs::read(&path).unwrap();
        assert_eq!(
            hashes.remove(path.as_str()).unwrap(),
            Sha256::digest(bytes)
                .iter()
                .map(|b| format!("{b:02x}"))
                .collect::<String>()
        );
        let source = fs::read_to_string(format!("{folder}/read.part")).unwrap();
        assert_eq!(source.matches("import(\"input.step\")").count(), 1);
        assert_eq!(case["outcome"], "pass");
        match case["result"].as_str().unwrap() {
            "refused-as-allowed" => {
                assert!(
                    id.starts_with("fixture-assembly-missing-part-")
                        || id.starts_with("fixture-void-outside-")
                );
                counts[1] += 1;
            }
            "1e-7" => {
                assert!(
                    case["checks"]
                        .as_array()
                        .unwrap()
                        .iter()
                        .any(|c| c["clause"] == "B22" && c["ok"] == true)
                );
                counts[2] += 1;
            }
            other => panic!("{id}: {other}"),
        }
        if let Ok(edit) = fs::read_to_string(format!("{folder}/edit.part")) {
            let op = if id.starts_with("fixture-slab-rounded-") {
                "fillet"
            } else {
                "chamfer"
            };
            assert!(edit.contains(&format!(
                "import(\"input.step\")\n  solid1 = {op}(edges(near: "
            )));
            counts[3] += 1;
        }
    }
    assert!(hashes.is_empty());
    assert_eq!(counts, [4, 2, 14, 2]);
}

#[test]
fn spheroid_diagnostics_preserve_both_marks() {
    let mut groups = BTreeMap::new();
    let mut calls = BTreeSet::new();
    let mut absent = Vec::new();
    let table = include_str!("../results/pilot90/mass.csv");
    for row in table.lines().skip(1) {
        let fields: Vec<_> = row.split(',').collect();
        let [id, _, call, hash, q, v, ov, a, oa, group] = fields[..] else {
            panic!("{row}")
        };
        assert!(calls.insert((id, call)));
        assert_eq!(hash.len(), 64);
        assert_eq!(q, "unavailable");
        assert_eq!(*groups.entry(id).or_insert(group), group);
        if ov == "null" {
            assert_eq!(oa, "null");
            absent.push((id, call));
        } else {
            for value in [v, ov, a, oa] {
                assert!(value.parse::<f64>().unwrap().is_finite());
            }
        }
    }
    assert_eq!(calls.len(), 68);
    assert_eq!(absent, [("spheroids-2046dd0e32e52398", "0010")]);
    let mut counts = BTreeMap::new();
    for row in include_str!("../results/cases.csv").lines().skip(1) {
        let fields: Vec<_> = row.split(',').collect();
        if let Some(group) = groups.remove(fields[0]) {
            if group == "mass only" {
                assert_eq!(&fields[3..5], &["pass", "Pass"]);
                assert!(fields[5].ends_with("/pole/record.json"));
            } else if group == "point failure" {
                assert_eq!(&fields[3..5], &["pass", "Pass"]);
                assert!(fields[5].ends_with("/point-retest/record.json"));
            } else {
                assert_eq!(&fields[3..5], &["pass", "Pass"]);
                assert!(fields[5].ends_with("/residual/record.json"));
            }
            *counts.entry(group).or_insert(0) += 1;
        }
    }
    assert!(groups.is_empty());
    assert_eq!(
        counts,
        BTreeMap::from([
            ("mass only", 13),
            ("point failure", 9),
            ("secondary miss", 2)
        ])
    );
}

#[test]
fn spheroid_point_witnesses_match_the_named_exports() {
    use serde_json::Value;
    let probes: Vec<Value> =
        serde_json::from_str(include_str!("../results/pilot90/points.json")).unwrap();
    let mut ids = BTreeSet::new();
    let mut calls = BTreeSet::new();
    for group in ["pilot90", "round90"] {
        let read = |name: &str| -> Value {
            serde_json::from_slice(&fs::read(format!("results/{group}/{name}.json")).unwrap())
                .unwrap()
        };
        let record = read("record");
        let comparison = read("comparison");
        for case in record["cases"].as_array().unwrap() {
            let id = case["id"].as_str().unwrap();
            for probe in probes.iter().filter(|p| p["id"] == id) {
                let call = probe["call"].as_str().unwrap();
                ids.insert(id.to_string());
                assert!(calls.insert((id.to_string(), call)));
                let pair = comparison["cases"]
                    .as_array()
                    .unwrap()
                    .iter()
                    .find(|p| p["id"] == id)
                    .unwrap();
                assert_eq!(probe["sha256"], pair["exports"][call]["sha256"]);
                assert_eq!(probe["points"], 4096);
                assert_eq!(probe["occt_misses"], 0);
                let clause = match call {
                    "0002" => "B15",
                    "0004" => "B9",
                    "0008" | "0010" => "B43",
                    _ => panic!("{call}"),
                };
                assert!(
                    case["checks"]
                        .as_array()
                        .unwrap()
                        .iter()
                        .any(|check| check["clause"] == clause && check["ok"] == false)
                );
                let first = &probe["first_quiddity"];
                assert_ne!(first["quiddity"], first["expected"]);
                assert_eq!(first["occt"], first["expected"]);
                let p: [f64; 3] = serde_json::from_value(first["point"].clone()).unwrap();
                let num = |x: &Value| x.as_f64().unwrap();
                let local = |body: &Value| {
                    let f = &body["frame"];
                    ["x", "y", "z"].map(|axis| {
                        (0..3)
                            .map(|i| (p[i] - num(&f["origin"][i])) * num(&f[axis][i]))
                            .sum::<f64>()
                    })
                };
                let [x, y, z] = local(&case["a"]);
                let rho = x.hypot(y);
                let inside = if call == "0004" {
                    let apex = &case["a"]["profile"][0][0]["conic"]["apex"];
                    let norm = (rho / num(&apex[0])).hypot(z / num(&apex[1]));
                    assert!((norm - 1.).abs() > 1e-6);
                    let b = &case["b"];
                    assert_eq!(b["kind"], "box");
                    let point = local(b);
                    norm < 1. && (0..3).all(|i| point[i] > 0. && point[i] < num(&b["size"][i]))
                } else {
                    let line = &case["a"]["profile"][0][0]["line"];
                    let h = num(&line[0][1]);
                    let a = num(&line[1][0]) / 0.75_f64.sqrt();
                    let d = num(&case["feature"]["size"]);
                    // The blend cannot reach above h + 2d. The chamfer's
                    // chord gives the tighter h + d bound.
                    let rise = if case["feature"]["act"] == "fillet" {
                        2. * d
                    } else {
                        d
                    };
                    assert!(z > h + rise, "{id} z={z}");
                    let norm = (rho / a).hypot(z / (2. * h));
                    assert!((norm - 1.).abs() > 1e-6);
                    norm < 1.
                };
                assert_eq!(first["expected"], if inside { "In" } else { "Out" }, "{id}");
            }
        }
    }
    assert_eq!(ids.len(), 9);
    assert_eq!(calls.len(), 17);
    assert_eq!(calls.len(), probes.len());
}

#[test]
fn thin_caps_retain_signed_reader_diagnostics_and_original_marks() {
    use serde_json::Value;
    let probes: Vec<Value> =
        serde_json::from_str(include_str!("../results/pilot90/thin-caps.json")).unwrap();
    let comparison: Value =
        serde_json::from_str(include_str!("../results/round90/comparison.json")).unwrap();
    let mut keys = BTreeSet::new();
    let h = 6e-6;
    let radius = 3. * f64::sqrt(h / 6. * (2. - h / 6.));
    let disc = std::f64::consts::PI * radius * radius;
    let volume = std::f64::consts::PI * 9. * h * h / 6. * (1. - h / 18.);
    for probe in &probes {
        let id = probe["id"].as_str().unwrap();
        let call = probe["call"].as_str().unwrap();
        assert!(matches!(call, "0004" | "0010") && keys.insert((id, call)));
        let pair = comparison["cases"]
            .as_array()
            .unwrap()
            .iter()
            .find(|row| row["id"] == id)
            .unwrap();
        let export = &pair["exports"][call];
        assert_eq!(export["sha256"], probe["sha256"]);
        assert_eq!(pair["quiddity"]["outcome"], "fail");
        assert_eq!(pair["occt"]["outcome"], "fail");
        assert_eq!(export["quiddity"], probe["quiddity_mass"]);
        let number = |v: &Value| v.as_f64().unwrap();
        for key in ["height", "pole_to_rim_centre"] {
            assert!((number(&probe[key]) - h).abs() < 1e-13);
        }
        assert!(number(&probe["control_error"]) < 1e-13);
        assert!(number(&probe["rim_at_seam_error"]) < 1e-13);
        assert!((number(&probe["rim_radius"]) - radius).abs() < 1e-11);
        let trace = &probe["occt_trace"];
        let faces = trace["faces"].as_array().unwrap();
        assert_eq!(faces.len(), 2);
        assert_eq!(faces[0]["surface"], "Geom_SurfaceOfRevolution");
        assert_eq!(faces[1]["surface"], "Geom_Plane");
        assert!((number(&faces[1]["area"]) - disc).abs() < 1e-12);
        assert!((number(&probe["quiddity_areas"][1]) - disc).abs() < 1e-12);
        if call == "0004" {
            assert_eq!(probe["quiddity_midpoint"], "In");
            assert!((number(&export["quiddity"][0]) - volume).abs() < 1e-18);
            assert!(number(&probe["quiddity_areas"][0]) > disc);
        } else {
            assert_eq!(probe["quiddity_midpoint"], "Out");
            assert!(export["quiddity"].is_null() && probe["quiddity_areas"][0].is_null());
        }
        match id {
            "spheroids-2046dd0e32e52398" => {
                assert_eq!(probe["occt_midpoint"], "On");
                assert!(export["occt"].is_null());
                assert_eq!(number(&faces[0]["area"]), 0.);
                assert!(number(&trace["signed_volume"]) < 0.);
            }
            "spheroids-a02fa00c033cfef6" => {
                assert_eq!(probe["occt_midpoint"], "Out");
                assert!(number(&faces[0]["area"]) > disc);
                assert_eq!(trace["signed_volume"], export["occt"][0]);
                if call == "0004" {
                    let why = pair["occt"]["why"].as_str().unwrap();
                    let coords = why.split_once('[').unwrap().1.split_once(']').unwrap().0;
                    let marked: Value = serde_json::from_str(&format!("[{coords}]")).unwrap();
                    assert_eq!(probe["midpoint"], marked);
                }
            }
            _ => panic!("{id}"),
        }
    }
    assert_eq!(keys.len(), 4);
}

#[test]
fn cap_near_witnesses_agree_with_the_rim_sections() {
    use serde_json::Value;
    let probes: Vec<Value> =
        serde_json::from_str(include_str!("../results/pilot90/near.json")).unwrap();
    let comparison: Value =
        serde_json::from_str(include_str!("../results/pilot90/comparison.json")).unwrap();
    let record: Value =
        serde_json::from_str(include_str!("../results/pilot90/record.json")).unwrap();
    let mut ids = BTreeSet::new();
    let mut misses = 0;
    let mut unknowns = 0;
    for p in &probes {
        let id = p["id"].as_str().unwrap();
        assert!(ids.insert(id));
        let case = record["cases"]
            .as_array()
            .unwrap()
            .iter()
            .find(|c| c["id"] == id)
            .unwrap();
        let pair = comparison["cases"]
            .as_array()
            .unwrap()
            .iter()
            .find(|c| c["id"] == id)
            .unwrap();
        for call in ["0002", "0005", "0006"] {
            assert_eq!(pair["exports"][call]["sha256"], p["sha256"]);
        }
        assert_eq!(p["points"], 4096);
        assert_eq!(p["occt_misses"], 0);
        misses += p["quiddity_misses"].as_u64().unwrap();
        unknowns += p["quiddity_unknown"].as_u64().unwrap();
        let witness = &p["first_quiddity"];
        let [x, y, z]: [f64; 3] = serde_json::from_value(witness["point"].clone()).unwrap();
        assert_eq!(
            case["a"]["frame"]["origin"],
            serde_json::json!([0., 0., 0.])
        );
        assert_eq!(case["a"]["frame"]["z"], serde_json::json!([0., 0., 1.]));
        let section = &case["b"]["profile"][0];
        let contact = section[2]["conic"]["a"][1].as_f64().unwrap();
        assert!(z > 1. && z < contact);
        let edge = &section[1];
        let radius = if let Some(line) = edge.get("line") {
            let [[r0, z0], [r1, z1]]: [[f64; 2]; 2] = serde_json::from_value(line.clone()).unwrap();
            r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        } else {
            let [r0, z0]: [f64; 2] = serde_json::from_value(edge["arc"]["center"].clone()).unwrap();
            let d = case["feature"]["size"].as_f64().unwrap();
            assert_eq!(edge["arc"]["radius"], d);
            r0 + (d * d - (z - z0).powi(2)).sqrt()
        };
        let gap = radius - x.hypot(y);
        assert!(gap.abs() > 0.01);
        assert_eq!(witness["expected"], if gap > 0. { "In" } else { "Out" });
        assert_eq!(witness["occt"], witness["expected"]);
        assert_ne!(witness["quiddity"], witness["expected"]);
    }
    assert_eq!((ids.len(), misses, unknowns), (3, 8096, 315));
}

#[test]
fn ring_reader_disagreements_include_points_inside_the_original_union() {
    use serde_json::Value;
    for (group, expected) in [
        ("round128", [13, 1066, 478, 273, 202]),
        ("pilot130", [21, 1618, 768, 345, 410]),
    ] {
        let dir = Path::new("results").join(group);
        let read = |name: &str| -> Value {
            serde_json::from_slice(&fs::read(dir.join(name)).unwrap()).unwrap()
        };
        let pair = &read("comparison.json")["cases"][0];
        assert_eq!(pair["quiddity"]["outcome"], "fail");
        assert_eq!(pair["occt"]["outcome"], "timeout");
        let record = read("record.json");
        let case = record["cases"]
            .as_array()
            .unwrap()
            .iter()
            .find(|c| c["id"] == pair["id"])
            .unwrap();
        assert_eq!(case["a"]["op"], "union");
        for (name, centre, axis) in [
            ("a", [0., 0., 0.], [0., 0., 1.]),
            ("b", [16., 0., 0.], [0., 1., 0.]),
        ] {
            let ring = &case["a"][name];
            assert_eq!(ring["kind"], "torus");
            assert_eq!(ring["major"], 10.);
            assert_eq!(ring["minor"], 3.);
            assert_eq!(ring["frame"]["origin"], serde_json::json!(centre));
            assert_eq!(ring["frame"]["z"], serde_json::json!(axis));
        }
        assert_eq!(
            case["checks"]
                .as_array()
                .unwrap()
                .iter()
                .filter(|c| c["clause"] == "B15" && c["ok"] == false)
                .count(),
            2
        );
        let mut counts = [0; 5];
        let mut seen = BTreeSet::new();
        let csv = fs::read_to_string(dir.join("ring-points.csv")).unwrap();
        for line in csv.lines().skip(1) {
            let fields: Vec<_> = line.split(',').collect();
            let [batch, index, x, y, z, truth, q, occt] = fields[..] else {
                panic!("{line}")
            };
            let index = index.parse::<usize>().unwrap();
            assert!(index < 4096 && seen.insert((batch, index)));
            counts[match batch {
                "global" => 0,
                "near" => 1,
                _ => panic!("{batch}"),
            }] += 1;
            assert_ne!(q, truth);
            assert_eq!(occt, truth);
            if q == "Unknown" {
                counts[2] += 1;
            }
            let [x, y, z] = [x, y, z].map(|v| v.parse::<f64>().unwrap());
            let d1 = (x.hypot(y) - 10.).hypot(z);
            let d2 = ((x - 16.).hypot(z) - 10.).hypot(y);
            // A diagnostic subset only. All disputed points stay in the table.
            if d1.min(d2) < 2.99 {
                assert_eq!(truth, "In");
                counts[match q {
                    "Out" => 3,
                    "Unknown" => 4,
                    _ => panic!("{line}"),
                }] += 1;
            }
            if batch == "global" && index == 1255 {
                assert_eq!(q, "Out");
                assert!(d1.min(d2) < 1.76);
            }
        }
        assert!(seen.contains(&("global", 1255)));
        assert_eq!(counts, expected);
    }
}

#[test]
fn wider_crease_probes_distinguish_missing_hits_from_actual_creases() {
    use serde_json::Value;
    let num = |v: &Value| v.as_f64().unwrap();
    let point = |v: &Value| serde_json::from_value::<[f64; 3]>(v.clone()).unwrap();
    for (group, r, blind, entity) in [
        ("pilot99", 2.311728635720634, 276, "#741"),
        ("round99", 2.000002, 304, "#715"),
    ] {
        let read = |name: &str| -> Value {
            serde_json::from_slice(&fs::read(format!("results/{group}/{name}.json")).unwrap())
                .unwrap()
        };
        let trace = read("crease");
        let pair = &read("comparison")["cases"][0];
        assert_eq!(trace["id"], pair["id"]);
        assert_eq!(trace["sha256"], pair["exports"]["0005"]["sha256"]);
        assert_eq!(pair["quiddity"]["outcome"], "fail");
        let pilot = group == "pilot99";
        assert_eq!(pair["occt"]["outcome"], if pilot { "pass" } else { "fail" });
        assert_eq!(trace["face_entity"], entity);
        assert_eq!(trace["quiddity"]["seen"], 408);
        assert_eq!(trace["quiddity"]["blind"], blind);
        let missing = trace["quiddity"]["missing"].as_array().unwrap();
        assert_eq!(missing.len(), blind);
        let mut seen = BTreeSet::new();
        for hit in missing {
            let index = hit["index"].as_u64().unwrap();
            assert!(index < 408 && seen.insert(index));
            assert_eq!(hit["face"], 12);
            let [x, y, z] = point(&hit["point"]);
            let rho = (x - r).hypot(y - r);
            let major = r - 2.;
            let residual = |offset: f64| ((rho + offset).hypot(z - 2.) - 2.).abs();
            assert!(residual(-major) > 1e-7);
            if pilot {
                assert!(residual(major) < 1e-7);
            } else {
                assert!(residual(major) > 1e-7);
                assert!(residual(0.) < 1e-7);
            }
        }
        let errors = trace["q10_misses"].as_array().unwrap();
        assert_eq!(errors.len(), if pilot { 6 } else { 1 });
        for e in errors {
            let [x, y, z] = point(&e["point"]);
            assert!((0.0..r).contains(&x) && (0.0..r).contains(&y));
            // The last ball and the upright above its centre must stay clear.
            assert!((x - r).hypot(y - r).hypot((r - z).max(0.)) < r);
            if z < 2. {
                let inset = 2. - (4. - (z - 2.).powi(2)).sqrt();
                assert!(x.min(y) > inset);
            }
            assert_eq!(e["must_hold"], false);
            assert_eq!(e["occt"] == "Out", pilot);
            assert_eq!(e["quiddity"] == "Out", !pilot);
        }
        let ends = trace["occt"]["endpoints"].as_array().unwrap();
        if pilot {
            assert!(ends.is_empty());
            continue;
        }
        assert_eq!(ends.len(), 2);
        let crease = point(&trace["occt"]["creases"][0]);
        for (k, c) in crease.iter().enumerate() {
            assert_eq!(
                *c,
                (num(&ends[0]["point"][k]) + num(&ends[1]["point"][k])) / 2.
            );
        }
        for e in ends {
            let from = point(&e["from"]);
            let below = point(&e["below_floor"]);
            assert!(from.iter().all(|&v| v > r && v < 10.));
            assert_eq!(e["from_must_hold"], false);
            assert_eq!(e["below_must_hold"], true);
            assert_eq!(e["occt_sides"], "[Out, In]");
            assert!(below.iter().all(|&v| v > -4. && v < 0.));
            let d = point(&trace["along"]);
            let t = (below[2] - from[2]) / d[2];
            assert!((0..3).all(|i| (from[i] + t * d[i] - below[i]).abs() < 1e-12));
            let hits = e["hits"].as_array().unwrap();
            assert!(hits.len() == 1 && num(&hits[0]) > t && t > 0.);
        }
    }
}

#[test]
fn half_apple_disputes_match_the_cut_and_the_generating_arc() {
    use serde_json::{Value, json};
    let read = |name: &str| -> Value {
        serde_json::from_slice(&fs::read(format!("results/round66/{name}.json")).unwrap()).unwrap()
    };
    let points = read("apple-points");
    let comparison = read("comparison");
    let cases = recorded_cases("round66");
    let vector = |v: &Value| serde_json::from_value::<[f64; 3]>(v.clone()).unwrap();
    let mut counts = [0; 3];
    let mut ids = BTreeSet::new();
    assert_eq!(comparison["cases"].as_array().unwrap().len(), 7);
    for (j, row) in points.as_array().unwrap().iter().enumerate() {
        let id = row["id"].as_str().unwrap();
        assert!(ids.insert(id));
        let pair = &comparison["cases"][j];
        assert_eq!(pair["id"], id);
        assert_eq!(pair["occt"]["outcome"], "timeout");
        let c = cases.iter().find(|c| c["id"] == id).unwrap();
        assert_eq!(
            c["why"],
            "B9: classify gave no answer: failed: ambiguous STEP point"
        );
        let arc = &c["a"]["profile"][0][0]["arc"];
        assert_eq!(arc["center"], json!([3.0, 0.0]));
        assert_eq!(arc["radius"], 5.0);
        let a = &c["a"]["frame"];
        let b = &c["b"]["frame"];
        assert_eq!(c["b"]["size"], json!([24.0, 24.0, 12.0]));
        let origin = vector(&a["origin"]);
        for i in 0..3 {
            assert!((vector(&b["z"])[i] - vector(&a["x"])[i]).abs() < 1e-12);
            assert!(
                (vector(&b["origin"])[i] + 12. * (vector(&b["x"])[i] + vector(&b["y"])[i])
                    - origin[i])
                    .abs()
                    < 1e-12
            );
        }
        assert_eq!(row["points"], 4096);
        assert!(row["min_clearance"].as_f64().unwrap() > 8e-5);
        assert_eq!(row["sha256"].as_str().unwrap().len(), 64);
        let mut seen = BTreeSet::new();
        let before = counts[0];
        for d in row["disputed"].as_array().unwrap() {
            let index = d["index"].as_u64().unwrap();
            assert!(index < 4096 && seen.insert(index));
            let p = vector(&d["point"]);
            let [x, y, z] = ["x", "y", "z"].map(|k| {
                (0..3)
                    .map(|i| vector(&a[k])[i] * (p[i] - origin[i]))
                    .sum::<f64>()
            });
            let inside = x > 0. && (x.hypot(y) - 3.).hypot(z) < 5.;
            assert_eq!(d["expected"], if inside { "In" } else { "Out" });
            assert_eq!(d["occt"], d["expected"]);
            counts[match (d["quiddity"].as_str().unwrap(), inside) {
                ("Unknown", _) => 0,
                ("Out", true) => 1,
                ("In", false) => 2,
                _ => panic!(),
            }] += 1;
        }
        assert!(counts[0] > before);
    }
    assert_eq!(ids.len(), 7);
    assert_eq!(counts, [20, 26, 7]);
}

#[path = "../examples/support/fillet.rs"]
mod fillet;

#[test]
fn fillet_b15_witnesses_match_export_hashes_and_input_sections() {
    use serde_json::Value;
    let rows: Vec<Value> =
        serde_json::from_slice(&fs::read("results/pilot37/fillet-points.json").unwrap()).unwrap();
    let mut totals = [0u64; 3];
    let mut seen = BTreeSet::new();
    for batch in ["pilot37", "round37"] {
        let cases = recorded_cases(batch);
        let comparison: Value =
            serde_json::from_slice(&fs::read(format!("results/{batch}/comparison.json")).unwrap())
                .unwrap();
        for pair in comparison["cases"].as_array().unwrap() {
            let id = pair["id"].as_str().unwrap();
            assert!(seen.insert(id.to_owned()));
            let row = rows.iter().find(|r| r["id"] == id).unwrap();
            let c = cases.iter().find(|c| c["id"] == id).unwrap();
            assert!(c["why"].as_str().unwrap().contains("ambiguous STEP point"));
            assert_eq!(row["per_group"], 4096);
            assert!(row["min_margin"].as_f64().unwrap() > 2e-5);
            assert_eq!(row["calls"][0], "0002");
            for call in row["calls"].as_array().unwrap() {
                assert_eq!(
                    pair["exports"][call.as_str().unwrap()]["sha256"],
                    row["sha256"]
                );
            }
            let (r, poly) = fillet::section(&c["a"]);
            let f = c["feature"]["size"].as_f64().unwrap();
            let h = c["a"]["height"].as_f64().unwrap();
            let before = totals[0];
            for d in row["disputes"].as_array().unwrap() {
                assert!(matches!(d["group"].as_str(), Some("near" | "global")));
                assert!(d["first_index"].as_u64().unwrap() < 4096);
                let [x, y, z]: [f64; 3] = serde_json::from_value(d["point"].clone()).unwrap();
                // Horizontal slice radius above the start of the round.
                let dz = (z - h + f).max(0.);
                let reach = r - f + (f * f - dz * dz).max(0.).sqrt();
                let inside = z > 0. && z < h && fillet::distance(&poly, x, y) < reach;
                assert_eq!(d["expected"], if inside { "In" } else { "Out" });
                let q = d["quiddity"] != d["expected"];
                let o = d["occt"] != d["expected"];
                assert_ne!(q, o);
                let k = if o {
                    2
                } else if d["quiddity"] == "Unknown" {
                    0
                } else {
                    1
                };
                totals[k] += d["count"].as_u64().unwrap();
            }
            assert!(totals[0] > before);
        }
    }
    assert_eq!(rows.len(), 10);
    assert_eq!(seen.len(), 10);
    assert_eq!(totals, [1876, 6676, 2285]);
}

#[path = "../examples/support/chain_sections.rs"]
mod chain_sections;

#[test]
fn chain_and_clearance_witnesses_match_the_paired_steps_and_section_signs() {
    use serde_json::Value;
    let rows: Vec<Value> =
        serde_json::from_slice(&fs::read("results/chain-points.json").unwrap()).unwrap();
    assert_eq!(rows.len(), 4);
    for ((batch, counts), row) in [
        ("round8", vec![(74, 123)]),
        ("round34", vec![(79, 1430), (21, 694)]),
        ("pilot40", vec![(63, 0)]),
        ("round40", vec![(29, 0)]),
    ]
    .into_iter()
    .zip(rows)
    {
        let c = recorded_cases(batch)
            .into_iter()
            .find(|c| c["id"] == row["id"])
            .unwrap();
        assert!(c["why"].as_str().unwrap().contains("ambiguous STEP point"));
        let comparison: Value =
            serde_json::from_slice(&fs::read(format!("results/{batch}/comparison.json")).unwrap())
                .unwrap();
        let pair = comparison["cases"]
            .as_array()
            .unwrap()
            .iter()
            .find(|p| p["id"] == row["id"])
            .unwrap();
        assert_eq!(pair["occt"]["result"], "1e-7");
        let calls = row["calls"].as_array().unwrap();
        assert!(!calls.is_empty());
        for call in calls {
            assert_eq!(
                pair["exports"][call.as_str().unwrap()]["sha256"],
                row["sha256"]
            );
        }
        if batch.ends_with("40") {
            let (a, b) = (&c["a"], &c["b"]);
            assert_eq!(a["height"], 8.);
            assert_eq!(b["height"], 12.);
            assert_eq!(b["radius"], 2.0001);
            assert_eq!(a["profile"][1][0]["arc"]["radius"], 2.);
            assert_eq!(a["frame"]["z"], b["frame"]["z"]);
            for i in 0..3 {
                let offset = a["frame"]["origin"][i].as_f64().unwrap()
                    - b["frame"]["origin"][i].as_f64().unwrap();
                assert!((offset - 2. * a["frame"]["z"][i].as_f64().unwrap()).abs() < 1e-12);
            }
        }
        let groups = row["samples"].as_array().unwrap();
        assert_eq!(groups.len(), counts.len());
        for (sample, expected) in groups.iter().zip(counts) {
            assert_eq!(sample["points"], 4096);
            assert!(sample["min_margin"].as_f64().unwrap() > 0.0002);
            let mut tally = (0u64, 0u64);
            for d in sample["disputed"].as_array().unwrap() {
                assert!(d["first_index"].as_u64().unwrap() < 4096);
                let p = serde_json::from_value(d["point"].clone()).unwrap();
                let gap = match batch {
                    "round8" => chain_sections::chain(&c, p),
                    "round34" => chain_sections::turned(&c, p),
                    _ => chain_sections::clearance(&c, p),
                };
                assert!((gap - d["signed_margin"].as_f64().unwrap()).abs() < 1e-12);
                assert_eq!(d["expected"], if gap > 0. { "In" } else { "Out" });
                assert_eq!(d["occt"], d["expected"]);
                assert_ne!(d["quiddity"], d["expected"]);
                let n = d["count"].as_u64().unwrap();
                if d["quiddity"] == "Unknown" {
                    tally.0 += n
                } else {
                    tally.1 += n
                }
            }
            assert_eq!(tally, expected);
        }
    }
}

#[test]
fn opposite_box_differences_have_positive_oriented_volumes_despite_reader_failures() {
    use serde_json::Value;
    let read = |name: &str| -> Value {
        serde_json::from_slice(&fs::read(format!("results/round2/{name}.json")).unwrap()).unwrap()
    };
    let pairs = read("comparison");
    let data = read("boxes");
    let rows = data.as_array().unwrap();
    assert_eq!(rows.len(), 4);
    let mut missing = 0;
    for (i, pair) in pairs["cases"].as_array().unwrap().iter().enumerate() {
        assert_eq!(pair["quiddity"]["outcome"], "fail");
        assert_eq!(pair["occt"]["outcome"], "fail");
        let mut volumes = [0.; 2];
        for (j, call) in ["0006", "0007"].iter().enumerate() {
            let r = &rows[2 * i + j];
            assert_eq!(r["id"], pair["id"]);
            assert_eq!(r["call"], *call);
            let export = &pair["exports"][*call];
            assert_eq!(r["sha256"], export["sha256"]);
            let shells = r["shells"].as_array().unwrap();
            assert_eq!(shells.len(), j + 1);
            for shell in shells {
                let v = shell["signed_volume"].as_f64().unwrap();
                assert!(v > 0.);
                volumes[j] += v;
                let euler = shell["vertices"].as_i64().unwrap() + shell["faces"].as_i64().unwrap()
                    - shell["edges"].as_i64().unwrap();
                assert_eq!(euler, if j == 0 { 0 } else { 2 });
                assert!(
                    shell["orientation_disagreements"]
                        .as_array()
                        .unwrap()
                        .is_empty()
                );
                for k in [
                    "max_plane_residual",
                    "max_line_residual",
                    "max_difference_residual",
                ] {
                    assert!(shell[k].as_f64().unwrap() < 3e-15);
                }
            }
            // Recorded numerical agreement only. These checks do not score a case.
            assert!((volumes[j] - r["first_order_volume"].as_f64().unwrap()).abs() < 1e-13);
            let occt = r["occt"]["signed_volume"].as_f64().unwrap();
            let quiddity = r["quiddity_solids"].as_array().unwrap();
            assert_eq!(quiddity.len(), shells.len());
            if j == 0 {
                assert!(occt < 0. && export["occt"].is_null());
                assert_eq!(quiddity[0], export["quiddity"]);
            } else {
                assert!(export["quiddity"].is_null() && quiddity.contains(&Value::Null));
                missing += quiddity.iter().filter(|s| s.is_null()).count();
                assert!(occt > 0. && occt < volumes[j] / 3.);
                assert_eq!(r["occt"]["signed_volume"], export["occt"][0]);
            }
        }
        assert!((volumes[0] - volumes[1]).abs() < 1e-13);
    }
    assert_eq!(missing, 3);
}

#[test]
fn tangent_void_has_a_retraced_inner_wire_on_the_planar_wall() {
    use serde_json::{Value, json};
    let read = |name: &str| -> Value {
        serde_json::from_slice(&fs::read(format!("results/{name}.json")).unwrap()).unwrap()
    };
    let traces = read("pilot82/contact");
    let comparison = read("round82/comparison");
    let pair = &comparison["cases"][0];
    assert_eq!(traces[0]["label"], pair["id"]);
    for call in ["0006", "0013"] {
        let export = &pair["exports"][call];
        assert_eq!(traces[0]["sha256"], export["sha256"]);
        assert_eq!(traces[0]["issues"], export["occt_issues"]);
        assert!(export["quiddity"].is_null());
    }
    for (idx, row) in traces.as_array().unwrap().iter().enumerate() {
        let (cube, cylinder) = if idx == 0 { (1000., 24.) } else { (512., 4.) };
        assert!(
            (row["volume"].as_f64().unwrap() - (cube - cylinder * std::f64::consts::PI)).abs()
                < 1e-10
        );
        if idx == 2 {
            assert_eq!(row["label"], "clear");
            for key in ["issues", "wires", "entities"] {
                assert_eq!(row[key], json!([]));
            }
            continue;
        }
        assert_eq!(
            row["wires"],
            json!([{"face":6,"wire":2,"status":"BRepCheck_SelfIntersectingWire"}])
        );
        let entities: BTreeMap<usize, &str> = row["entities"]
            .as_array()
            .unwrap()
            .iter()
            .map(|e| {
                let (id, body) = e.as_str().unwrap().split_once('=').unwrap();
                (id[1..].parse().unwrap(), body)
            })
            .collect();
        let refs = |id: usize, kind: &str| -> Vec<usize> {
            let line = entities[&id];
            assert_eq!(line.split_once('(').unwrap().0, kind);
            line.split('#')
                .skip(1)
                .map(|s| s.split([',', ')']).next().unwrap().parse().unwrap())
                .collect()
        };
        let face = if idx == 0 { 342 } else { 333 };
        let fields = refs(face, "ADVANCED_FACE");
        assert!(entities[&fields[2]].starts_with("PLANE("));
        let wire = refs(fields[1], "FACE_BOUND")[0];
        let turns = refs(wire, "EDGE_LOOP");
        assert_eq!(turns.len(), 2);
        assert!(entities[&turns[0]].ends_with(".F.);"));
        assert!(entities[&turns[1]].ends_with(".T.);"));
        let segment = |turn: usize| {
            let edge = refs(turn, "ORIENTED_EDGE")[0];
            let e = refs(edge, "EDGE_CURVE");
            assert_ne!(e[0], e[1]);
            let line = refs(refs(e[2], "SURFACE_CURVE")[0], "LINE");
            (e[0], e[1], line[0], entities[&line[1]])
        };
        assert_eq!(segment(turns[0]), segment(turns[1]));
    }
    assert_eq!(traces.as_array().unwrap().len(), 3);
}

#[test]
fn twisted_sweep_knot_records_match_the_spindle_requests_and_paired_hashes() {
    use serde_json::Value;
    let read = |name: &str| -> Value {
        serde_json::from_slice(&fs::read(format!("results/round85/{name}.json")).unwrap()).unwrap()
    };
    let report = read("record");
    let paired = read("comparison");
    let rows = read("sweep-knots");
    let knots = rows.as_array().unwrap();
    assert_eq!(knots.len(), 2);
    for (i, r) in knots.iter().enumerate() {
        let pair = &paired["cases"][i];
        assert_eq!(pair["id"], r["id"]);
        assert_eq!(pair["exports"]["0001"]["sha256"], r["sha256"]);
        let case = report["cases"]
            .as_array()
            .unwrap()
            .iter()
            .find(|c| c["id"] == r["id"])
            .unwrap();
        assert_eq!(case["outcome"], "timeout");
        let a = &case["a"];
        assert_eq!(a["twist"], 128. * std::f64::consts::TAU);
        assert_eq!(a["profile"][0][0]["arc"]["radius"], 0.5);
        assert_eq!(
            a["profile"][0][0]["arc"]["center"],
            serde_json::json!([1.5, 0.0])
        );
        for (j, ctrl) in a["path"]["ctrl"].as_array().unwrap().iter().enumerate() {
            assert_eq!(ctrl[0], 0.);
            assert_eq!(ctrl[1], 0.);
            assert!((ctrl[2].as_f64().unwrap() - 10. * j as f64 / 3.).abs() < 1e-13);
        }
        assert_eq!(r["angular_knots"], 2774);
        assert_eq!(r["section_knots"], 5);
        assert_eq!(r["control_references"], 9 * (7 * 2773 + 1));
        for field in ["max_axial_error", "max_radius_error"] {
            assert!((0.0..8e-15).contains(&r[field].as_f64().unwrap()));
        }
    }
}

#[test]
fn isolated_stage_traces_account_for_the_six_original_timeouts() {
    use serde_json::Value;
    let rows: Vec<Value> =
        serde_json::from_slice(&fs::read("results/reader-stages.json").unwrap()).unwrap();
    assert_eq!(rows.len(), 6);
    let mut seen = BTreeSet::new();
    for row in &rows {
        let id = row["id"].as_str().unwrap();
        assert!(seen.insert(id));
        let sweep = id.starts_with("sweeps-twisted-");
        let batch = if sweep { "round85" } else { "round74" };
        let call = if sweep { "0001" } else { "0004" };
        assert_eq!(row["call"], call);
        let report: Value =
            serde_json::from_slice(&fs::read(format!("results/{batch}/comparison.json")).unwrap())
                .unwrap();
        let pair = report["cases"]
            .as_array()
            .unwrap()
            .iter()
            .find(|p| p["id"] == id)
            .unwrap();
        assert_eq!(pair["quiddity"]["outcome"], "timeout");
        assert_eq!(pair["occt"]["outcome"], "timeout");
        if sweep {
            assert_eq!(pair["exports"][call]["sha256"], row["sha256"]);
        } else {
            assert!(pair["exports"].get(call).is_none());
        }
        let hash = row["sha256"].as_str().unwrap();
        assert!(hash.len() == 64 && hash.bytes().all(|b| b.is_ascii_hexdigit()));
        let queries = row["queries"].as_array().unwrap();
        assert_eq!(queries.len(), 4);
        for reader in ["occt", "quiddity"] {
            for op in ["check", "mass"] {
                let q = queries
                    .iter()
                    .find(|q| q["reader"] == reader && q["operation"] == op)
                    .unwrap();
                let t = q["trace"].as_array().unwrap();
                assert_eq!(t[0]["stage"], "load");
                if sweep && reader == "occt" {
                    assert_eq!(t.len(), 1);
                    assert_eq!(t[0]["timeout_seconds"], 60);
                } else {
                    assert!(t[0]["ms"].as_u64().unwrap() < 60000);
                    assert_eq!(t[1]["stage"], op);
                    if op == "check" {
                        assert_eq!(t[2]["result"], serde_json::json!([]));
                    } else {
                        assert_eq!(t.len(), 2);
                        assert_eq!(t[1]["timeout_seconds"], 60);
                    }
                }
            }
        }
    }
}

#[test]
fn public_skin_evidence_is_pinned_and_separate_from_the_slab_cases() {
    use serde_json::Value;
    let path = Path::new("evidence/discovery/dec26");
    let files = fs::read_to_string(path.join("files.csv")).unwrap();
    let mut versions = BTreeMap::new();
    let mut hashes = BTreeSet::new();
    for line in files.lines().skip(1) {
        let fields: Vec<_> = line.split(',').collect();
        assert_eq!(fields.len(), 8);
        assert!(fields[0].contains(&format!("/blob/{}/", fields[1])));
        assert_eq!(fields[1].len(), 40);
        assert!(!fields[2].is_empty() && !fields[3].is_empty());
        assert_eq!(fields[4].len(), 40);
        assert_eq!(fields[5].len(), 64);
        *versions.entry(fields[6]).or_insert(0) += 1;
        if fields[6] != "STEP" {
            hashes.insert(fields[5]);
        }
    }
    assert_eq!(
        versions,
        BTreeMap::from([("2", 63), ("3", 211), ("STEP", 5)])
    );
    assert_eq!(hashes.len(), 255);
    let measures: Vec<Value> =
        serde_json::from_slice(&fs::read(path.join("skin.json")).unwrap()).unwrap();
    assert_eq!(measures.len(), 4);
    for (row, face) in measures.iter().zip([19080, 20031, 22122, 23147]) {
        assert_eq!(row["surface"], face);
        let ids = row["opposite_points"].as_array().unwrap();
        assert_eq!(ids.len(), 4);
        assert_eq!(
            ids.iter()
                .map(|v| v.as_u64().unwrap())
                .collect::<BTreeSet<_>>()
                .len(),
            4
        );
        for (field, upper) in [
            ("max_grid_error_mm", 1.6e-14),
            ("max_normal_offset_error_mm", 2e-12),
        ] {
            assert!((0.0..upper).contains(&row[field].as_f64().unwrap()));
        }
    }
    let index = fs::read_to_string("results/cases.csv").unwrap();
    let slab: Vec<_> = index
        .lines()
        .filter(|l| l.ends_with(",no direct slab constructor"))
        .collect();
    assert_eq!(slab.len(), 121);
    assert!(
        slab.iter()
            .all(|l| l.contains(",B - No public evidence either way,"))
    );
}

#[test]
fn paired_face_mass_covers_every_distinct_spheroid_export() {
    let mut exports = BTreeMap::new();
    for batch in ["pilot90", "round90"] {
        let record: serde_json::Value =
            serde_json::from_slice(&fs::read(format!("results/{batch}/comparison.json")).unwrap())
                .unwrap();
        for case in record["cases"].as_array().unwrap() {
            for (call, data) in case["exports"].as_object().unwrap() {
                exports.insert(
                    (case["id"].as_str().unwrap().to_owned(), call.clone()),
                    data["sha256"].as_str().unwrap().to_owned(),
                );
            }
        }
    }
    assert_eq!(exports.len(), 274);
    let mut seen = BTreeSet::new();
    let mut faces = BTreeSet::new();
    let mut absent = BTreeMap::new();
    let mut counts = BTreeMap::new();
    for line in include_str!("../results/pilot90/face-mass.csv")
        .lines()
        .skip(1)
    {
        let fields: Vec<_> = line.split(',').collect();
        let [
            id,
            call,
            hash,
            solid,
            refused,
            shell,
            face,
            geometry,
            available,
            budget,
            _,
            _,
            pole,
            net,
        ] = fields[..]
        else {
            panic!("{line}")
        };
        assert_eq!(exports[&(id.to_owned(), call.to_owned())], hash);
        assert!(faces.insert((hash, solid, face)));
        seen.insert(hash);
        assert_eq!((refused, budget, net), ("false", "false", ""));
        if geometry == "SURFACE_OF_REVOLUTION" {
            *counts.entry((pole, available)).or_insert(0) += 1;
        } else {
            assert_eq!((pole, available), ("", "true"));
        }
        if available == "false" {
            assert_eq!(shell, "false");
            *absent.entry(hash).or_insert(0) += 1;
        }
    }
    assert_eq!(seen, exports.values().map(String::as_str).collect());
    assert_eq!((faces.len(), seen.len(), absent.len()), (526, 166, 90));
    assert_eq!(
        counts,
        BTreeMap::from([
            (("start", "true"), 102),
            (("end", "true"), 58),
            (("end", "false"), 94)
        ])
    );
    let mut missing = BTreeMap::new();
    for row in include_str!("../results/pilot90/mass.csv").lines().skip(1) {
        let hash = row.split(',').nth(3).unwrap();
        *missing.entry(absent[hash]).or_insert(0) += 1;
    }
    assert_eq!(missing, BTreeMap::from([(1, 64), (2, 4)]));
}

#[test]
fn loft_retests_check_every_original_outline_on_the_same_exports() {
    let mut outlines = BTreeMap::new();
    for line in include_str!("../results/pilot44/outline.csv")
        .lines()
        .skip(1)
    {
        let fields: Vec<_> = line.split(',').collect();
        let [id, hash, points, edge, face, low, high] = fields[..] else {
            panic!("{line}")
        };
        let [edge, face, low, high] = [edge, face, low, high].map(|s| s.parse::<f64>().unwrap());
        assert!((0.0..=1e-7).contains(&edge) && (0.0..=1e-7).contains(&face));
        assert!(low > 1e-7 && high >= low && high <= 2.);
        assert!(
            outlines
                .insert(id, (hash, points.parse::<usize>().unwrap()))
                .is_none()
        );
    }
    let mut counts = [0; 4];
    for batch in ["pilot44", "round44"] {
        let repeated = recorded_cases(&format!("{batch}/retest"));
        let pairs: serde_json::Value = serde_json::from_slice(
            &fs::read(format!("results/{batch}/retest/comparison.json")).unwrap(),
        )
        .unwrap();
        for case in repeated {
            if case["family"] != "lofts-smooth" {
                assert_eq!(case["outcome"], "pass");
                counts[0] += 1;
                continue;
            }
            let id = case["id"].as_str().unwrap();
            let (hash, n) = outlines.remove(id).unwrap();
            let joins: serde_json::Value = serde_json::from_slice(
                &fs::read(format!("results/{batch}/joins/{id}.json")).unwrap(),
            )
            .unwrap();
            let pair = pairs["cases"]
                .as_array()
                .unwrap()
                .iter()
                .find(|p| p["id"] == id)
                .unwrap();
            assert_eq!(pair["exports"]["0001"]["sha256"], hash);
            assert_eq!(joins["step_sha256"], hash);
            assert_eq!(joins["joins"].as_array().unwrap().len() * 8, n);
            let checks = case["checks"].as_array().unwrap();
            let q7 = checks.iter().find(|c| c["clause"] == "Q7").unwrap();
            assert_eq!(q7["ok"], false);
            assert_eq!(q7["counts"][0]["got"], n);
            let q11 = checks.iter().find(|c| c["clause"] == "Q11").unwrap();
            counts[1] += n;
            counts[2 + usize::from(q11["ok"].as_bool().unwrap())] += 1;
        }
    }
    assert!(outlines.is_empty());
    assert_eq!(counts, [6, 408, 11, 13]);
}

#[test]
fn normal_retests_complete_the_tight_chain_scans() {
    use sha2::{Digest, Sha256};
    let mut inputs = BTreeSet::new();
    for line in include_str!("../results/pilot24/sources.csv")
        .lines()
        .skip(1)
    {
        let fields: Vec<_> = line.split(',').collect();
        let [id, call, file, hash, step] = fields[..] else {
            panic!("{line}")
        };
        assert!(matches!(
            (call, file),
            ("0001", "base.part") | ("0002", "edit.part")
        ));
        let source = fs::read(format!("suite/cases/{id}/{file}")).unwrap();
        let actual: String = Sha256::digest(&source)
            .iter()
            .map(|b| format!("{b:02x}"))
            .collect();
        assert_eq!(hash, actual);
        assert!(step.len() == 64 && step.bytes().all(|c| c.is_ascii_hexdigit()));
        assert!(inputs.insert((id.to_owned(), file)));
    }
    let mut counts = [0usize; 4];
    for batch in ["pilot24", "round24"] {
        let original = recorded_cases(batch);
        for case in recorded_cases(&format!("{batch}/retest")) {
            let id = case["id"].as_str().unwrap();
            let old = original.iter().find(|c| c["id"] == id).unwrap();
            assert_eq!(case["result"], "1e-7");
            for name in ["base.part", "edit.part"] {
                assert!(inputs.remove(&(id.to_owned(), name)));
            }
            if case["family"] != "fillet-chains-tight" {
                counts[0] += 1;
                continue;
            }
            counts[1] += 1;
            let mut points = 0;
            for clause in ["Q11", "Q13"] {
                let check = |c: &serde_json::Value| {
                    c["checks"]
                        .as_array()
                        .unwrap()
                        .iter()
                        .find(|v| v["clause"] == clause)
                        .unwrap()
                        .clone()
                };
                assert_eq!(check(old)["ran"], false);
                let current = check(&case);
                assert_eq!(current["ok"], true);
                let words: Vec<_> = current["detail"]
                    .as_str()
                    .unwrap()
                    .split_whitespace()
                    .collect();
                assert_eq!(words[0], "0");
                if clause == "Q11" {
                    counts[2] += words[3].parse::<usize>().unwrap();
                    assert_eq!(words[5], "0");
                    points = words[7].parse::<usize>().unwrap();
                } else {
                    assert_eq!(points, words[2].parse::<usize>().unwrap());
                    counts[3] += points;
                }
            }
        }
    }
    assert_eq!(counts, [6, 20, 78493, 12446]);
    assert!(inputs.is_empty());
}

#[test]
fn supplied_measurement_stock_and_chain_exports_are_pinned() {
    use sha2::{Digest, Sha256};
    let mut programs = BTreeSet::new();
    let mut hashes = BTreeMap::new();
    for (csv, stem, rows) in [
        (
            include_str!("../results/measurement-inputs.csv"),
            true,
            2023,
        ),
        (include_str!("../results/pilot86/sources.csv"), false, 96),
        (include_str!("../results/pilot118/sources.csv"), false, 140),
    ] {
        assert_eq!(csv.lines().skip(1).count(), rows);
        for line in csv.lines().skip(1) {
            let f: Vec<_> = line.split(',').collect();
            let id = f[0];
            let (file, hash, step) = if stem {
                (format!("{}.part", f[1]), f[2], f[3])
            } else {
                hashes.insert((id, f[1]), f[4]);
                (f[2].to_owned(), f[3], f[4])
            };
            let bytes = fs::read(format!("suite/cases/{id}/{file}")).unwrap();
            let got: String = Sha256::digest(bytes)
                .iter()
                .map(|b| format!("{b:02x}"))
                .collect();
            assert_eq!(got, hash);
            assert!(step.len() == 64 && step.bytes().all(|c| c.is_ascii_hexdigit()));
            assert!(programs.insert((id, file)));
        }
    }
    let mut pairs = BTreeSet::new();
    let mut common = vec!["id,i,j".to_string()];
    for row in include_str!("../results/assembly-pairs.csv")
        .lines()
        .skip(1)
    {
        let f: Vec<_> = row.split(',').collect();
        let i = f[1].parse::<usize>().unwrap();
        let j = f[2].parse::<usize>().unwrap();
        assert!(i < j && pairs.insert((f[0], i, j)));
        for n in [i, j] {
            assert!(programs.contains(&(f[0], format!("part-{n:03}.part"))));
        }
        if f[3].is_empty() {
            assert_eq!(f[6], "0");
            let low = f[7].parse::<f64>().unwrap();
            let high = f[8].parse::<f64>().unwrap();
            assert!(high >= 0. && (high - low).abs() <= brep_conformance::run::TOLERANCE / 100.);
            continue;
        }
        assert!(f[6].parse::<f64>().unwrap() > 0.);
        assert_eq!(f[5].len(), 64);
        common.push(f[..3].join(","));
        let file = format!("common-{i:03}-{j:03}.part");
        let bytes = fs::read(format!("suite/cases/{}/{file}", f[0])).unwrap();
        let hash: String = Sha256::digest(bytes)
            .iter()
            .map(|b| format!("{b:02x}"))
            .collect();
        assert_eq!(hash, f[4]);
        assert!(programs.insert((f[0], file)));
    }
    assert_eq!((pairs.len(), common.len() - 1), (898, 462));
    assert_eq!(
        common.join("\n"),
        include_str!("../evidence/assembly-intersections.csv").trim_end()
    );
    let mut counts = [0; 2];
    for row in include_str!("../results/cases.csv").lines().skip(1) {
        let fields: Vec<_> = row.split(',').collect();
        let id = fields[0];
        let clause = match fields[9] {
            "project" => Some("B38"),
            "section" => Some("B35"),
            "display" => Some("B42"),
            "assembly" => Some("B27"),
            _ => None,
        };
        if let Some(clause) = clause {
            assert_eq!(fields[1], "2");
            assert_eq!(&fields[3..5], &["pass", "Pass"]);
            assert!(fields[11].is_empty());
            let report: serde_json::Value =
                serde_json::from_slice(&fs::read(Path::new("results").join(fields[5])).unwrap())
                    .unwrap();
            let case = report["cases"]
                .as_array()
                .unwrap()
                .iter()
                .find(|case| case["id"] == id)
                .unwrap();
            assert_eq!(case["outcome"], "pass", "{id}");
            let checks = case["checks"].as_array().unwrap();
            assert!(checks.iter().any(|c| c["clause"] == clause), "{id}");
            assert!(checks.iter().all(|c| c["ok"] == true), "{id}");
            counts[0] += 1;
        } else if matches!(
            fields[8],
            "chain-move-and-back" | "chain-across-a-mirror-join" | "mirror-joins"
        ) {
            assert_eq!(&fields[3..5], &["pass", "Pass"]);
            counts[1] += 1;
        } else {
            continue;
        }
        let dir = Path::new("suite/cases").join(id);
        let index: serde_json::Value =
            serde_json::from_slice(&fs::read(dir.join("index.json")).unwrap()).unwrap();
        for file in index["programs_and_springcraft_alternatives"]
            .as_object()
            .unwrap()
            .keys()
        {
            assert!(programs.remove(&(id, file.clone())));
        }
        if fields[8] == "chain-move-and-back" {
            assert_eq!(index["round_trip"]["step-01.part"], "base.part");
            assert_eq!(index["round_trip"]["step-02.part"], "step-01.part");
        }
    }
    assert!(programs.is_empty());
    assert_eq!(counts, [131, 72]);
    let mut poses = BTreeSet::new();
    for row in include_str!("../results/pilot118/placement.csv")
        .lines()
        .skip(1)
    {
        let fields: Vec<_> = row.split(',').collect();
        let key = (fields[0], fields[1]);
        assert_eq!(hashes[&key], fields[2]);
        assert!(poses.insert(key));
        assert!((0.0..=1e-7).contains(&fields[8].parse::<f64>().unwrap()));
    }
    assert_eq!(poses.len(), 60);
}

#[test]
fn draft_requests_share_the_horizontal_neutral_plane() {
    use brep_conformance::generate::{self, Act};
    let mut count = 0;
    for case in generate::cases(1) {
        if let Some(edit) = case.feature.filter(|f| f.act == Act::Draft) {
            assert_eq!(edit.pull, Some(([0.; 3], [0., 0., 1.])), "{}", case.id);
            count += 1;
        }
    }
    assert_eq!(count, 64);
}

#[test]
fn drawing_pilots_are_separate_and_preserve_judge_marks() {
    let mut seen = BTreeSet::new();
    for (name, count, passes) in [("initial", 9, 6), ("pilot", 9, 7), ("expansion", 27, 18)] {
        let base = Path::new("pilots/drawings");
        let data: serde_json::Value =
            serde_json::from_slice(&fs::read(base.join(format!("{name}.json"))).unwrap()).unwrap();
        let cases = data["cases"].as_array().unwrap();
        let selection = if name == "initial" { "pilot" } else { name };
        let ids = fs::read_to_string(base.join(format!("{selection}.ids"))).unwrap();
        assert_eq!(ids.lines().count(), count);
        assert_eq!(cases.len(), count);
        assert_eq!(
            cases.iter().filter(|c| c["outcome"] == "pass").count(),
            passes
        );
        for (id, c) in ids.lines().zip(cases) {
            assert_eq!(c["id"], id);
            assert_eq!(c["outcome"] == "pass", c["result"] == "1e-7");
            if name != "initial" {
                assert!(seen.insert(id.to_owned()));
            }
            if name == "expansion" {
                assert_eq!(c["family"], "projections");
            }
        }
    }
    assert_eq!(
        seen.iter()
            .filter(|s| s.starts_with("projections-"))
            .count(),
        30
    );
}

#[test]
fn projection_misses_have_independent_marks_on_the_same_bytes() {
    let base = Path::new("results/round116/retest");
    let read = |f: &str| -> serde_json::Value {
        serde_json::from_slice(&fs::read(base.join(f)).unwrap()).unwrap()
    };
    let primary = read("record.json");
    let secondary = read("occt.json");
    let pairs = read("comparison.json");
    assert_eq!(
        primary,
        serde_json::from_str::<serde_json::Value>(include_str!(
            "../pilots/drawings/expansion.json"
        ))
        .unwrap()
    );
    let failures: Vec<_> = primary["cases"]
        .as_array()
        .unwrap()
        .iter()
        .filter(|c| c["outcome"] == "fail")
        .collect();
    assert_eq!(failures.len(), 9);
    assert_eq!(secondary["cases"].as_array().unwrap().len(), 9);
    assert_eq!(pairs["cases"].as_array().unwrap().len(), 9);
    for (i, c) in failures.iter().enumerate() {
        let pair = &pairs["cases"][i];
        let other = &secondary["cases"][i];
        let id = c["id"].as_str().unwrap();
        assert_eq!(pair["id"], id);
        assert_eq!(other["id"], id);
        assert_eq!(other["a"], c["a"]);
        assert_eq!(other["result"], "1e-7");
        assert_eq!(pair["marks_differ"], true);
        assert_eq!(pair["quiddity"]["why"], c["why"]);
        assert_eq!(pair["occt"]["outcome"], "pass");
        let exports = pair["exports"].as_object().unwrap();
        let last = exports.keys().max().unwrap();
        let hash = exports[last]["sha256"].as_str().unwrap();
        assert!(
            include_str!("../results/measurement-inputs.csv")
                .lines()
                .any(|s| s.starts_with(&format!("{id},a,")) && s.ends_with(hash))
        );
    }
}

#[test]
fn section_controls_match_recorded_export_hashes_and_judge_closure() {
    let mut ids = BTreeSet::new();
    let mut counts = [0; 4];
    for row in include_str!("../results/section-audit.csv").lines().skip(1) {
        let cols: Vec<_> = row.split(',').collect();
        let (id, hash) = (cols[0], cols[1]);
        assert!(ids.insert(id));
        assert!(
            include_str!("../results/measurement-inputs.csv")
                .lines()
                .any(|r| r.starts_with(&format!("{id},a,")) && r.ends_with(hash))
        );
        let case = include_str!("../results/cases.csv")
            .lines()
            .find(|r| r.split(',').next() == Some(id))
            .unwrap();
        let fields: Vec<_> = case.split(',').collect();
        let path = fields[5].strip_suffix("record.json").unwrap();
        match cols[5] {
            "1" if cols[7].parse::<f64>().unwrap() > brep_conformance::run::SAME => {
                counts[3] += 1;
            }
            "1" | "2" => {
                assert_eq!(fields[3], "pass");
                counts[0] += 1;
                continue;
            }
            "0" => {
                assert_eq!(cols[4], "0");
                counts[1] += 1;
            }
            "open" => {
                assert!(cols[8].parse::<usize>().unwrap() > 0);
                assert!(cols[9].parse::<f64>().unwrap() > brep_conformance::run::SAME);
                counts[2] += 1;
            }
            _ => panic!("unexpected section {id}"),
        }
        let path = if path == "pilot120/straight/" {
            assert_eq!(fields[3], "pass");
            "pilot120/sections/".to_string()
        } else if let Some(group) = path.strip_suffix("radial/") {
            assert_eq!(fields[3], "pass");
            if group == "pilot116/" {
                format!("{group}sections/")
            } else {
                format!("{group}curved/")
            }
        } else {
            assert_eq!(fields[3], "fail");
            path.to_owned()
        };
        let pairs: serde_json::Value =
            serde_json::from_slice(&fs::read(format!("results/{path}comparison.json")).unwrap())
                .unwrap();
        let pair = pairs["cases"]
            .as_array()
            .unwrap()
            .iter()
            .find(|c| c["id"] == id)
            .unwrap();
        assert_eq!(pair["exports"]["0001"]["sha256"], hash);
        assert_eq!(pair["quiddity"]["outcome"], "fail");
        assert_eq!(pair["occt"]["result"], "1e-7");
        assert_eq!(pair["marks_differ"], true);
    }
    assert_eq!(counts, [17, 6, 4, 3]);
}

#[test]
fn display_retests_cover_every_nonspherical_input_and_retain_cone_refusals() {
    let mut groups = BTreeMap::new();
    let mut passed = BTreeSet::new();
    for batch in ["pilot117", "round117"] {
        let report: serde_json::Value = serde_json::from_slice(
            &fs::read(format!("results/{batch}/retest/record.json")).unwrap(),
        )
        .unwrap();
        for c in report["cases"].as_array().unwrap() {
            assert_eq!(c["result"], "1e-7");
            assert!(
                c["checks"]
                    .as_array()
                    .unwrap()
                    .iter()
                    .all(|q| q["clause"] == "B42" && q["ok"] == true)
            );
            assert!(passed.insert(c["id"].as_str().unwrap().to_owned()));
            *groups
                .entry(c["test"].as_str().unwrap().to_owned())
                .or_insert(0) += 1;
        }
    }
    assert_eq!(groups.len(), 6);
    assert!(!groups.contains_key("queries/display-of-a-sphere"));
    assert!(groups.values().all(|&n| n == 4));
    let before: serde_json::Value =
        serde_json::from_str(include_str!("../pilots/displays/round/record.json")).unwrap();
    let after: serde_json::Value =
        serde_json::from_str(include_str!("../pilots/displays/round/apex.json")).unwrap();
    let mut changed = 0;
    for (i, c) in before["cases"].as_array().unwrap().iter().enumerate() {
        let replay = &after["cases"][i];
        assert_eq!(replay["id"], c["id"]);
        assert_eq!(replay["a"], c["a"]);
        assert_eq!(replay["result"], "1e-7");
        assert!(passed.contains(c["id"].as_str().unwrap()));
        if c["outcome"] != "pass" {
            assert_eq!(c["test"], "queries/display-of-a-cone");
            assert_eq!(c["why"], "display: failed: missing vertex normal");
            changed += 1;
        }
    }
    assert_eq!(changed, 3);
}

#[test]
fn assembly_pilot_and_expansion_cover_all_sizes() {
    let mut sizes = BTreeMap::new();
    for row in include_str!("../results/measurement-inputs.csv")
        .lines()
        .filter(|l| l.starts_with("assemblies-"))
    {
        *sizes
            .entry(row.split(',').next().unwrap())
            .or_insert(0usize) += 1;
    }
    let mut expected = BTreeSet::new();
    for range in [1..=15, 16..=45, 46..=usize::MAX] {
        let ids: Vec<_> = sizes
            .iter()
            .filter(|(_, n)| range.contains(n))
            .map(|(&id, _)| id)
            .collect();
        expected.extend([ids[0], ids[ids.len() / 2], ids[ids.len() - 1]]);
    }
    for group in ["pilot", "expansion"] {
        let base = format!("pilots/assemblies/{group}");
        let list = fs::read_to_string(format!("{base}.ids")).unwrap();
        let mut ids: BTreeSet<_> = list.lines().collect();
        if group == "pilot" {
            assert_eq!(ids, expected);
        }
        let report: serde_json::Value =
            serde_json::from_slice(&fs::read(format!("{base}.json")).unwrap()).unwrap();
        for case in report["cases"].as_array().unwrap() {
            let id = case["id"].as_str().unwrap();
            assert!(ids.remove(id) && sizes.remove(id).is_some());
            assert_eq!(case["outcome"], "pass");
            assert_eq!(case["result"], "1e-7");
            let checks = case["checks"].as_array().unwrap();
            assert_eq!(checks.len(), 2);
            assert!(
                checks
                    .iter()
                    .all(|c| c["clause"] == "B27" && c["ok"] == true)
            );
        }
        assert!(ids.is_empty());
    }
    assert!(sizes.is_empty());
}

#[test]
fn sphere_display_retests_check_convergence_and_sampled_deflection() {
    let mut verified = BTreeSet::new();
    for batch in ["pilot117", "round117"] {
        let report: serde_json::Value = serde_json::from_slice(
            &fs::read(format!("results/{batch}/spheres/record.json")).unwrap(),
        )
        .unwrap();
        for c in report["cases"].as_array().unwrap() {
            assert_eq!(c["test"], "queries/display-of-a-sphere");
            assert_eq!(c["result"], "1e-7");
            let checks = c["checks"].as_array().unwrap();
            assert!(
                !checks.is_empty()
                    && checks
                        .iter()
                        .all(|q| q["clause"] == "B42" && q["ok"] == true)
            );
            assert!(verified.insert(c["id"].as_str().unwrap().to_owned()));
        }
    }
    assert_eq!(verified.len(), 4);
    let mut retry = BTreeMap::new();
    let mut repeats = 0;
    for row in include_str!("../pilots/displays/spheres/meshes.csv")
        .lines()
        .skip(1)
    {
        let f: Vec<_> = row.split(',').collect();
        assert!(
            include_str!("../results/measurement-inputs.csv")
                .lines()
                .any(|s| s.starts_with(f[0]) && s.ends_with(f[1]))
        );
        assert_eq!(f[3], "0.15");
        assert!(verified.contains(f[0]));
        let previous = retry.remove(f[0]).unwrap_or(0usize);
        assert_eq!(f[2], ["0.01", "0.005", "0.0025"][previous]);
        if f[5] == "true" && f[6].parse::<f64>().unwrap() <= 0.01 && f[7] == "0" {
            assert!(verified.remove(f[0]));
        } else {
            assert!(previous < 2);
            retry.insert(f[0], previous + 1);
            repeats += 1;
        }
    }
    assert!(verified.is_empty() && retry.is_empty());
    assert_eq!(repeats, 3);
}

#[test]
fn radial_sections_retain_step_identity_and_chord_bound() {
    let audit: serde_json::Value =
        serde_json::from_str(include_str!("../pilots/ray-sections/sampling.json")).unwrap();
    let mut ids = BTreeSet::new();
    let check = |c: &serde_json::Value| {
        assert_eq!(c["result"], "1e-7");
        let checks = c["checks"].as_array().unwrap();
        assert_eq!(checks.len(), 3);
        assert!(
            checks
                .iter()
                .all(|q| q["clause"] == "B35" && q["ok"] == true)
        );
    };
    for group in ["pilot116", "round116", "pilot120", "round120"] {
        let report: serde_json::Value = serde_json::from_slice(
            &fs::read(format!("results/{group}/radial/record.json")).unwrap(),
        )
        .unwrap();
        for c in report["cases"].as_array().unwrap() {
            check(c);
            let id = c["id"].as_str().unwrap();
            assert!(ids.insert(id.to_owned()));
            let hash = audit[id]["step_sha256"].as_str().unwrap();
            assert!(
                include_str!("../results/measurement-inputs.csv")
                    .lines()
                    .any(|r| r.starts_with(&format!("{id},a,")) && r.ends_with(hash))
            );
            let r = &audit[id]["sampling"];
            let angle = std::f64::consts::TAU / r["rays"].as_f64().unwrap();
            let bound = r["radius"].as_f64().unwrap() * angle.powi(2)
                / (8. * r["cosine"].as_f64().unwrap().powi(3));
            assert!(
                bound > 0.
                    && bound <= 0.001
                    && (bound - r["bound"].as_f64().unwrap()).abs() < 1e-15
            );
        }
    }
    assert_eq!(ids.len(), 17);
    let pilot: serde_json::Value =
        serde_json::from_str(include_str!("../pilots/ray-sections/record.json")).unwrap();
    let cases = pilot["cases"].as_array().unwrap();
    assert_eq!(cases.len(), 9);
    for (id, c) in include_str!("../pilots/ray-sections/selection.ids")
        .lines()
        .zip(cases)
    {
        assert_eq!(c["id"], id);
        check(c);
        assert!(ids.remove(id));
    }
    assert!(
        ids.iter()
            .map(String::as_str)
            .eq(include_str!("../pilots/ray-sections/expansion.ids").lines())
    );
}

#[test]
fn straight_sections_measure_one_closed_outline_with_correct_area_and_length() {
    use brep_conformance::run::{TOLERANCE, chained};
    use quiddity::kernel::geom::{add, cross, dist, norm, sub};
    let audit: serde_json::Value =
        serde_json::from_str(include_str!("../pilots/straight-sections/intervals.json")).unwrap();
    let report: serde_json::Value =
        serde_json::from_str(include_str!("../pilots/straight-sections/record.json")).unwrap();
    let cases = report["cases"].as_array().unwrap();
    let ids = include_str!("../pilots/straight-sections/selection.ids");
    assert_eq!(
        (
            ids.lines().count(),
            cases.len(),
            audit.as_object().unwrap().len()
        ),
        (9, 9, 9)
    );
    let mut counts = [0; 3];
    for (id, c) in ids.lines().zip(cases) {
        assert_eq!(id, c["id"]);
        assert_eq!(c["result"], "1e-7");
        assert_eq!(c["checks"].as_array().unwrap().len(), 3);
        assert!(
            c["checks"]
                .as_array()
                .unwrap()
                .iter()
                .all(|q| q["ok"] == true && q["clause"] == "B35")
        );
        let hash = audit[id]["step_sha256"].as_str().unwrap();
        assert!(
            include_str!("../results/measurement-inputs.csv")
                .lines()
                .any(|r| r.starts_with(&format!("{id},a,")) && r.ends_with(hash))
        );
        let lines: Vec<Vec<[f64; 3]>> =
            serde_json::from_value(audit[id]["section"]["pieces"].clone()).unwrap();
        assert!(lines.iter().all(|l| l.len() == 2));
        let loops = chained(lines).unwrap();
        assert_eq!(loops.len(), 1);
        let points = &loops[0];
        let mut perimeter = 0.;
        let mut twice_area = [0.; 3];
        for (i, &a) in points.iter().enumerate() {
            let b = points[(i + 1) % points.len()];
            perimeter += dist(a, b);
            twice_area = add(twice_area, cross(sub(a, points[0]), sub(b, points[0])));
        }
        // Independent section dimensions from Springcraft's section_in_face.
        let (group, w, h) = match c["a"]["kind"].as_str().unwrap() {
            "box" => (0, 10., 20.),
            "extrude" => (1, 20., 20.),
            "cylinder" => (2, 10., 10.),
            _ => panic!("unexpected stock"),
        };
        counts[group] += 1;
        assert!((perimeter - 2. * (w + h)).abs() < TOLERANCE);
        assert!((norm(twice_area) / 2. - w * h).abs() < TOLERANCE);
    }
    assert_eq!(counts, [4, 2, 3]);
}

#[test]
fn projection_visibility_transitions_match_independent_ellipse_checks() {
    let audit: serde_json::Value =
        serde_json::from_str(include_str!("../pilots/visibility/measurements.json")).unwrap();
    let pilot: serde_json::Value =
        serde_json::from_str(include_str!("../pilots/visibility/record.json")).unwrap();
    let ids = include_str!("../pilots/visibility/selection.ids");
    assert_eq!(audit.as_object().unwrap().len(), 12);
    assert_eq!(pilot["cases"].as_array().unwrap().len(), 9);
    assert_eq!(ids.lines().count(), 9);
    for (id, c) in ids.lines().zip(pilot["cases"].as_array().unwrap()) {
        assert_eq!(c["id"], id);
        assert_eq!(c["result"], "1e-7");
    }
    let mut counts = [0; 3];
    for (id, r) in audit.as_object().unwrap() {
        let hash = r["step_sha256"].as_str().unwrap();
        assert!(
            include_str!("../results/measurement-inputs.csv")
                .lines()
                .any(|l| l.starts_with(&format!("{id},a,")) && l.ends_with(hash))
        );
        assert!(include_str!("../results/cases.csv").lines().any(|l| {
            l.starts_with(&format!("{id},"))
                && l.contains(",pass,Pass,")
                && l.contains("/visibility/record.json")
        }));
        let v = &r["visibility"];
        assert_eq!(v.is_object(), ids.lines().any(|s| s == id));
        if v.is_null() {
            counts[0] += 1;
            continue;
        }
        let bore = v["bore"].as_bool().unwrap();
        counts[1 + bore as usize] += 1;
        let [x, y]: [f64; 2] = serde_json::from_value(r["far_center"].clone()).unwrap();
        let [u, w]: [f64; 2] = serde_json::from_value(r["near_center"].clone()).unwrap();
        let [major, minor]: [f64; 2] = serde_json::from_value(r["semiaxes"].clone()).unwrap();
        let (dx, dy) = (u - x, w - y);
        let d = dx.hypot(dy);
        let ends: [[f64; 2]; 2] = serde_json::from_value(v["transitions"].clone()).unwrap();
        let mut cross = vec![];
        for [a, b] in ends {
            let s = ((a - x) * dx + (b - y) * dy) / d;
            let t = ((a - x) * dy - (b - y) * dx) / d;
            assert!((s - if bore { d / 2. } else { 0. }).abs() < 1e-9);
            assert!(((s / minor).powi(2) + (t / major).powi(2) - 1.).abs() < 1e-9);
            cross.push(t);
        }
        assert!(cross[0] * cross[1] < 0.);
    }
    assert_eq!(counts, [3, 6, 3]);
}

#[test]
fn pole_quadrature_matches_archived_formulas_and_export_hashes() {
    let expected = include_str!("../results/pilot90/mass.csv");
    let measured = include_str!("../pilots/pole-mass/controls.csv");
    assert_eq!(measured.lines().count(), 69);
    let mut moments = 0;
    for (x, y) in expected.lines().skip(1).zip(measured.lines().skip(1)) {
        let a: Vec<_> = x.split(',').collect();
        let b: Vec<_> = y.split(',').collect();
        assert_eq!([a[0], a[2], a[3]], b[..3]);
        for (reference, got, delta) in [(5, 3, 5), (7, 4, 6)] {
            let diff = b[got].parse::<f64>().unwrap() - a[reference].parse::<f64>().unwrap();
            assert_eq!(diff, b[delta].parse::<f64>().unwrap());
            assert!(diff.abs() < 1e-8);
        }
        if matches!(a[1], "a" | "b") && a[0].starts_with("spheroids-") {
            moments += 1;
            assert!(b[7].parse::<f64>().unwrap() < 1e-10);
            assert!(b[8].parse::<f64>().unwrap() < 1e-9);
        } else {
            assert_eq!(&b[7..], &["", ""]);
        }
    }
    assert_eq!(moments, 19);
}

#[test]
fn pole_pilots_preserve_the_inertia_refusals_and_repeat_all_mass_only_ids() {
    let before: serde_json::Value =
        serde_json::from_str(include_str!("../pilots/pole-mass/scalars-only.json")).unwrap();
    let after: serde_json::Value =
        serde_json::from_str(include_str!("../pilots/pole-mass/record.json")).unwrap();
    let ids = include_str!("../pilots/pole-mass/selection.ids");
    let mut all: BTreeSet<_> = include_str!("../results/pilot90/mass.csv")
        .lines()
        .filter(|r| r.ends_with(",mass only"))
        .map(|r| r.split(',').next().unwrap())
        .collect();
    assert_eq!(all.len(), 13);
    assert_eq!(ids.lines().count(), 9);
    for (i, id) in ids.lines().enumerate() {
        let original = &before["cases"][i];
        let fixed = &after["cases"][i];
        assert_eq!(original["id"], id);
        assert_eq!(fixed["id"], id);
        assert_eq!(original["outcome"], "refused");
        assert!(
            original["ops"]
                .as_array()
                .unwrap()
                .iter()
                .any(|op| op["mass_error"] == "failed: no STEP inertia")
        );
        assert_eq!(fixed["result"], "1e-7");
        assert!(
            fixed["ops"]
                .as_array()
                .unwrap()
                .iter()
                .all(|op| op["mass_error"].is_null())
        );
        assert!(all.remove(id));
    }
    assert!(
        all.into_iter()
            .eq(include_str!("../pilots/pole-mass/expansion.ids").lines())
    );
}

#[test]
fn pole_sections_match_all_archived_witness_sets() {
    let mut expected = BTreeMap::new();
    for input in [
        include_str!("../results/pilot90/points.json"),
        include_str!("../results/pilot90/near.json"),
    ] {
        let rows: Vec<serde_json::Value> = serde_json::from_str(input).unwrap();
        for row in rows {
            let id = row["id"].as_str().unwrap().to_owned();
            let call = row["call"].as_str().unwrap_or("0005").to_owned();
            assert_eq!(row["occt_misses"], 0);
            assert_eq!(row["points"], 4096);
            assert!(expected.insert((id, call), row["sha256"].clone()).is_none());
        }
    }
    assert_eq!(expected.len(), 20);
    let mut ids = BTreeSet::new();
    for row in include_str!("../pilots/pole-points/controls.csv")
        .lines()
        .skip(1)
    {
        let fields = row.split(',').collect::<Vec<_>>();
        let [id, call, hash, "4096", "0"] = fields[..] else {
            panic!("{row}")
        };
        assert_eq!(expected.remove(&(id.into(), call.into())).unwrap(), hash);
        ids.insert(id);
    }
    assert!(expected.is_empty());
    assert_eq!(ids.len(), 9);
    assert!(
        ids.into_iter()
            .eq(include_str!("../pilots/pole-points/selection.ids").lines())
    );
}

#[test]
fn spindle_controls_and_passes_cover_the_original_misses() {
    use serde_json::Value;
    let mut archived = BTreeMap::new();
    for (input, call, count) in [
        (
            include_str!("../results/pilot37/fillet-points.json"),
            "0002",
            "8192",
        ),
        (
            include_str!("../results/round66/apple-points.json"),
            "0004",
            "4096",
        ),
    ] {
        for row in serde_json::from_str::<Vec<Value>>(input).unwrap() {
            assert!(
                archived
                    .insert(
                        row["id"].as_str().unwrap().to_owned(),
                        (row["sha256"].clone(), call, count)
                    )
                    .is_none()
            );
        }
    }
    let mut ids = BTreeSet::new();
    for line in include_str!("../pilots/spindle/controls.csv")
        .lines()
        .skip(1)
    {
        let f = line.split(',').collect::<Vec<_>>();
        let [id, call, hash, count, "0"] = f[..] else {
            panic!("{line}")
        };
        let (sha, expected, n) = archived.remove(id).unwrap();
        assert_eq!(sha, hash);
        assert_eq!((call, count), (expected, n));
        assert!(ids.insert(id));
    }
    assert!(archived.is_empty());
    assert_eq!(ids.len(), 17);
    let mut pending = ids.clone();
    let pilot: Value = serde_json::from_str(include_str!("../pilots/spindle/record.json")).unwrap();
    let selected = include_str!("../pilots/spindle/selection.ids")
        .lines()
        .collect::<Vec<_>>();
    assert_eq!(selected.len(), 9);
    assert_eq!(pilot["cases"].as_array().unwrap().len(), 9);
    for (id, c) in selected.iter().zip(pilot["cases"].as_array().unwrap()) {
        assert_eq!(c["id"], *id);
        assert_eq!(c["outcome"], "pass");
        assert_eq!(c["result"], "1e-7");
        assert!(pending.remove(id));
    }
    assert!(
        pending
            .into_iter()
            .eq(include_str!("../pilots/spindle/expansion.ids").lines())
    );
    for row in include_str!("../results/cases.csv").lines().skip(1) {
        let f = row.split(',').collect::<Vec<_>>();
        if ids.remove(f[0]) {
            assert_eq!(&f[3..5], &["pass", "Pass"]);
            assert!(f[5].ends_with("/spindle/record.json"));
        }
    }
    assert!(ids.is_empty());
}

#[test]
fn oriented_membership_controls_match_the_original_exports() {
    use serde_json::Value;
    let mut ids = include_str!("../pilots/membership/selection.ids").lines();
    let mut records = include_str!("../pilots/membership/archive.txt").lines();
    let mut totals = [0usize; 3];
    for row in include_str!("../pilots/membership/controls.csv")
        .lines()
        .skip(1)
    {
        let fields = row.split(',').collect::<Vec<_>>();
        let [id, call, hash, n, "0", "0", native, "0"] = fields[..] else {
            panic!("{row}")
        };
        assert_eq!(ids.next(), Some(id));
        let info = records
            .next()
            .unwrap()
            .split_whitespace()
            .collect::<Vec<_>>();
        assert_eq!([info[0], info[2]], [id, call]);
        let group = info[1];
        let old: Value =
            serde_json::from_slice(&fs::read(format!("results/{group}/comparison.json")).unwrap())
                .unwrap();
        let pair = old["cases"]
            .as_array()
            .unwrap()
            .iter()
            .find(|v| v["id"] == id)
            .unwrap();
        assert_eq!(pair["exports"][call]["sha256"], hash);
        assert_eq!(
            n,
            if id.starts_with("fillet-") || id.starts_with("chamfer-") {
                "8192"
            } else {
                "4096"
            }
        );
        totals[0] += 1;
        totals[1] += n.parse::<usize>().unwrap();
        totals[2] += native.parse::<usize>().unwrap();
    }
    assert_eq!(totals, [9, 49152, 9697]);
    assert!(ids.next().is_none() && records.next().is_none());
}

#[test]
fn boundary_controls_match_original_exports_and_independent_invariants() {
    use serde_json::Value;
    use std::f64::consts::{PI, TAU};
    let read =
        |path: &str| -> Vec<Value> { serde_json::from_slice(&fs::read(path).unwrap()).unwrap() };
    let controls = read("pilots/residual/controls.json");
    let boxes = read("results/round2/boxes.json");
    let stages = read("results/reader-stages.json");
    let ids: BTreeMap<_, _> = include_str!("../pilots/residual/archive.txt")
        .lines()
        .map(|s| s.split_once(' ').unwrap())
        .collect();
    let selection: Vec<_> = include_str!("../pilots/residual/selection.ids")
        .lines()
        .collect();
    let extra: Vec<_> = include_str!("../pilots/residual/expansion.ids")
        .lines()
        .collect();
    assert_eq!(
        (selection.len(), extra.len(), ids.len(), controls.len()),
        (9, 4, 13, 17)
    );
    let mut seen = BTreeSet::new();
    let mut tees = vec![];
    for row in &controls {
        let id = row["id"].as_str().unwrap();
        let call = row["call"].as_str().unwrap();
        assert!(seen.insert((id, call)));
        let g = ids[id];
        let key = |v: &&Value| v["id"] == id && v["call"] == call;
        let cmp: Value =
            serde_json::from_slice(&fs::read(format!("results/{g}/comparison.json")).unwrap())
                .unwrap();
        let case = cmp["cases"]
            .as_array()
            .unwrap()
            .iter()
            .find(|v| v["id"] == id)
            .unwrap();
        let hash = &case["exports"][call]["sha256"];
        let hash = if hash.is_null() {
            &stages.iter().find(key).unwrap()["sha256"]
        } else {
            hash
        };
        assert_eq!(hash.as_str().unwrap().len(), 64);
        assert_eq!(hash, &row["sha256"]);
        let m = &row["mass"];
        if !m.is_null() {
            for i in 0..3 {
                assert!(m["inertia"][i][i].as_f64().unwrap() > 0.);
            }
        }
        let volume = || m["volume"].as_f64().unwrap();
        let area = || m["area"].as_f64().unwrap();
        match g {
            "round2" => {
                let shells = boxes.iter().find(key).unwrap()["shells"]
                    .as_array()
                    .unwrap();
                let sum = |k: &str| shells.iter().map(|s| s[k].as_f64().unwrap()).sum::<f64>();
                assert!((volume() - sum("signed_volume")).abs() < 2e-13);
                assert!((area() - sum("area")).abs() < 1e-9);
            }
            "round90" => {
                let h = 6e-6;
                assert!((volume() - PI * 9. * h * h / 6. * (1. - h / 18.)).abs() < 1e-15);
                assert!(area() > 2. * PI * 9. * (h / 6.) * (2. - h / 6.));
                assert_eq!(row["side"], "In");
            }
            "round85" => {
                // Integrate the ideal helical tube independently of STEP knot spacing.
                let twist = 128. * TAU;
                let n = 65536;
                let integral = (0..n)
                    .map(|i| (10. / twist).hypot(1.5 * ((i as f64 + 0.5) * TAU / n as f64).sin()))
                    .sum::<f64>()
                    * TAU
                    / n as f64;
                assert!((area() - (PI / 2. + twist * 0.5 * integral)).abs() < 1e-7);
                assert!((volume() - 2.5 * PI).abs() < 1e-7);
            }
            "round74" => {
                if id.starts_with("fillet-pipe") {
                    tees.push((volume(), area()));
                }
            }
            "round81" => {
                for (i, t) in [31.99177366514198, 41.53222134948466].iter().enumerate() {
                    assert!((row["hits"][i].as_f64().unwrap() - t).abs() < 1e-10);
                }
                assert_eq!(row["hits"].as_array().unwrap().len(), 2);
            }
            "pilot99" | "round99" => {
                let s = &row["scan"];
                assert_eq!(s["questions"], if g == "pilot99" { 8144 } else { 8155 });
                assert_eq!(s["seen"], 408);
                assert_eq!(s["wrong"], 0);
                assert_eq!(s["blind"], 0);
                assert!(s["creases"].as_array().unwrap().is_empty());
            }
            _ => panic!("{g}"),
        }
    }
    assert_eq!(tees.len(), 3);
    assert!((tees[0].0 - tees[1].0).abs() < 1e-10 && (tees[0].1 - tees[1].1).abs() < 1e-10);
    for id in selection.iter().chain(&extra) {
        assert!(seen.iter().any(|(name, _)| name == id));
        let row = include_str!("../results/cases.csv")
            .lines()
            .find(|line| line.starts_with(id))
            .unwrap();
        assert!(row.contains(",pass,Pass,") && row.contains("/residual"));
    }
}

#[test]
fn clipped_profiles_match_independent_stock_volumes_and_preserve_edits() {
    use std::f64::consts::PI;
    let pilots: serde_json::Value =
        serde_json::from_str(include_str!("../pilots/clipped/record.json")).unwrap();
    let mut ids = include_str!("../pilots/clipped/selection.ids")
        .lines()
        .chain(include_str!("../pilots/clipped/expansion.ids").lines());
    let mut seen = BTreeSet::new();
    let mut counts = [0; 3];
    let mut cases = pilots["cases"].as_array().unwrap().clone();
    assert_eq!(cases.len(), 9);
    assert_eq!(&cases[6..], recorded_cases("pilot123/clipped"));
    cases.extend(recorded_cases("round123/clipped"));
    let records = include_str!("../pilots/clipped/controls.csv");
    assert_eq!(records.lines().count(), 13);
    assert_eq!(cases.len(), 12);
    for (case, row) in cases.iter().zip(records.lines().skip(1)) {
        let fields: Vec<_> = row.split(',').collect();
        let id = fields[0];
        assert!(seen.insert(id));
        assert_eq!(ids.next(), Some(id));
        assert_eq!(case["id"], id);
        assert_eq!(fields[1].len(), 64);
        let stock = fs::read_to_string(format!("suite/cases/{id}/base.part")).unwrap();
        let expected = if id.starts_with("fillet-groove") {
            counts[0] += 1;
            assert!(stock.contains("rect(6, 12, center: [3, 6]) - ellipse(6, 3, center: [6, 6])"));
            let edit = fs::read_to_string(format!("suite/cases/{id}/edit.part")).unwrap();
            assert!(edit.contains("fillet(edges(near:"));
            assert_eq!(case["result"], "1e-7");
            450. * PI - 27. * PI * PI
        } else {
            assert_eq!(case["outcome"], "unsupported");
            assert!(case["ops"].as_array().unwrap().is_empty());
            assert!(include_str!("../suite/inventory.csv").lines().any(|l| l
                == format!("{id},delete-closing,delete_faces,1,no direct delete_faces mapping")));
            if stock.contains("ellipse(10, 6) * rect(10, 8, center: [-1, 0])") {
                counts[1] += 1;
                90. * (PI - 0.8_f64.acos() + 0.48)
            } else {
                assert!(stock.contains("arc([4, 0]") && stock.contains("revolve("));
                counts[2] += 1;
                128. * PI / 3.
            }
        };
        assert!(
            (fields[2].parse::<f64>().unwrap() - expected).abs() < 1e-7,
            "{id}"
        );
    }
    assert_eq!(counts, [6, 3, 3]);
    assert!(ids.next().is_none());
}

#[test]
fn revolution_refusals_distinguish_axis_crossings_from_tangencies() {
    let run: serde_json::Value =
        serde_json::from_str(include_str!("../pilots/axis/record.json")).unwrap();
    let cases = run["cases"].as_array().unwrap();
    let mut ids = include_str!("../pilots/axis/selection.ids").lines();
    assert_eq!(cases.len(), 9);
    for (i, c) in cases.iter().enumerate() {
        let id = ids.next().unwrap();
        assert_eq!(c["id"], id);
        assert_eq!(c["outcome"], "pass");
        if i >= 6 {
            assert_eq!(c["family"], "tangent-to-axis");
            assert_eq!(c["result"], "1e-7");
            continue;
        }
        assert_eq!(c["result"], "refused-as-required");
        assert_eq!(c["checks"][0]["clause"], "B18");
        assert_eq!(c["checks"][0]["ok"], true);
        assert!(
            c["checks"][0]["detail"]
                .as_str()
                .unwrap()
                .ends_with("revolve axis crosses the profile")
        );
        if i == 1 || i == 2 {
            let source = fs::read_to_string(format!("suite/cases/{id}/make.part")).unwrap();
            let profile = &c["a"]["profile"][0];
            let d = -profile[3]["conic"]["b"][0].as_f64().unwrap();
            let h = -profile[0]["line"][0][1].as_f64().unwrap();
            let width = profile[0]["line"][1][0].as_f64().unwrap();
            assert!(width > d && d > 0. && h > 0.);
            assert!(source.contains(&format!(
                "rect({width}, {}, center: [{}, 0]) + ellipse({}, {})",
                2. * h,
                width / 2.,
                2. * d,
                2. * h
            )));
            assert!(source.contains("revolve(plan0_0, axis: y, at: 0)"));
            let group = if i == 1 {
                "round128/axis"
            } else {
                "pilot128/axis"
            };
            assert_eq!(&recorded_cases(group), &[c.clone()]);
        }
    }
    assert!(ids.next().is_none());
}

#[test]
fn main30aa_retests_only_previously_attributed_issues() {
    let mut selected = BTreeSet::new();
    let mut counts = BTreeMap::new();
    let index = include_str!("../results/cases.csv");
    for line in include_str!("../pilots/main30aa/previous.txt").lines() {
        let fields: Vec<_> = line.split_whitespace().collect();
        let [id, batch, family] = fields[..] else {
            panic!()
        };
        assert!(selected.insert(id));
        let before = fs::read_to_string(format!("results/{batch}/main30aa/before.csv")).unwrap();
        assert!(
            before
                .lines()
                .any(|r| r.starts_with(id) && r.contains(",PartUp issue,"))
        );
        let r = index
            .lines()
            .find(|r| r.starts_with(id))
            .unwrap()
            .split(',')
            .collect::<Vec<_>>();
        let earlier = recorded_cases(&format!("{batch}/main30aa"))
            .into_iter()
            .find(|c| c["id"] == id)
            .unwrap();
        let first = earlier["outcome"].as_str().unwrap();
        let centered = Path::new("pilots/center/previous")
            .join(format!("{id}.part"))
            .exists();
        if centered {
            assert_eq!(r[2], "partup 0.2.5+2e65acf4 / Quiddity 0.7.3");
            assert_eq!(r[5], format!("{batch}/center/record.json"));
            assert_eq!(r[3], "pass");
        } else if first == "pass" {
            assert_eq!(r[2], "partup 0.2.5+30aa4c30 / Quiddity 0.7.3");
            assert_eq!(r[5], format!("{batch}/main30aa/record.json"));
            assert_eq!(r[3], first);
        } else {
            assert_eq!(r[2], "partup 0.2.5+2e65acf4 / Quiddity 0.7.3");
            assert_eq!(r[5], format!("{batch}/main2e65/record.json"));
        }
        if first != "pass" {
            assert!(
                include_str!("../pilots/main2e65/previous.txt")
                    .lines()
                    .any(|l| l == line)
            );
        }
        assert_eq!(r[8], family);
        *counts.entry(first.to_owned()).or_insert(0) += 1;
    }
    assert_eq!(
        counts,
        BTreeMap::from([
            ("pass".to_string(), 87),
            ("refused".to_string(), 5),
            ("unsupported".to_string(), 2)
        ])
    );
    assert_eq!(
        include_str!("../pilots/main2e65/previous.txt")
            .lines()
            .count(),
        7
    );
    assert_eq!(
        selected.len(),
        index
            .lines()
            .filter(|l| l.contains("/main30aa/record.json")
                || l.contains("/main2e65/record.json")
                || l.contains("/center/record.json"))
            .count()
    );
    let comparison: serde_json::Value =
        serde_json::from_str(include_str!("../pilots/main30aa/reader/comparison.json")).unwrap();
    let rows = include_str!("../pilots/main30aa/reader/points.csv");
    assert_eq!(rows.lines().count(), 3);
    for line in rows.lines().skip(1) {
        let f: Vec<_> = line.split(',').collect();
        let c = comparison["cases"]
            .as_array()
            .unwrap()
            .iter()
            .find(|r| r["id"] == f[0])
            .unwrap();
        assert_eq!(c["exports"][f[1]]["sha256"], f[2]);
        assert_eq!(c["quiddity"]["outcome"], "fail");
        assert_eq!(c["occt"]["outcome"], "pass");
        assert_eq!(&f[3..6], &["8192", "0", "0"]);
        assert_eq!(f[7], "0");
        assert!(f[6].parse::<usize>().unwrap() > 0);
    }
}

#[test]
fn standalone_motions_keep_the_stock_and_require_both_b25_checks() {
    use sha2::{Digest, Sha256};
    let mut sources = BTreeSet::new();
    for line in include_str!("../pilots/rigid/sources.csv").lines().skip(1) {
        let fields: Vec<_> = line.split(',').collect();
        let [id, stem, part, step] = fields[..] else {
            panic!("{line}")
        };
        let file = fs::read(format!("suite/cases/{id}/{stem}.part")).unwrap();
        let digest: String = Sha256::digest(file)
            .iter()
            .map(|x| format!("{x:02x}"))
            .collect();
        assert_eq!(digest, part);
        assert_eq!(step.len(), 64);
        assert!(step.bytes().all(|x| x.is_ascii_hexdigit()));
        assert!(sources.insert((id.to_owned(), stem)));
    }
    let mut counts = [0; 3];
    let mut pilot = BTreeMap::new();
    for c in recorded_cases("../pilots/rigid") {
        pilot.insert(c["id"].as_str().unwrap().to_owned(), c);
    }
    assert_eq!(pilot.len(), 9);
    for batch in ["pilot86/rigid", "round86/rigid"] {
        for c in recorded_cases(batch) {
            let id = c["id"].as_str().unwrap();
            assert!(sources.remove(&(id.to_owned(), "base")));
            if let Some(previous) = pilot.remove(id) {
                for field in ["a", "matrix", "outcome", "checks"] {
                    assert_eq!(previous[field], c[field]);
                }
            }
            let meta: serde_json::Value =
                serde_json::from_slice(&fs::read(format!("suite/cases/{id}/index.json")).unwrap())
                    .unwrap();
            let m: [[f64; 4]; 3] = serde_json::from_value(c["matrix"].clone()).unwrap();
            let [[a, b, c0, _], [d, e, f, _], [g, h, i, _]] = m;
            let det = a * (e * i - f * h) - b * (d * i - f * g) + c0 * (d * h - e * g);
            if (det - 1.).abs() < 1e-14 {
                assert!(sources.remove(&(id.to_owned(), "moved")));
                assert_eq!(meta["round_trip"]["moved.part"], "base.part");
                assert_eq!(c["outcome"], "pass");
                assert_eq!(c["result"], "1e-7");
                let checks = c["checks"].as_array().unwrap();
                assert_eq!(checks.len(), 2);
                assert!(
                    checks
                        .iter()
                        .all(|r| r["clause"] == "B25" && r["ok"] == true)
                );
                assert_eq!(checks[1]["counts"][0]["got"], 0);
                counts[0] += 1;
            } else {
                assert_eq!(c["outcome"], "unsupported");
                assert_eq!(
                    meta["unsupported"],
                    "STEP placement requires a proper rigid motion"
                );
                assert!(!Path::new(&format!("suite/cases/{id}/moved.part")).exists());
                counts[if det < 0. { 1 } else { 2 }] += 1;
            }
        }
    }
    assert_eq!(counts, [27, 5, 8]);
    assert!(sources.is_empty() && pilot.is_empty());
}

#[test]
fn both_spherical_split_volumes_match_the_oriented_cap_formula() {
    let mut count = 0;
    for row in ["pilot70/plane", "round70/plane"]
        .into_iter()
        .flat_map(recorded_cases)
    {
        if row["a"]["kind"] != "sphere" {
            continue;
        }
        let id = row["id"].as_str().unwrap();
        let file = format!("suite/cases/{id}/index.json");
        let index: serde_json::Value = serde_json::from_slice(&fs::read(file).unwrap()).unwrap();
        let plane = &index["requested_plane"];
        let point = |v: &serde_json::Value| serde_json::from_value::<[f64; 3]>(v.clone()).unwrap();
        let center = point(&row["a"]["frame"]["origin"]);
        let origin = point(&plane["origin"]);
        let normal = point(&plane["normal"]);
        let r = row["a"]["radius"].as_f64().unwrap();
        let d: f64 = (0..3).map(|k| (center[k] - origin[k]) * normal[k]).sum();
        assert!(d.abs() < r);
        let detail = row["checks"][0]["detail"].as_str().unwrap();
        let words: Vec<_> = detail.split_whitespace().collect();
        assert_eq!((words[0], words[2], words[4]), ("pieces", "and", "of"));
        for (word, height) in [(words[1], r + d), (words[3], r - d)] {
            let cap = std::f64::consts::PI * height.powi(2) * (r - height / 3.);
            let measured = word.parse::<f64>().unwrap();
            // B34 prints the two volumes to nine decimal places in mm³.
            assert!((cap - measured).abs() < 1e-9, "{id} {cap} {measured}");
        }
        count += 1;
    }
    assert_eq!(count, 8);
}

#[test]
fn opposing_knurl_winds_match_both_tools_and_finished_inserts() {
    use sha2::{Digest, Sha256};
    let mut exports = BTreeMap::new();
    for row in include_str!("../pilots/left/sources.csv").lines().skip(1) {
        let fields: Vec<_> = row.split(',').collect();
        let [id, stem, call, hash, step] = fields[..] else {
            panic!("{row}")
        };
        let source = fs::read_to_string(format!("suite/cases/{id}/{stem}.part")).unwrap();
        let got: String = Sha256::digest(source.as_bytes())
            .iter()
            .map(|x| format!("{x:02x}"))
            .collect();
        assert_eq!(got, hash);
        let upper = matches!(call, "0005" | "0009" | "0011" | "0013");
        assert_eq!(source.matches("hand: left").count(), usize::from(upper));
        assert!(exports.insert((id, call), step).is_none());
    }
    assert_eq!(exports.len(), 12);
    let mut seen = BTreeSet::new();
    for row in include_str!("../pilots/left/knurl.csv").lines().skip(1) {
        let fields: Vec<_> = row.split(',').collect();
        let [id, call, hash, band, theta, vertices, correct, reversed] = fields[..] else {
            panic!("{row}")
        };
        assert!(seen.insert((id, call, band)));
        assert!(matches!(band, "lower" | "upper"));
        assert_eq!(theta.parse::<f64>().unwrap() < 0., band == "upper");
        assert_eq!(vertices, "36");
        assert!(correct.parse::<f64>().unwrap() < 1e-7);
        assert!(reversed.parse::<f64>().unwrap() > 0.1);
        if !matches!(call, "0002" | "0004") {
            assert_eq!(exports[&(id, call)], hash);
        }
    }
    assert_eq!(seen.len(), 12);
}

#[test]
fn inward_side_offsets_remove_one_strip_in_both_frames() {
    let mut shapes = [0; 2];
    for case in ["pilot17/side", "round17/side"]
        .into_iter()
        .flat_map(recorded_cases)
    {
        let a = &case["a"];
        let d = case["feature"]["size"].as_f64().unwrap();
        assert!(d < 0.);
        let expected = if a["kind"] == "box" {
            shapes[0] += 1;
            let [x, y, z] = [0, 1, 2].map(|i| a["size"][i].as_f64().unwrap());
            if case["feature"]["points"][0][0] == 0.0 {
                (x + d) * y * z
            } else {
                x * (y + d) * z
            }
        } else {
            shapes[1] += 1;
            let vertex = |i: usize, j: usize| a["profile"][0][i]["line"][0][j].as_f64().unwrap();
            let (w, t, h) = (vertex(1, 0), vertex(3, 0), vertex(4, 1));
            (w * t + (h - t) * (t + d)) * a["height"].as_f64().unwrap()
        };
        for (i, op) in ["offset_faces", "moved", "through STEP"].iter().enumerate() {
            assert_eq!(case["ops"][i]["op"], *op);
            assert!((case["ops"][i]["volume"].as_f64().unwrap() - expected).abs() < 1e-9);
        }
        let checks = case["checks"].as_array().unwrap();
        assert_eq!(
            checks
                .iter()
                .filter(|c| c["clause"] == "B16" && c["ok"] == true)
                .count(),
            2
        );
        let id = case["id"].as_str().unwrap();
        let source = fs::read_to_string(format!("suite/cases/{id}/edit.part")).unwrap();
        assert_eq!(source.matches("sketch ").count(), 1);
        assert!(source.contains("offset(solid0.side(loop0_0_0.seg["));
        assert!(source.contains("within: plan0_0)"));
    }
    assert_eq!(shapes, [2, 5]);
}

#[test]
fn terminal_bends_and_crossings_keep_original_programs_and_verdicts() {
    use sha2::{Digest, Sha256};
    let pilot: serde_json::Value =
        serde_json::from_str(include_str!("../pilots/main2e65/record.json")).unwrap();
    let nine = pilot["cases"].as_array().unwrap();
    assert_eq!(nine.len(), 9);
    let mut sources = BTreeSet::new();
    let mut counts = [0; 3];
    for group in ["pilot81", "round81", "pilot103", "round103"] {
        for case in recorded_cases(&format!("{group}/main2e65")) {
            let id = case["id"].as_str().unwrap();
            if let Some(first) = nine.iter().find(|c| c["id"] == id) {
                assert_eq!(first["checks"], case["checks"]);
                counts[2] += 1;
            }
            if case["family"] == "sweeps" {
                assert_eq!(case["result"], "1e-7");
                assert_eq!(case["outcome"], "pass");
                counts[0] += 1;
            } else {
                assert_eq!(case["outcome"], "unsupported");
                assert_eq!(case["checks"][0]["clause"], "B18");
                assert_eq!(case["checks"][0]["ok"], false);
                assert!(
                    case["checks"][0]["detail"]
                        .as_str()
                        .unwrap()
                        .contains("the region crosses itself")
                );
                counts[1] += 1;
            }
            for f in fs::read_dir(format!("suite/cases/{id}")).unwrap() {
                let path = f.unwrap().path();
                if path.extension().is_some_and(|e| e == "part") {
                    sources.insert(path);
                }
            }
        }
    }
    assert_eq!(counts, [5, 2, 5]);
    assert_eq!(sources.len(), 42);
    for row in include_str!("../pilots/main2e65/sources.csv")
        .lines()
        .skip(1)
    {
        let fields = row.split(',').collect::<Vec<_>>();
        let path = Path::new("suite/cases").join(fields[0]).join(fields[1]);
        assert!(sources.remove(&path));
        let archived = Path::new("pilots/center/previous").join(format!("{}.part", fields[0]));
        let input = if fields[1] == "make.part" {
            archived
        } else {
            path
        };
        assert_eq!(
            Sha256::digest(fs::read(input).unwrap())
                .iter()
                .map(|b| format!("{b:02x}"))
                .collect::<String>(),
            fields[2]
        );
        assert!(fields[3].parse::<usize>().unwrap() > 0);
    }
    assert!(sources.is_empty());
}

#[test]
fn retraced_arcs_preserve_centres_directions_and_each_endpoint() {
    let mut count = 0;
    for case in ["pilot103/center", "round103/center"]
        .into_iter()
        .flat_map(recorded_cases)
    {
        let id = case["id"].as_str().unwrap();
        let old = fs::read_to_string(format!("pilots/center/previous/{id}.part")).unwrap();
        let new = fs::read_to_string(format!("suite/cases/{id}/make.part")).unwrap();
        let arcs = case["a"]["profile"][0].as_array().unwrap();
        assert_eq!(arcs.len(), 3);
        let mut expected = old;
        for arc in arcs {
            let arc = &arc["arc"];
            let center = &arc["center"];
            let direction = if arc["sweep"].as_f64().unwrap() > 0. {
                "ccw"
            } else {
                "cw"
            };
            let start = expected.find("through: [").unwrap();
            let end = start + expected[start..].find(']').unwrap() + 1;
            expected.replace_range(
                start..end,
                &format!(
                    "center: [{}, {}], way: {direction}",
                    center[0].as_f64().unwrap(),
                    center[1].as_f64().unwrap()
                ),
            );
        }
        assert_eq!(new, expected);
        count += 1;
    }
    assert_eq!(count, 3);
}

#[test]
fn direct_cylinder_pair_sources_and_exact_masses() {
    use sha2::{Digest, Sha256};
    use std::f64::consts::PI;
    let mut cases = BTreeSet::new();
    for group in [
        "pilot3", "round3", "pilot4", "round4", "pilot9", "round9", "pilot13", "round13",
        "pilot15", "round15", "pilot25", "round25", "pilot33", "round33",
    ] {
        for case in recorded_cases(&format!("{group}/tube")) {
            let id = case["id"].as_str().unwrap().to_owned();
            assert!(cases.insert(id));
            for (i, key) in ["a", "b"].into_iter().enumerate() {
                let c = &case[key];
                let h = c["height"].as_f64().unwrap();
                let (r, s) = match c["kind"].as_str() {
                    Some("cylinder") => {
                        let radius = c["radius"].as_f64().unwrap();
                        (radius, radius)
                    }
                    Some("cone") => {
                        assert_eq!(case["family"], "cone-cylinder-coaxial");
                        assert_eq!(key, "a");
                        (c["bottom"].as_f64().unwrap(), c["top"].as_f64().unwrap())
                    }
                    other => panic!("unexpected operand {other:?}"),
                };
                // Integrate the circular section of radius r + (s-r) z/h.
                // A cylinder is the equal-radius special case.
                let q = r * r + r * s + s * s;
                let volume = PI * q * h / 3.;
                let area = PI * (r * r + s * s + (r + s) * h.hypot(s - r));
                let z = h * (r * r + 2. * r * s + 3. * s * s) / (4. * q);
                let op = &case["ops"][i];
                assert_eq!(op["op"], key);
                assert!((op["volume"].as_f64().unwrap() - volume).abs() < 1e-8);
                assert!((op["area"].as_f64().unwrap() - area).abs() < 1e-8);
                for j in 0..3 {
                    let p = c["frame"]["origin"][j].as_f64().unwrap()
                        + z * c["frame"]["z"][j].as_f64().unwrap();
                    assert!((op["centroid"][j].as_f64().unwrap() - p).abs() < 1e-8);
                }
            }
        }
    }
    assert_eq!(cases.len(), 260);
    let mut programs = BTreeSet::new();
    for row in [
        include_str!("../pilots/cylinders/sources.csv"),
        include_str!("../pilots/cylinders/limits/sources.csv"),
        include_str!("../pilots/cylinders/joints/sources.csv"),
    ]
    .into_iter()
    .flat_map(|table| table.lines().skip(1))
    {
        let fields = row.split(',').collect::<Vec<_>>();
        let [id, file, _, sha] = fields[..] else {
            panic!("{row}")
        };
        assert!(cases.contains(id) && programs.insert((id, file)));
        let source = fs::read_to_string(format!("suite/cases/{id}/{file}")).unwrap();
        let digest = Sha256::digest(source.as_bytes())
            .iter()
            .map(|b| format!("{b:02x}"))
            .collect::<String>();
        assert_eq!(digest, sha);
        let operands = if matches!(file, "a.part" | "b.part") {
            1
        } else {
            2
        };
        let cones = usize::from(id.starts_with("cone-cylinder-coaxial-") && file != "b.part");
        assert_eq!(source.matches("revolve(").count(), cones);
        assert_eq!(source.matches("tube(along:").count(), operands - cones);
    }
    assert_eq!(programs.len(), 2080);
}

#[test]
fn contact_sources_and_operand_properties() {
    check_mixed_cylinder_pairs(
        include_str!("../pilots/cylinders/contact/record.json"),
        include_str!("../pilots/cylinders/contact/sources.csv"),
        &["pilot5/tube", "round5/tube"],
        ["circle-contact", "inscribed", "line-contact"],
        [[24, 0, 0], [9, 6, 0], [19, 0, 3]],
    );
}

#[test]
fn bore_sources_and_operand_properties() {
    check_mixed_cylinder_pairs(
        include_str!("../pilots/cylinders/bores/record.json"),
        include_str!("../pilots/cylinders/bores/sources.csv"),
        &[
            "pilot12/tube",
            "round12/tube",
            "pilot21/tube",
            "round21/tube",
            "pilot39/tube",
            "round39/tube",
        ],
        ["thin-solids", "flush-bores", "hole-near-breaking"],
        [[18, 0, 0], [20, 0, 0], [12, 0, 0]],
    );
}

fn check_mixed_cylinder_pairs(
    record: &str,
    audit: &str,
    groups: &[&str],
    families: [&str; 3],
    expected: [[usize; 3]; 3],
) {
    use std::f64::consts::PI;
    let nine: serde_json::Value = serde_json::from_str(record).unwrap();
    let mut pilots: BTreeMap<_, _> = nine["cases"]
        .as_array()
        .unwrap()
        .iter()
        .map(|c| (c["id"].as_str().unwrap(), c))
        .collect();
    assert_eq!(pilots.len(), 9);
    let mut counts = [[0; 3]; 3];
    let mut sources = BTreeMap::new();
    for case in groups.iter().copied().flat_map(recorded_cases) {
        let id = case["id"].as_str().unwrap();
        if let Some(pilot) = pilots.remove(id) {
            for key in ["outcome", "checks", "why"] {
                assert_eq!(case[key], pilot[key]);
            }
        }
        let family = families.iter().position(|&f| case["family"] == f).unwrap();
        let mark = match case["outcome"].as_str().unwrap() {
            "pass" => {
                assert_eq!(case["result"], "1e-7");
                0
            }
            "unsupported" => 1,
            "refused" => 2,
            _ => panic!("{id}"),
        };
        counts[family][mark] += 1;
        let mut tubes = [0; 2];
        for (i, key) in ["a", "b"].into_iter().enumerate() {
            let c = &case[key];
            let number = |k: &str| c[k].as_f64().unwrap();
            let (volume, area, offset) = match c["kind"].as_str().unwrap() {
                "extrude" => extrusion_integrals(c),
                "cone" => {
                    let (a, b, h) = (number("bottom"), number("top"), number("height"));
                    let q = a * a + a * b + b * b;
                    let z = h * (a * a + 2. * a * b + 3. * b * b) / (4. * q);
                    (
                        PI * h * q / 3.,
                        PI * (a * a + b * b + (a + b) * h.hypot(a - b)),
                        [0., 0., z],
                    )
                }
                "box" => {
                    let [x, y, z]: [f64; 3] = serde_json::from_value(c["size"].clone()).unwrap();
                    (
                        x * y * z,
                        2. * (x * y + y * z + z * x),
                        [x / 2., y / 2., z / 2.],
                    )
                }
                "cylinder" => {
                    tubes[i] = 1;
                    let (r, h) = (number("radius"), number("height"));
                    (PI * r * r * h, 2. * PI * r * (r + h), [0., 0., h / 2.])
                }
                "torus" => {
                    let (a, b) = (number("major"), number("minor"));
                    (2. * PI * PI * a * b * b, 4. * PI * PI * a * b, [0.; 3])
                }
                "sphere" => {
                    let r = number("radius");
                    (4. * PI * r * r * r / 3., 4. * PI * r * r, [0.; 3])
                }
                _ => panic!("{id}"),
            };
            let op = &case["ops"][i];
            assert_eq!(op["op"], key);
            for (field, value) in [("area", area), ("volume", volume)] {
                assert!(
                    (op[field].as_f64().unwrap() - value).abs() < 1e-8,
                    "{id} {field}"
                );
            }
            for j in 0..3 {
                let axis = |k: &str| c["frame"][k][j].as_f64().unwrap();
                let p = axis("origin")
                    + axis("x") * offset[0]
                    + axis("y") * offset[1]
                    + axis("z") * offset[2];
                assert!(
                    (op["centroid"][j].as_f64().unwrap() - p).abs() < 1e-8,
                    "{id}"
                );
            }
        }
        assert!(sources.insert(id.to_owned(), tubes).is_none());
    }
    assert!(pilots.is_empty());
    assert_eq!(counts, expected);
    check_tube_hashes(&sources, audit);
}

fn check_tube_hashes(sources: &BTreeMap<String, [usize; 2]>, audit: &str) {
    use sha2::{Digest, Sha256};
    let mut files = BTreeSet::new();
    for row in audit.lines().skip(1) {
        let fields = row.split(',').collect::<Vec<_>>();
        let [id, file, _, hash] = fields[..] else {
            panic!("{row}")
        };
        assert!(files.insert((id, file)));
        let [a, b] = sources[id];
        let source = fs::read_to_string(format!("suite/cases/{id}/{file}")).unwrap();
        assert_eq!(
            source.matches("tube(along:").count(),
            match file {
                "a.part" => a,
                "b.part" => b,
                _ => a + b,
            }
        );
        assert_eq!(
            Sha256::digest(source.as_bytes())
                .iter()
                .map(|b| format!("{b:02x}"))
                .collect::<String>(),
            hash
        );
    }
    assert_eq!(files.len(), sources.len() * 8);
}

#[test]
fn joint_pilots_repeat_and_centred_steinmetz_solids_match_closed_forms() {
    use std::f64::consts::PI;
    let nine: serde_json::Value =
        serde_json::from_str(include_str!("../pilots/cylinders/joints/record.json")).unwrap();
    let mut pilots: BTreeMap<_, _> = nine["cases"]
        .as_array()
        .unwrap()
        .iter()
        .map(|c| (c["id"].as_str().unwrap(), c))
        .collect();
    assert_eq!(pilots.len(), 9);
    let mut counts = [[0; 2]; 3];
    for case in [
        "pilot25/tube",
        "round25/tube",
        "pilot33/tube",
        "round33/tube",
    ]
    .into_iter()
    .flat_map(recorded_cases)
    {
        let id = case["id"].as_str().unwrap();
        let family = match case["family"].as_str().unwrap() {
            "steinmetz" => 0,
            "near-steinmetz" => 1,
            "rod-nodes" => 2,
            _ => panic!("{id}"),
        };
        counts[family][0] += 1;
        if let Some(pilot) = pilots.remove(id) {
            counts[family][1] += 1;
            for key in ["a", "b", "outcome", "checks", "result"] {
                assert_eq!(case[key], pilot[key]);
            }
        }
        assert_eq!(case["result"], "1e-7");
        if family != 0 {
            continue;
        }
        let r = case["a"]["radius"].as_f64().unwrap();
        for (key, axis) in [("a", 2), ("b", 0)] {
            let shape = &case[key];
            assert_eq!(shape["radius"], r);
            assert_eq!(shape["height"], 4. * r);
            for j in 0..3 {
                let direction = if j == axis { 1. } else { 0. };
                assert_eq!(shape["frame"]["z"][j], direction);
                assert_eq!(shape["frame"]["origin"][j], -2. * r * direction);
            }
        }
        // Integrate square sections with side 2 sqrt(r²-y²).
        let overlap = 16. * r.powi(3) / 3.;
        let skin = 16. * r * r;
        let volume = 4. * PI * r.powi(3);
        let area = 10. * PI * r * r;
        let ops = case["ops"].as_array().unwrap();
        for (name, v, a) in [
            ("a ∩ b", overlap, skin),
            ("b ∩ a", overlap, skin),
            ("moved a ∩ moved b", overlap, skin),
            ("a ∪ b", 2. * volume - overlap, 2. * area - skin),
            (
                "a ∪ b through STEP",
                2. * volume - overlap,
                2. * area - skin,
            ),
            ("a ∖ b", volume - overlap, area),
            ("b ∖ a", volume - overlap, area),
        ] {
            let op = ops.iter().find(|o| o["op"] == name).unwrap();
            assert!(
                (op["volume"].as_f64().unwrap() - v).abs() < 1e-8,
                "{id} {name}"
            );
            assert!(
                (op["area"].as_f64().unwrap() - a).abs() < 1e-8,
                "{id} {name}"
            );
        }
    }
    assert_eq!(counts, [[20, 3], [24, 3], [16, 3]]);
    assert!(pilots.is_empty());
}

#[test]
fn native_tubes_preserve_scale_location_and_crossing_rod_perturbations() {
    use std::f64::consts::PI;
    let nine: serde_json::Value =
        serde_json::from_str(include_str!("../pilots/cylinders/ranges/record.json")).unwrap();
    let mut pilots: BTreeMap<_, _> = nine["cases"]
        .as_array()
        .unwrap()
        .iter()
        .map(|c| (c["id"].as_str().unwrap(), c))
        .collect();
    assert_eq!(pilots.len(), 9);
    let mut counts = [[0; 2]; 3];
    let mut variants = BTreeSet::new();
    let mut sources = BTreeMap::new();
    for group in [
        "pilot2", "round2", "pilot15", "round15", "pilot40", "round40",
    ] {
        for case in recorded_cases(&format!("{group}/tube/ranges")) {
            let id = case["id"].as_str().unwrap();
            let family = match case["family"].as_str().unwrap() {
                "scaled" => 0,
                "far-from-origin" => 1,
                "rods-a-hair-apart" => 2,
                _ => panic!("{id}"),
            };
            counts[family][0] += 1;
            if let Some(pilot) = pilots.remove(id) {
                counts[family][1] += 1;
                for key in ["a", "b", "outcome", "checks", "result"] {
                    assert_eq!(case[key], pilot[key]);
                }
            }
            assert_eq!(case["result"], "1e-7");
            let mut tubes = [0; 2];
            let mut centres = [[0.; 3]; 2];
            for (i, key) in ["a", "b"].into_iter().enumerate() {
                let shape = &case[key];
                let op = &case["ops"][i];
                assert_eq!(op["op"], key);
                let h = shape["height"].as_f64().unwrap();
                let (a, b) = match shape["kind"].as_str().unwrap() {
                    "cylinder" => {
                        tubes[i] = 1;
                        let r = shape["radius"].as_f64().unwrap();
                        (r, r)
                    }
                    "cone" => {
                        assert_eq!(key, "a");
                        (
                            shape["bottom"].as_f64().unwrap(),
                            shape["top"].as_f64().unwrap(),
                        )
                    }
                    _ => panic!("{id}"),
                };
                // Compare mass properties per unit height, including very small parts.
                let (u, v) = (a / h, b / h);
                let q = u * u + u * v + v * v;
                let volume = PI * q / 3.;
                let area = PI * (u * u + v * v + (u + v) * 1f64.hypot(u - v));
                let z = h * (u * u + 2. * u * v + 3. * v * v) / (4. * q);
                assert!(
                    (op["volume"].as_f64().unwrap() / h.powi(3) / volume - 1.).abs() < 1e-8,
                    "{id}"
                );
                assert!(
                    (op["area"].as_f64().unwrap() / h.powi(2) / area - 1.).abs() < 1e-8,
                    "{id}"
                );
                for j in 0..3 {
                    let p = shape["frame"]["origin"][j].as_f64().unwrap()
                        + z * shape["frame"]["z"][j].as_f64().unwrap();
                    centres[i][j] = p;
                    assert!(
                        (op["centroid"][j].as_f64().unwrap() - p).abs() < 1e-8,
                        "{id}"
                    );
                }
            }
            if family == 2 {
                // The prescribed midpoints are the nearest points of the two axes.
                let distance = (0..3)
                    .map(|j| (centres[0][j] - centres[1][j]).powi(2))
                    .sum::<f64>()
                    .sqrt();
                let dr =
                    case["a"]["radius"].as_f64().unwrap() - case["b"]["radius"].as_f64().unwrap();
                let change = [5e-8, 1e-7, 2e-7, 1e-6, 1e-4]
                    .iter()
                    .position(|v| (dr.max(distance) - v).abs() < 1e-12)
                    .unwrap();
                assert!(dr.min(distance).abs() < 1e-12);
                assert!(variants.insert((dr > distance, change)));
            }
            assert!(sources.insert(id.to_owned(), tubes).is_none());
        }
    }
    assert_eq!(variants.len(), 10);
    assert!(pilots.is_empty());
    assert_eq!(counts, [[27, 3], [18, 3], [10, 3]]);
    check_tube_hashes(
        &sources,
        include_str!("../pilots/cylinders/ranges/sources.csv"),
    );
}

#[test]
fn extruded_profiles_with_native_cylinders() {
    check_mixed_cylinder_pairs(
        include_str!("../pilots/cylinders/profiles/record.json"),
        include_str!("../pilots/cylinders/profiles/sources.csv"),
        &[
            "pilot4/tube/profiles",
            "round4/tube/profiles",
            "pilot33/tube/profiles",
            "round33/tube/profiles",
            "pilot84/tube/profiles",
            "round84/tube/profiles",
        ],
        ["extrusions", "restarted-extrusions", "shaft-off-bore"],
        [[21, 0, 0], [9, 0, 0], [6, 0, 0]],
    );
}

fn extrusion_integrals(shape: &serde_json::Value) -> (f64, f64, [f64; 3]) {
    let mut area = 0.;
    let mut perimeter = 0.;
    let mut moment = [0.; 2];
    for boundary in shape["profile"].as_array().unwrap() {
        for seg in boundary.as_array().unwrap() {
            let [a, b]: [[f64; 2]; 2] = if let Some(line) = seg.get("line") {
                let [a, b]: [[f64; 2]; 2] = serde_json::from_value(line.clone()).unwrap();
                perimeter += (a[0] - b[0]).hypot(a[1] - b[1]);
                [a, b]
            } else {
                let arc = &seg["arc"];
                let [x, y]: [f64; 2] = serde_json::from_value(arc["center"].clone()).unwrap();
                let r = arc["radius"].as_f64().unwrap();
                let t = arc["start"].as_f64().unwrap();
                let d = arc["sweep"].as_f64().unwrap();
                // Signed circular segment between arc and chord. Subtract the
                // triangle from the sector and take moments about the centre.
                let s = r * r * (d - d.sin()) / 2.;
                let m = 2. * (r * (d / 2.).sin()).powi(3) / 3.;
                area += s;
                moment[0] += s * x + m * (t + d / 2.).cos();
                moment[1] += s * y + m * (t + d / 2.).sin();
                perimeter += r * d.abs();
                [t, t + d].map(|u| [x + r * u.cos(), y + r * u.sin()])
            };
            // Triangle with third vertex at the local origin. Signed sums
            // preserve holes and are invariant to the first edge.
            let w = (a[0] * b[1] - a[1] * b[0]) / 2.;
            area += w;
            for j in 0..2 {
                moment[j] += w * (a[j] + b[j]) / 3.;
            }
        }
    }
    assert!(area > 0.);
    let h = shape["height"].as_f64().unwrap();
    (
        area * h,
        2. * area + perimeter * h,
        [moment[0] / area, moment[1] / area, h / 2.],
    )
}

#[test]
fn seams_and_separated_operands_with_native_cylinders() {
    check_mixed_cylinder_pairs(
        include_str!("../pilots/cylinders/seams/record.json"),
        include_str!("../pilots/cylinders/seams/sources.csv"),
        &[
            "pilot2/tube/seams",
            "round2/tube/seams",
            "pilot8/tube/seams",
            "round8/tube/seams",
            "pilot84/tube/seams",
            "round84/tube/seams",
        ],
        ["box-past-cylinder-top", "seams-poles", "separated"],
        [[6, 0, 0], [20, 0, 0], [6, 0, 0]],
    );
}
