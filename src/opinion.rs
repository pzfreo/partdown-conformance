//! Score only recorded misses. The primary report remains authoritative.
use super::{ResultBox, judge, selected_cases};
use serde_json::{Value, json};
use std::{env, fs, path::Path};

fn read(path: &Path) -> ResultBox<Value> {
    Ok(serde_json::from_slice(&fs::read(path)?)?)
}
fn mark(row: &Value) -> Value {
    json!({"outcome":row["outcome"],"result":row["result"],"why":row["why"]})
}
fn disagreements(a: &Value, b: &Value) -> bool {
    a["outcome"] != b["outcome"] || a["result"] != b["result"]
}
pub fn compare(old: &Path, dir: &Path) -> ResultBox<()> {
    let report = read(&old.join("report.json"))?;
    if report["environment"]["threads"].as_u64().is_some_and(|n| n > 1) {
        return Err("second opinion requires a single-thread case order".into());
    }
    let language = if cfg!(feature = "inferred") { "2+3" } else { "2" };
    if report["kernel"]["name"] != format!("Partdown {language} / PartUp CLI / Quiddity") {
        return Err("expected the primary Quiddity report".into());
    }
    let original = report["cases"].as_array().ok_or("missing cases")?;
    let order = fs::read_to_string(old.join("order.ids"))?;
    if original.len() != order.lines().count()
        || original
            .iter()
            .zip(order.lines())
            .any(|(row, id)| row["id"] != id)
    {
        return Err("archive order mismatch".into());
    }
    // A timeout can interrupt the very first build. There is then no
    // recorded STEP for a second reader. Keep the original judge mark.
    let workers = fs::read_dir(old.join("session-1"))?
        .map(|entry| entry.map(|e| e.path()))
        .collect::<Result<Vec<_>, _>>()?;
    let mut misses: Vec<_> = original
        .iter()
        .enumerate()
        .filter(|(_, r)| r["outcome"] == "fail" || r["outcome"] == "timeout")
        .collect();
    misses.retain(|(index, row)| {
        if row["outcome"] != "timeout" {
            return true;
        }
        for worker in &workers {
            let first = worker.join(format!("{index:05}")).join("0001");
            if first.join("input.part").is_file()
                && !first.join("output.step").exists()
                && !first.join("stderr.txt").exists()
            {
                eprintln!("No first export for timed-out case {}", row["id"]);
                return false;
            }
        }
        true
    });
    if misses.is_empty() {
        return Err("no failures or timeouts in this recording".into());
    }
    let worker = env::current_exe()?.with_file_name("partup-springcraft");
    if !worker.with_file_name("occt-measure").is_file() {
        return Err("build the optional reader with bash build-occt.sh".into());
    }
    fs::create_dir(dir)?;
    fs::write(
        dir.join("order.ids"),
        misses
            .iter()
            .map(|(_, r)| format!("{}\n", r["id"].as_str().unwrap()))
            .collect::<String>(),
    )?;
    let all = selected_cases(
        dir.join("order.ids")
            .to_str()
            .ok_or("invalid archive path")?,
    )?;
    if all
        .iter()
        .zip(&misses)
        .any(|(case, (_, row))| case.id != row["id"])
    {
        return Err("case order changed".into());
    }
    fs::write(dir.join("calibration.map"), "0\n")?;
    fs::write(
        dir.join("cases.map"),
        misses
            .iter()
            .map(|(i, _)| format!("{i}\n"))
            .collect::<String>(),
    )?;
    let secondary = dir.join("report.json");
    judge(&all, &secondary, 1, |i| {
        let (session, map) = if i == 0 {
            ("calibration", "calibration.map")
        } else {
            ("session-1", "cases.map")
        };
        vec![
            worker.display().to_string(),
            "--archive".into(),
            dir.join(session).display().to_string(),
            "--replay".into(),
            old.join(session).display().to_string(),
            "--occt-recording".into(),
            dir.join(map).display().to_string(),
        ]
    })?;
    let other = read(&secondary)?;
    if other["suite"] != report["suite"]
        || other["contract"] != report["contract"]
        || other["cases"].as_array().map(Vec::len) != Some(misses.len())
        || other["tolerance"] != report["tolerance"]
        || other["kernel"]["name"] != format!("Partdown {language} / PartUp CLI / OCCT second opinion")
    {
        return Err("incompatible second report".into());
    }
    let mut folders = std::collections::BTreeMap::new();
    for worker in fs::read_dir(dir.join("session-1"))? {
        for case in fs::read_dir(worker?.path())? {
            let case = case?;
            if !case.file_type()?.is_dir() {
                continue;
            }
            let index = case.file_name().to_string_lossy().parse::<usize>()?;
            if index >= misses.len() || folders.insert(index, case.path()).is_some() {
                return Err("ambiguous second opinion case index".into());
            }
        }
    }
    let mut comparisons = vec![];
    for (index, (_, row)) in misses.iter().enumerate() {
        let second = &other["cases"][index];
        let mut exports = std::collections::BTreeMap::new();
        for call in fs::read_dir(folders.get(&index).ok_or("missing comparison folder")?)? {
            let call = call?;
            let path = call.path().join("measurements.json");
            if path.exists() {
                exports.insert(
                    call.file_name().to_string_lossy().into_owned(),
                    read(&path)?,
                );
            }
        }
        if exports.is_empty() {
            return Err("no comparable STEP exports".into());
        }
        let differs = disagreements(row, second);
        let clauses = partdown_corpus::clauses::differences(row, second)?;
        for change in &clauses {
            println!("{} clause difference: {change}", row["id"]);
        }
        let reasons_differ = row["why"] != second["why"];
        if reasons_differ {
            println!("  primary {}\n  secondary {}", row["why"], second["why"]);
        }
        println!(
            "{} Quiddity {} OCCT {}{}",
            row["id"],
            row["result"],
            second["result"],
            if differs { " (disagree)" } else { "" }
        );
        comparisons.push(json!({
            "id": row["id"],
            "quiddity": mark(row),
            "occt": mark(second),
            "marks_differ": differs,
            "reasons_differ": reasons_differ,
            "clauses_differ": !clauses.is_empty(),
            "clause_differences": clauses,
            "exports": exports
        }));
    }
    let summary =
        json!({"primary":report["kernel"],"secondary":other["kernel"],"cases":comparisons});
    fs::write(
        dir.join("comparison.json"),
        serde_json::to_string_pretty(&summary)? + "\n",
    )?;
    Ok(())
}
