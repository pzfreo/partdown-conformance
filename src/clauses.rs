//! Compare judge verdicts without rescoring measurements or choosing a reader.
use serde_json::{Value, json};
use std::collections::{BTreeMap, BTreeSet};

fn checks(row: &Value) -> Result<BTreeMap<(&str, usize), Value>, String> {
    let mut counts = BTreeMap::new();
    let mut marks = BTreeMap::new();
    for check in row["checks"].as_array().ok_or("missing check list")? {
        let clause = check["clause"].as_str().ok_or("missing clause")?;
        let n = counts.entry(clause).or_insert(0);
        *n += 1;
        // A skipped check has a null verdict. Keep the whole entry so
        // it remains distinct from a check absent from this report.
        marks.insert(
            (clause, *n),
            json!({"ok":check["ok"], "tier":check["tier"]}),
        );
    }
    Ok(marks)
}

/// Pair each repeated clause by occurrence within that clause. A missing
/// check must not shift every subsequent, unrelated comparison.
pub fn differences(primary: &Value, secondary: &Value) -> Result<Vec<Value>, String> {
    if !primary["id"].is_string() || primary["id"] != secondary["id"] {
        return Err("reader case IDs differ or are missing".into());
    }
    let a = checks(primary)?;
    let b = checks(secondary)?;
    let keys: BTreeSet<_> = a.keys().chain(b.keys()).copied().collect();
    Ok(keys
        .into_iter()
        .filter(|key| a.get(key) != b.get(key))
        .map(|key| {
            json!({
                "clause": key.0, "occurrence": key.1,
                "quiddity": a.get(&key), "occt": b.get(&key)
            })
        })
        .collect())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn repeated_skipped_missing_and_tier_changes_are_distinct() {
        let a = json!({"id":"one","checks":[
            {"clause":"B4","tier":"1e-7","ok":true},
            {"clause":"Q7","tier":"fail","ok":false},
            {"clause":"B4","tier":"fail","ok":false},
            {"clause":"Q11","ok":null}
        ]});
        let mut b = a.clone();
        b["checks"].as_array_mut().unwrap().remove(3);
        b["checks"][0]["tier"] = json!("different");
        b["checks"][2]["ok"] = json!(true);
        let d = differences(&a, &b).unwrap();
        assert_eq!(d.len(), 3);
        assert_eq!(d[0]["occurrence"], 1);
        assert_eq!(d[1]["occurrence"], 2);
        assert_eq!(d[2]["clause"], "Q11");
        assert!(d[2]["quiddity"].is_object() && d[2]["occt"].is_null());
        assert!(differences(&a, &a).unwrap().is_empty());
        b["id"] = json!("two");
        assert!(differences(&a, &b).is_err());
        assert!(differences(&a, &json!({"id":"one"})).is_err());
    }
}
