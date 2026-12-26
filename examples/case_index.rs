//! Join the latest recorded judge marks to reviews and separate fallback probes.
use std::{collections::BTreeMap, fs};

fn main() {
    let probes = fs::read_to_string("pilots/v3/outcomes.csv").unwrap();
    let mut fallback = BTreeMap::new();
    for line in probes.lines().skip(1) {
        let mut fields = line.split(',');
        let id = fields.next().unwrap();
        assert_eq!(fields.next(), Some("3"));
        let compiler = fields.next().unwrap();
        let stage = fields.next().unwrap();
        let exit = fields.next().unwrap();
        assert!(fallback
            .insert(id, format!("{compiler} {stage} exit {exit}"))
            .is_none());
    }
    let mut rows = BTreeMap::new();
    for entry in fs::read_dir("results").unwrap() {
        let dir = entry.unwrap().path();
        if !dir.is_dir() {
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
    for line in fs::read_to_string("suite/inventory.csv")
        .unwrap()
        .lines()
        .skip(1)
    {
        let (id, details) = line.split_once(',').unwrap();
        println!("{},{details}", rows.remove(id).unwrap());
    }
    assert!(rows.is_empty());
}
