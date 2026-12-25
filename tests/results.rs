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
            assert_eq!(case["outcome"], row[1], "{id}");
            assert!(dir.join(row[3]).is_file(), "{id}");
            match row[2] {
                "Pass" => assert_eq!(row[1], "pass", "{id}"),
                "PartUp issue" | "Partdown expressivity issue" => {
                    assert_ne!(row[1], "pass", "{id}");
                    assert_ne!(row[3], "record.json", "{id}");
                }
                "" => continue, // Under investigation, no final outcome.
                other => panic!("unknown outcome {other} for {id}"),
            }
            *totals.entry(row[2].to_string()).or_insert(0usize) += 1;
        }
        assert!(lines.next().is_none());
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
