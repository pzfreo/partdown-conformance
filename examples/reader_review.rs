//! Summarise current misses only. Superseded comparisons remain in their batches.
use serde_json::Value;
use std::{collections::BTreeMap, fs};
// Check secondary clauses even if the headline failure is identical.
fn recorded_case(record: &str, id: &str) -> Value {
    let data: Value =
        serde_json::from_slice(&fs::read(format!("results/{record}")).unwrap()).unwrap();
    data["cases"]
        .as_array()
        .unwrap()
        .iter()
        .find(|c| c["id"] == id)
        .unwrap()
        .clone()
}
fn main() {
    let index = fs::read_to_string("results/cases.csv").unwrap();
    let mut reports = BTreeMap::new();
    let mut counts = BTreeMap::new();
    let mut rows = Vec::new();
    for row in index.lines().skip(1) {
        let fields: Vec<_> = row.split(',').collect();
        let [id, _, _, primary, review, record, evidence, ..] = fields[..] else {
            panic!("{row}")
        };
        if !matches!(primary, "fail" | "timeout") {
            continue;
        }
        let path = record.strip_suffix("record.json").unwrap().to_owned() + "comparison.json";
        let report: &Value = reports.entry(path.clone()).or_insert_with(|| {
            serde_json::from_slice(&fs::read(format!("results/{path}")).unwrap()).unwrap()
        });
        let pair = report["cases"]
            .as_array()
            .unwrap()
            .iter()
            .find(|p| p["id"] == id)
            .unwrap();
        assert_eq!(pair["quiddity"]["outcome"], primary);
        let secondary = pair["occt"]["outcome"].as_str().unwrap();
        assert_eq!(pair["marks_differ"], primary != secondary);
        let changes = partdown_corpus::clauses::differences(
            &recorded_case(record, id),
            &recorded_case(&record.replace("record.json", "occt.json"), id),
        )
        .unwrap();
        if pair.get("clause_differences").is_some() {
            assert_eq!(pair["clause_differences"], serde_json::json!(changes));
            assert_eq!(pair["clauses_differ"], !changes.is_empty());
        }
        let difference = if primary != secondary {
            "Mark"
        } else if pair["reasons_differ"] == true {
            "Reason"
        } else if !changes.is_empty() {
            "Clause"
        } else {
            "None"
        };
        *counts
            .entry((review, primary, secondary.to_owned(), difference))
            .or_insert(0usize) += 1;
        rows.push(format!("| [{id}]({evidence}) | {review} | {primary} | {secondary} | {difference} | [Both reasons and hashes]({path}) |"));
    }
    println!("# OCCT second opinions on current Quiddity failures and timeouts\n");
    println!(
        "Each row uses the [current primary record](cases.csv) and its paired replay. The table excludes superseded comparisons, refusals and unsupported marks. OCCT results remain diagnostic. A different mark or reason alone cannot settle which reader or compiler is responsible.\n"
    );
    println!("| Review | Quiddity | OCCT | Difference | IDs |\n|---|---|---|---|---:|");
    for ((review, p, s, d), n) in counts {
        println!("| {review} | {p} | {s} | {d} | {n} |")
    }
    println!(
        "\nDifference lists the first discrepancy in mark, headline reason or check verdicts. See [loft checks](pilot44/README.md#normal-enabled-retest) for the Q11 disagreement. The case links lead to review evidence. Search the linked JSON by ID for the two judge explanations and hashes of recorded exports. The [timeout traces](reader-stages.md) cover missing final measurements in rounds 74 and 85.\n"
    );
    println!(
        "| ID | Review | Quiddity | OCCT | Difference | Comparison |\n|---|---|---|---|---|---|"
    );
    for r in rows {
        println!("{r}")
    }
}
