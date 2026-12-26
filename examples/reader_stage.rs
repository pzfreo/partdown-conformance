//! Isolate one measurement on an already exported STEP file. Never scores a case.
use brep_conformance::run::TOLERANCE;
use brep_protocol::Refusal;
use serde_json::{Value, json};
use std::{
    env, fs,
    io::{BufRead, BufReader, Write},
    process::{self, Command, Stdio},
    sync::mpsc,
    thread,
    time::{Duration, Instant},
};
type Point = [f64; 3];
type Matrix = [Point; 3];
type R<T> = Result<T, Refusal>;
#[allow(dead_code)]
#[path = "../worker/measure.rs"]
mod measure;
#[allow(dead_code)]
#[path = "../worker/occt.rs"]
mod occt;

// Separate budgets for the loader and the requested measurement.
// A timeout ends this probe. OCCT also exits on parent death on Linux.
fn timed<T>(stage: &str, action: impl FnOnce() -> T) -> T {
    let (done, rx) = mpsc::channel();
    let label = stage.to_string();
    let watch = thread::spawn(move || {
        if rx.recv_timeout(Duration::from_secs(60)) == Err(mpsc::RecvTimeoutError::Timeout) {
            println!("{}", json!({"stage":label,"timeout_seconds":60}));
            process::exit(124);
        }
    });
    let start = Instant::now();
    let result = action();
    let ms = start.elapsed().as_millis();
    done.send(()).unwrap();
    watch.join().unwrap();
    println!("{}", json!({"stage":stage,"ms":ms}));
    result
}
fn main() {
    let args: Vec<_> = env::args().skip(1).collect();
    let [reader, op, path] = args.as_slice() else {
        panic!("expected READER OP STEP")
    };
    assert!(matches!(op.as_str(), "check" | "mass"));
    let result = match reader.as_str() {
        "quiddity" => {
            let bytes = fs::read(path).unwrap();
            let export = timed("load", || measure::Export::parse(bytes));
            timed(op, || {
                if op == "mass" {
                    json!(export.mass().ok())
                } else {
                    json!(export.issues())
                }
            })
        }
        "occt" => {
            let mut child = Command::new("target/release/occt-measure")
                .stdin(Stdio::piped())
                .stdout(Stdio::piped())
                .spawn()
                .unwrap();
            let mut lines = BufReader::new(child.stdout.take().unwrap()).lines();
            assert_eq!(lines.next().unwrap().unwrap(), "OCCT 7.8.1");
            let mut query = |q: &str| -> Value {
                writeln!(child.stdin.as_mut().unwrap(), "{path}\n{q}").unwrap();
                serde_json::from_str(&lines.next().unwrap().unwrap()).unwrap()
            };
            assert_eq!(timed("load", || query("load_trace")), true);
            let mut data = timed(op, || query(op));
            assert!(child.wait().unwrap().success());
            if op == "mass" && !data.is_null() {
                data = json!([data[0], data[1]]);
            }
            data
        }
        _ => panic!(),
    };
    println!("{}", json!({"result":result}));
}
