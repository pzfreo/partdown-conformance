//! Re-evaluate selected calls from primary archives without invoking PartUp.
use super::{ResultBox, judge, selected_cases, selection};
use partdown_corpus::recording::Recording;
use serde_json::Value;
use std::{collections::BTreeMap, env, fs, path::Path};

fn report(dir: &Path) -> ResultBox<Value> {
    Ok(serde_json::from_slice(&fs::read(dir.join("report.json"))?)?)
}

pub fn run(ids: &str, dir: &Path, batches: &[String]) -> ResultBox<()> {
    let wanted = selection(ids)?;
    let mut sources = BTreeMap::new();
    let mut original = BTreeMap::new();
    let mut calibration = None;
    let mut settings = None;
    for batch in batches {
        let root = Path::new(batch);
        let order = fs::read_to_string(root.join("order.ids"))?;
        if !order.lines().any(|id| wanted.contains(id)) {
            continue;
        }
        let prior = report(root)?;
        let rows = prior["cases"].as_array().ok_or("missing cases")?;
        if rows.len() != order.lines().count()
            || root.join("session-2").exists()
            || prior["environment"]["threads"].as_u64().is_some_and(|n| n > 1)
        {
            return Err(format!("invalid single-worker recording: {batch}").into());
        }
        let mut session = Recording::open(&root.join("session-1"))?;
        if calibration.is_none() {
            calibration = Some(Recording::open(&root.join("calibration"))?);
            settings = Some(prior.clone());
        }
        if session.metadata != calibration.as_ref().unwrap().metadata {
            return Err("mixed worker configurations".into());
        }
        check_settings(settings.as_ref().unwrap(), &prior)?;
        for (index, (id, row)) in order.lines().zip(rows).enumerate() {
            if row["id"] != id {
                return Err(format!("wrong archive order in {batch}").into());
            }
            if wanted.contains(id) {
                let path = session.cases.remove(&index).ok_or("missing recorded calls")?;
                if sources.insert(id.to_owned(), path).is_some() {
                    return Err(format!("duplicate recording for {id}").into());
                }
                original.insert(id.to_owned(), row.clone());
            }
        }
    }
    if sources.len() != wanted.len() {
        return Err("incomplete recording selection".into());
    }
    let all = selected_cases(ids)?;
    let calibration = calibration.ok_or("missing calibration")?;
    let mut cases = BTreeMap::new();
    let mut order = String::new();
    for (i, case) in all.iter().enumerate() {
        cases.insert(i, sources.remove(&case.id).ok_or("unknown case")?);
        order.push_str(&case.id);
        order.push('\n');
    }
    let selected = Recording { metadata: calibration.metadata.clone(), cases };
    fs::create_dir(dir)?;
    fs::write(dir.join("order.ids"), order)?;
    fs::write(dir.join("calibration.json"), serde_json::to_vec(&calibration)?)?;
    fs::write(dir.join("session-1.json"), serde_json::to_vec(&selected)?)?;
    let worker = env::current_exe()?.with_file_name("partup-springcraft");
    judge(&all, &dir.join("report.json"), 1, |i| {
        let label = if i == 0 { "calibration" } else { "session-1" };
        vec![
            worker.display().to_string(),
            "--archive".into(),
            dir.join(label).display().to_string(),
            "--saved-outputs".into(),
            dir.join(format!("{label}.json")).display().to_string(),
        ]
    })?;
    let result = report(dir)?;
    check_settings(settings.as_ref().unwrap(), &result)?;
    for row in result["cases"].as_array().ok_or("missing outcomes")? {
        let old = &original[row["id"].as_str().ok_or("missing ID")?];
        for field in ["a", "b", "family", "test", "asset"] {
            if old[field] != row[field] {
                return Err(format!("changed input {field} for {}", row["id"]).into());
            }
        }
    }
    Ok(())
}

fn check_settings(a: &Value, b: &Value) -> ResultBox<()> {
    for key in ["suite", "contract", "kernel", "unsupported", "tolerance", "time_limit_ms"] {
        if a[key].is_null() || a[key] != b[key] {
            return Err(format!("inconsistent {key}").into());
        }
    }
    Ok(())
}
