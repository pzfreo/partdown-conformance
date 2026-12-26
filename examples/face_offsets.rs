//! Audit recorded offset_faces requests without operating on solids or running the judge.
use serde_json::Value;
use std::{collections::BTreeSet, fs};

fn main() {
    let mut seen = BTreeSet::new();
    let mut passed = 0;
    println!("id,record,stock,points,by,review");
    for row in include_str!("../results/cases.csv").lines().skip(1) {
        let fields: Vec<_> = row.split(',').collect();
        if fields[9] != "offset_faces" {
            continue;
        }
        let (id, record, family) = (fields[0], fields[5], fields[8]);
        assert!(seen.insert(id));
        let report: Value =
            serde_json::from_slice(&fs::read(format!("results/{record}")).unwrap()).unwrap();
        let c = report["cases"]
            .as_array()
            .unwrap()
            .iter()
            .find(|c| c["id"] == id)
            .unwrap();
        let (a, f) = (&c["a"], &c["feature"]);
        assert_eq!(f["act"], "offset_faces");
        let kind = a["kind"].as_str().unwrap();
        let points = f["points"].as_array().unwrap();
        let n = points.len();
        let d = f["size"].as_f64().unwrap();
        let segments = a["profile"][0].as_array().map(Vec::len);
        let review = match (family, kind, n, d > 0.) {
            ("invalid-points", "box", 1, true) => {
                assert!(points[0][2].as_f64().unwrap() > a["size"][2].as_f64().unwrap());
                "point above cap"
            }
            ("invalid-new-acts", "box", 1, false) => {
                assert_eq!(points[0][2], a["size"][2]);
                assert!(-d > a["size"][2].as_f64().unwrap());
                "cap through floor"
            }
            ("invalid-new-acts", "extrude", 1, true) => {
                let top = a["profile"][0][4]["line"][0][1].as_f64().unwrap();
                assert!(points[0][2].as_f64().unwrap() + d > top);
                "shelf beyond top"
            }
            ("offset-faces", "cylinder", 1, _) => "cylindrical wall",
            ("offset-faces", "box", 2..=3, _) => "multiple box faces",
            ("offset-faces", "box" | "extrude", 1, true) => "outward wall",
            ("offset-faces", "box" | "extrude", 1, false) => "inward wall",
            ("closing-offsets", "extrude", 1, _) => match (segments, d > 0.) {
                (Some(6), false) => "lower high shelf",
                (Some(6), true) => "raise low shelf",
                (Some(8), true) => "fill slot",
                _ => panic!("{id}"),
            },
            ("shrink-chamfered-boxes", "extrude", 7, false) => {
                assert_eq!(segments, Some(5));
                "five walls and two caps"
            }
            ("faces-past-closing", "extrude", 2, false) => {
                assert_eq!(a["profile"].as_array().unwrap().len(), 3);
                "merge two holes"
            }
            ("faces-past-closing", "revolve", 1, false) => "sphere loses flat",
            ("faces-past-closing", "extrude" | "revolve", 2.., _) => "all faces past closure",
            _ => panic!("{id}"),
        };
        if matches!(review, "lower high shelf" | "inward wall") {
            assert_eq!((fields[3], fields[4]), ("pass", "Pass"));
            passed += 1;
        } else {
            assert_eq!(fields[4], "B - No public evidence either way");
            assert_eq!(fields[11], "no direct offset_faces mapping");
        }
        println!("{id},{record},{kind},{n},{d},{review}");
    }
    assert_eq!((seen.len(), passed), (95, 12));
}
