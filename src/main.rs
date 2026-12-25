mod corpus;
mod partdown;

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

// The judge speaks directly to a protocol-capable PartUp. The ordinary
// build CLI cannot implement the protocol's measurement interface.
fn judge(ids: &str, out: &str, command: &[String]) -> Result<(), Box<dyn std::error::Error>> {
    let selected = selection(ids)?;
    if Path::new(out).exists() {
        return Err("report already exists".into());
    }
    let mut all = cases()?;
    all.retain(|c| selected.contains(&c.id));
    if selected.len() != all.len() {
        return Err("unknown case ID".into());
    }
    let limit = Duration::from_secs(60);
    let result = run::run(
        || Remote::new(command.to_vec(), limit),
        &all,
        1,
        None,
        &run::Exports::default(),
        Some(limit),
    )?;
    serde_json::to_writer(fs::File::create_new(out)?, &result)?;
    Ok(())
}

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let args = env::args().skip(1).collect::<Vec<_>>();
    match args.as_slice() {
        [mode,path] if mode=="export" => corpus::export(&cases()?,Path::new(path))?,
        [mode,ids,out,command @ ..] if mode=="judge" && !command.is_empty() => judge(ids,out,command)?,
        _=>return Err("usage: partdown-corpus export NEW_FOLDER | judge ID_FILE NEW_RESULT PARTUP_PROTOCOL_BINARY [ARGS...]".into()),
    }
    Ok(())
}
