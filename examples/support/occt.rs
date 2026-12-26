use std::{
    env,
    io::Write,
    path::Path,
    process::{Command, Stdio},
};
pub fn classify(path: &Path, points: &[[f64; 3]]) -> (String, Vec<i8>) {
    let mut child = Command::new(
        env::current_exe()
            .unwrap()
            .parent()
            .unwrap()
            .parent()
            .unwrap()
            .join("occt-measure"),
    )
    .stdin(Stdio::piped())
    .stdout(Stdio::piped())
    .spawn()
    .unwrap();
    let mut pipe = child.stdin.take().unwrap();
    write!(pipe, "{}\nclassify 1e-7 {}", path.display(), points.len()).unwrap();
    for [x, y, z] in points {
        write!(pipe, " {x} {y} {z}").unwrap();
    }
    writeln!(pipe).unwrap();
    drop(pipe);
    let out = child.wait_with_output().unwrap();
    assert!(out.status.success());
    let mut lines = std::str::from_utf8(&out.stdout).unwrap().lines();
    let version = lines.next().unwrap();
    let states: Vec<i8> = serde_json::from_str(lines.next().unwrap()).unwrap();
    assert_eq!(states.len(), points.len());
    (version.to_owned(), states)
}
