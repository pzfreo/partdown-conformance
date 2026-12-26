//! Nine unscored Partdown 2 controls. Use a fresh directory for each run.
use quiddity::kernel::{geom::Curve, read_step};
use std::{env, f64::consts::PI, fs, path::PathBuf, process::Command};

fn close(a: f64, b: f64) -> bool {
    (a - b).abs() <= 1e-7 * b.abs().max(1.)
}

fn main() {
    let cli = env::var_os("PARTUP").expect("set PARTUP");
    let dir = PathBuf::from(env::args_os().nth(1).expect("new output directory"));
    fs::create_dir(&dir).unwrap();
    let mut failures = 0;
    for name in [
        "import-keep",
        "import-remove",
        "apex-keep",
        "apex-offset",
        "apex-remove",
        "turn-keep",
        "turn-major",
        "turn-remove",
        "ring",
    ] {
        let out = dir.join(format!("{name}.step"));
        let build = Command::new(&cli)
            .arg("build")
            .arg(format!("pilots/v027/phoenix/{name}.part"))
            .arg("-o")
            .arg(&out)
            .output()
            .unwrap();
        if !build.status.success() {
            println!(
                "{name} rejected {}",
                String::from_utf8_lossy(&build.stderr).trim()
            );
            failures += 1;
            continue;
        }
        let p = read_step(&fs::read(out).unwrap()).unwrap();
        assert!(
            p.solids.len() == 1
                && p.solid_is_valid(0)
                && p.solid_is_geometrically_valid(0)
                && p.unresolved_faces().is_empty(),
            "{name}"
        );
        let (volume, c) = p.volume_centroid().unwrap();
        let (v, center) = match name {
            "import-keep" => (144., [0., 0., 1.5]),
            "import-remove" => (216., [0., 0., 1.5]),
            "apex-keep" => (89.6, [0., 0., 25. / 7.]),
            "apex-offset" => (89.6, [10. / 7., 5. / 7., 25. / 7.]),
            "apex-remove" => (678.4, [0., 0., 2752. / 678.4]),
            "ring" => {
                // Internal gear conventions. Do not infer the flank fitting algorithm.
                let pitch = 36. * 0.8 / 2.;
                let mut counts = [0; 3];
                for edge in &p.edges {
                    if edge.start[2].abs() > 1e-7 || edge.end[2].abs() > 1e-7 {
                        continue;
                    }
                    let Curve::Circle { radius, frame } = &edge.curve else {
                        panic!("noncircular rim")
                    };
                    if frame.origin[0].hypot(frame.origin[1]) < 1e-7 {
                        if close(*radius, pitch - 0.8) {
                            counts[0] += 1
                        } else if close(*radius, pitch + 1.25 * 0.8) {
                            counts[1] += 1
                        } else {
                            assert!(close(*radius, 20.))
                        }
                    } else {
                        counts[2] += 1
                    }
                }
                // Split arcs are legal. Four arcs per flank is an observation, not a rule.
                assert!(counts[0] >= 36 && counts[1] >= 36 && counts[2] >= 72);
                assert!(
                    volume > 3. * PI * (400. - 15.4 * 15.4)
                        && volume < 3. * PI * (400. - 13.6 * 13.6)
                );
                assert!(c.into_iter().zip([0., 0., 1.5]).all(|(x, y)| close(x, y)));
                println!("ring section controls passed {counts:?}");
                continue;
            }
            _ => {
                let theta = if name == "turn-major" {
                    7. * PI / 6.
                } else {
                    PI / 2.
                };
                let kept = 42. * theta;
                let (v, sign) = if name == "turn-remove" {
                    (100. * PI - kept, -1.)
                } else {
                    (kept, 1.)
                };
                let m = sign * 4. * (125. - 8.) / 3.;
                (v, [0., m * theta.sin() / v, m * (1. - theta.cos()) / v])
            }
        };
        assert!(
            close(volume, v) && c.into_iter().zip(center).all(|(x, y)| close(x, y)),
            "{name} {volume} {c:?}"
        );
        println!("{name} checked {volume:.10} {c:.10?}");
    }
    if failures > 0 {
        eprintln!("{failures} compiler rejections");
        std::process::exit(1);
    }
}
