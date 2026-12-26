//! Recheck the recorded B26 ray on one unmodified PartUp union STEP.
use quiddity::kernel::{classify::Classifier, read_step};
use sha2::{Digest, Sha256};
use std::{
    env, fs,
    io::Write,
    process::{Command, Stdio},
};

fn main() {
    let path = env::args().nth(1).expect("union STEP path");
    let bytes = fs::read(&path).unwrap();
    let origin = [-9.238782206049514, -26.37047344658316, -24.98086935840155];
    let direction = [0.2994524206366138, 0.7116063780905106, 0.635566369811822];
    println!(
        "SHA256 {}",
        Sha256::digest(&bytes)
            .iter()
            .map(|x| format!("{x:02x}"))
            .collect::<String>()
    );
    let part = read_step(&bytes).unwrap();
    let q = Classifier::new(&part)
        .rays()
        .trimmed_hits(origin, direction, f64::INFINITY)
        .unwrap()
        .into_iter()
        .map(|h| h.t)
        .collect::<Vec<_>>();
    println!("Quiddity 0.7.3 {q:?}");
    let mut reader = Command::new("target/release/occt-measure")
        .stdin(Stdio::piped())
        .spawn()
        .unwrap();
    let mut input = reader.stdin.take().unwrap();
    writeln!(
        input,
        "{path}\nhits {} 1 {}",
        brep_conformance::run::TOLERANCE,
        origin
            .into_iter()
            .chain(direction)
            .map(|v| v.to_string())
            .collect::<Vec<_>>()
            .join(" ")
    )
    .unwrap();
    drop(input);
    assert!(reader.wait().unwrap().success());
    assert_eq!(bytes, fs::read(path).unwrap());
}
