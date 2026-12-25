//! PartUp CLI adapter. All compiler diagnostic interpretation stays here.
use serde_json::{Value, json};
use std::{env, fs, path::Path, process::Command};

fn empty(file: &Path, message: &str) -> bool {
    let name = file.file_stem().unwrap_or_default().to_string_lossy();
    let op = name.split_once('-').map(|(_, op)| op);
    if !matches!(op, Some("difference" | "intersection" | "half")) {
        return false;
    }
    let Ok(source) = fs::read_to_string(file) else {
        return false;
    };
    let Some((body, rhs)) = source
        .lines()
        .rev()
        .nth(1)
        .and_then(|line| line.trim().split_once(" = "))
    else {
        return false;
    };
    rhs.starts_with("cut(") && message == format!("kernel: {body}: boolean removed all material")
}

fn build(cli: &str, file: &Path, step: &Path) -> std::io::Result<Value> {
    if step.exists() {
        return Ok(json!({"crash":"output already exists"}));
    }
    let out = Command::new(cli)
        .arg("build")
        .arg(file)
        .arg("-o")
        .arg(step)
        .output()?;
    if out.status.success() && step.is_file() {
        return Ok(json!({"step":true}));
    }
    let error = String::from_utf8_lossy(&out.stderr)
        .replace(file.to_string_lossy().as_ref(), "input.part")
        .chars()
        .take(400)
        .collect::<String>();
    if out.status.code() == Some(1)
        && !step.exists()
        && let Some((_, msg)) = error.split_once("input.part:")
    {
        if empty(file, msg.trim()) {
            return Ok(json!({"empty":true}));
        }
        return Ok(json!({"refused":error}));
    }
    Ok(json!({"crash":format!("{}: {error}",out.status)}))
}

fn main() {
    let cli = env::var("PARTUP").unwrap_or_else(|_| "partup".into());
    let args: Vec<_> = env::args_os().skip(1).collect();
    if args.len() == 1 && args[0] == "--version" {
        let status = Command::new(cli)
            .arg("--version")
            .status()
            .expect("compiler version");
        std::process::exit(status.code().unwrap_or(1));
    }
    let [file, step] = args.as_slice() else {
        panic!("usage: partup-driver FILE.part OUT.step")
    };
    println!(
        "{}",
        build(&cli, Path::new(file), Path::new(step))
            .unwrap_or_else(|e| json!({"crash":e.to_string()}))
    );
}
