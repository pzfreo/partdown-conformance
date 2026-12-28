mod corpus;
mod opinion;
mod rejudge;
use partdown_corpus::partdown;

use brep_conformance::{
    generate::{self, Case},
    run,
};
use brep_protocol::Remote;
use std::{collections::BTreeSet, env, fs, path::Path, time::Duration};

fn cases() -> Result<Vec<Case>, String> {
    let mut all = generate::cases(1);
    all.extend(generate::nist_cases(Path::new("upstream/nist"))?);
    all.sort_by(|a, b| a.id.cmp(&b.id));
    assert_eq!(all.len(), 5217);
    assert!(all.windows(2).all(|pair| pair[0].id != pair[1].id));
    Ok(all)
}

fn selection(path: &str) -> Result<BTreeSet<String>, String> {
    let list = fs::read_to_string(path).map_err(|e| e.to_string())?;
    let ids = list.lines().map(String::from).collect::<BTreeSet<_>>();
    if ids.is_empty() || ids.contains("") || ids.len() != list.lines().count() {
        return Err("empty or duplicate selection".into());
    }
    Ok(ids)
}

type ResultBox<T> = Result<T, Box<dyn std::error::Error>>;

fn selected_cases(ids: &str) -> ResultBox<Vec<Case>> {
    let selected = selection(ids)?;
    // Reuse only the immutable upstream input catalogue. Every selection
    // gets fresh owned cases, calibration, worker, judge and output tree.
    static INPUTS: std::sync::OnceLock<Result<Vec<Case>, String>> = std::sync::OnceLock::new();
    let inputs = INPUTS.get_or_init(cases).as_ref().map_err(Clone::clone)?;
    let all: Vec<_> = inputs
        .iter()
        .filter(|c| selected.contains(&c.id))
        .cloned()
        .collect();
    if selected.len() != all.len() {
        return Err("unknown case ID".into());
    }
    Ok(all)
}

// Keep the original judge, including its calibration and case ordering.
// The worker receives modelling calls only. The ID map stays on this side.
fn judge(
    all: &[Case],
    out: &Path,
    threads: usize,
    command: impl Fn(usize) -> Vec<String> + Sync,
) -> ResultBox<()> {
    use std::sync::atomic::{AtomicUsize, Ordering};
    if out.exists() {
        return Err("report already exists".into());
    }
    let limit = Duration::from_secs(60);
    let sessions = AtomicUsize::new(0);
    let result = run::run(
        || Remote::new(command(sessions.fetch_add(1, Ordering::Relaxed)), limit),
        all,
        threads,
        None,
        &run::Exports::default(),
        Some(limit),
    )?;
    serde_json::to_writer_pretty(fs::File::create_new(out)?, &result)?;
    let rows = result["cases"].as_array().ok_or("missing judge outcomes")?;
    if rows.len() != all.len() {
        return Err("incomplete report".into());
    }
    for (case, row) in all.iter().zip(rows) {
        if row["id"] != case.id {
            return Err("wrong case order".into());
        }
        println!("{} {} {}", case.id, row["outcome"], row["result"]);
    }
    Ok(())
}

fn run_cli(ids: &str, dir: &Path, opts: &[String]) -> ResultBox<()> {
    let mut threads = 1usize;
    let mut step = false;
    let mut normals = false;
    let mut closest = false;
    let mut interference = false;
    let mut drawings = false;
    let mut screw = false;
    let mut sweep = false;
    let mut cylinder = false;
    let mut batch_drill = false;
    let mut curvature = false;
    let mut raw_profiles = false;
    let mut sweep_path = false;
    let mut replay = None;
    let mut args = opts.iter();
    while let Some(arg) = args.next() {
        match arg.as_str() {
            "--threads" => threads = args.next().ok_or("missing thread count")?.parse()?,
            "--screw" => screw = true,
            "--sweep" => sweep = true,
            "--cylinder" => cylinder = true,
            "--pilot-batch-drill" => batch_drill = true,
            "--curvature" => curvature = true,
            "--raw-profiles" => raw_profiles = true,
            "--sweep-path" => sweep_path = true,
            "--closest" => closest = true,
            "--drawings" => drawings = true,
            "--interference" => interference = true,
            "--normals" => normals = true,
            "--step-input" => step = true,
            "--replay" => replay = Some(Path::new(args.next().ok_or("missing previous run")?)),
            _ => return Err(format!("unexpected argument {arg}").into()),
        }
    }
    if batch_drill && !cylinder {
        return Err("--pilot-batch-drill requires --cylinder".into());
    }
    if threads == 0 || (threads != 1 && replay.is_some()) {
        return Err("use a positive thread count and one thread for replay".into());
    }
    if dir.exists() {
        return Err("choose a new run directory".into());
    }
    let exe = env::current_exe()?
        .with_file_name(format!("partup-springcraft{}", env::consts::EXE_SUFFIX));
    if !exe.is_file() {
        return Err("build the worker with cargo build --locked --release --bins".into());
    }
    if let Some(old) = replay {
        if old.join("session-2").exists() {
            return Err("replay requires a single-session recording".into());
        }
        for label in ["calibration", "session-1"] {
            let recording = partdown_corpus::recording::Recording::open(&old.join(label))?;
            recording
                .check_profile_mode(raw_profiles)
                .map_err(|reason| format!("{label}: {reason}"))?;
        }
    }
    let all = selected_cases(ids)?;
    let order = all
        .iter()
        .map(|c| format!("{}\n", c.id))
        .collect::<String>();
    if let Some(old) = replay {
        if fs::read_to_string(old.join("order.ids"))? != order {
            return Err("replay selection differs".into());
        }
        let previous: serde_json::Value =
            serde_json::from_slice(&fs::read(old.join("report.json"))?)?;
        let missing = previous["unsupported"]
            .as_array()
            .ok_or("missing capability list")?;
        for (op, enabled, flag) in [
            ("screw", screw, "--screw"),
            ("sweep", sweep, "--sweep"),
            ("cylinder", cylinder, "--cylinder"),
            ("difference_all", batch_drill, "--pilot-batch-drill"),
            ("curvature", curvature, "--curvature"),
            ("sweep_path", sweep_path, "--sweep-path"),
            ("closest", closest, "--closest"),
            ("section", drawings, "--drawings"),
            ("interference", interference, "--interference"),
            ("normal", normals, "--normals"),
            ("read_step", step, "--step-input"),
        ] {
            if missing.iter().any(|item| item == op) == enabled {
                return Err(format!("replay setting for {flag} differs from the recording").into());
            }
        }
    }
    if let Some(parent) = dir.parent() {
        fs::create_dir_all(parent)?;
    }
    fs::create_dir(dir)?;
    fs::write(dir.join("order.ids"), order)?;
    let report = dir.join("report.json");
    judge(&all, &report, threads, |i| {
        let label = if i == 0 {
            "calibration".to_string()
        } else {
            format!("session-{i}")
        };
        let mut cmd = vec![
            exe.display().to_string(),
            "--archive".into(),
            dir.join(&label).display().to_string(),
        ];
        if cylinder {
            cmd.push("--cylinder".into());
        }
        if batch_drill {
            cmd.push("--pilot-batch-drill".into());
        }
        if raw_profiles {
            cmd.push("--raw-profiles".into());
        }
        if curvature {
            cmd.push("--curvature".into());
        }
        if sweep_path {
            cmd.push("--sweep-path".into());
        }
        if sweep {
            cmd.push("--sweep".into());
        }
        if screw {
            cmd.push("--screw".into());
        }
        if interference {
            cmd.push("--interference".into());
        }
        if drawings {
            cmd.push("--drawings".into());
        }
        if closest {
            cmd.push("--closest".into());
        }
        if normals {
            cmd.push("--normals".into());
        }
        if step {
            cmd.push("--step-input".into());
        }
        if let Some(old) = replay {
            cmd.extend(["--replay".into(), old.join(label).display().to_string()]);
        }
        cmd
    })?;
    if let Some(old) = replay {
        let outcomes = |path: &Path| -> ResultBox<Vec<serde_json::Value>> {
            let r: serde_json::Value = serde_json::from_slice(&fs::read(path)?)?;
            Ok(r["cases"]
                .as_array()
                .ok_or("missing cases")?
                .iter()
                .map(|c| serde_json::json!([c["id"], c["outcome"], c["result"]]))
                .collect())
        };
        if outcomes(&old.join("report.json"))? != outcomes(&report)? {
            return Err("replay outcomes differ, inspect both reports".into());
        }
        println!("Replay matched each case outcome and result.");
    }
    Ok(())
}

fn run_request(args: &[String]) -> ResultBox<()> {
    match args {
        [mode, ids, dir, batches @ ..] if mode == "rejudge" && !batches.is_empty() => {
            rejudge::run(ids, Path::new(dir), batches)
        }
        [mode, old, dir] if mode == "second-opinion" => {
            opinion::compare(Path::new(old), Path::new(dir))
        }
        [mode, ids, dir, opts @ ..] if mode == "run" => run_cli(ids, Path::new(dir), opts),
        _ => Err(concat!(
            "expected run IDS NEW_DIR [--threads N] [--replay DIR] [--step-input] [--normals] [--closest] [--drawings] [--interference] [--screw] [--sweep] [--sweep-path] [--cylinder] [--pilot-batch-drill] [--curvature] [--raw-profiles] ",
            "or second-opinion RECORDED_DIR NEW_DIR or rejudge IDS NEW_DIR BATCH..."
        )
        .into()),
    }
}

fn main() -> ResultBox<()> {
    let args = env::args().skip(1).collect::<Vec<_>>();
    match args.as_slice() {
        [mode] if mode == "series" => {
            use std::io::{Write, stdin, stdout};
            for line in stdin().lines() {
                let request: Vec<String> = serde_json::from_str(&line?)?;
                run_request(&request)?;
                println!("Selection complete.");
                stdout().flush()?;
            }
            Ok(())
        }
        [mode, path] if mode == "check-inputs" => {
            Ok(corpus::check_inputs(&cases()?, Path::new(path))?)
        }
        [mode, ids, path] if mode == "export" => {
            Ok(corpus::export(&selected_cases(ids)?, Path::new(path))?)
        }
        [mode, path] if mode == "export" => Ok(corpus::export(&cases()?, Path::new(path))?),
        [mode, ids, out, command @ ..] if mode == "judge" && !command.is_empty() => {
            judge(&selected_cases(ids)?, Path::new(out), 1, |_| {
                command.to_vec()
            })
        }
        _ => run_request(&args),
    }
}
