//! Offline, deterministic coverage table. No compiler or measurement calls.
use std::{
    collections::{BTreeMap, BTreeSet},
    fs,
};

fn main() {
    let inventory = fs::read_to_string("suite/inventory.csv").unwrap();
    let mut families = BTreeMap::new();
    let mut by_id = BTreeMap::new();
    for row in inventory.lines().skip(1) {
        let mut fields = row.split(',');
        let (id, family) = (fields.next().unwrap(), fields.next().unwrap());
        assert!(by_id.insert(id, family).is_none());
        families.entry(family).or_insert([0usize; 14])[0] += 1;
    }
    assert_eq!(by_id.len(), 5217);
    let mut seen = BTreeSet::new();
    for dir in fs::read_dir("results").unwrap() {
        let path = dir.unwrap().path();
        if !path.is_dir() || !path.file_name().unwrap().to_str().is_some_and(|name| {
            name.starts_with("pilot") || name.starts_with("round")
        }) {
            continue;
        }
        let rows = fs::read_to_string(path.join("outcomes.csv")).unwrap();
        for line in rows.lines().skip(1) {
            let fields = line.split(',').collect::<Vec<_>>();
            let [id, judge, review, _] = fields[..] else {
                panic!("invalid record {line}")
            };
            assert!(seen.insert(id.to_string()), "duplicate {id}");
            let counts = families.get_mut(by_id[id]).unwrap();
            counts[match judge {
                "pass" => 1,
                "fail" => 2,
                "unsupported" => 3,
                "refused" => 9,
                "timeout" => 12,
                other => panic!("unknown judge outcome {other}"),
            }] += 1;
            counts[match review {
                "Pass" => 4,
                "PartUp issue" => 5,
                "Harness measurement pending" => 13,
                "A - Documented language limit" => 10,
                "B - No public evidence either way" => 6,
                "C - Translator gap" => 11,
                "" => 7,
                other => panic!("unknown review outcome {other}"),
            }] += 1;
        }
    }
    println!(
        "family,total,judge_pass,judge_fail,judge_unsupported,reviewed_pass,partup_issue,b_no_public_evidence,under_review,untested,judge_refused,a_documented_limit,c_translator_gap,judge_timeout,harness_measurement_pending"
    );
    let mut total = [0; 14];
    for (family, mut values) in families {
        values[8] = values[0] - values[12] - values[9] - values[1..4].iter().sum::<usize>();
        for (a, v) in total.iter_mut().zip(values) {
            *a += v;
        }
        print_row(family, values);
    }
    print_row("TOTAL", total);
}

fn print_row(name: &str, values: [usize; 14]) {
    print!("{name}");
    for value in values {
        print!(",{value}");
    }
    println!();
}
