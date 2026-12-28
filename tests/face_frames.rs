//! Standalone PartUp #235 control. These cases do not enter the Springcraft score.
use quiddity::kernel::read_step;
use std::{env, f64::consts::PI, fs, path::PathBuf, process::Command, time::SystemTime};

#[test]
#[ignore = "requires a supplied PartUp executable"]
fn off_centre_face_frames() {
    let cli = env::var_os("PARTUP").expect("set PARTUP to the compiler executable");
    let stamp = SystemTime::now()
        .duration_since(SystemTime::UNIX_EPOCH)
        .unwrap()
        .as_nanos();
    let root = PathBuf::from("target").join(format!("face-frames-{stamp}"));
    fs::create_dir_all(&root).unwrap();

    // World point at local [10,15] and outward unit normal. Derive the expected
    // locations independently of both the sketch and the hole implementation.
    let faces = [
        ("top", [10., 15., 40.], [0., 0., 1.]),
        ("bottom", [10., -15., 0.], [0., 0., -1.]),
        ("right", [30., 10., 15.], [1., 0., 0.]),
        ("left", [-30., -10., 15.], [-1., 0., 0.]),
        ("front", [10., -25., 15.], [0., -1., 0.]),
        ("back", [-10., 25., 15.], [0., 1., 0.]),
    ];
    let mut failures = Vec::new();
    for version in [2, 3] {
        for (face, point, normal) in faces {
            let sketch =
                format!("sketch mark on body.{face} {{ disk = circle(d: 4, center: [10,15]) }}");
            for (kind, sign, edit) in [
                (
                    "hole",
                    -1.,
                    format!("bore = hole(body.{face}, at: [10,15], d: 4, depth: 4)"),
                ),
                (
                    "cut",
                    -1.,
                    format!("{sketch}\n  feature = cut(mark, depth: 4)"),
                ),
                ("add", 1., format!("{sketch}\n  feature = extrude(mark, 4)")),
            ] {
                let name = format!("v{version}-{face}-{kind}");
                let input = root.join(format!("{name}.part"));
                let step = input.with_extension("step");
                fs::write(&input, format!(
                    "partdown {version}\npart \"Check\" {{\n  sketch base on xy {{ outline = rect(60, 50) }}\n  body = extrude(base, 40)\n  {edit}\n}}\n"
                )).unwrap();
                let output = Command::new(&cli)
                    .arg("build")
                    .arg(&input)
                    .arg("-o")
                    .arg(&step)
                    .output()
                    .unwrap();
                if !output.status.success() {
                    failures.push(format!(
                        "{name}: {}",
                        String::from_utf8_lossy(&output.stderr)
                    ));
                    continue;
                }
                let bytes = fs::read(step).unwrap();
                let model = read_step(&bytes).expect("read exported STEP");
                let (volume, centre) = model.volume_centroid().expect("measure exported solid");
                let delta = volume - 120_000.;
                if (delta - sign * 16. * PI).abs() > 1e-7 || !delta.is_finite() {
                    failures.push(format!("{name}: unexpected signed volume change {delta}"));
                    continue;
                }
                // Subtract the original block's first moment to locate just
                // the material added or removed, even if its volume is correct.
                let actual =
                    [0, 1, 2].map(|i| (volume * centre[i] - 120_000. * [0., 0., 20.][i]) / delta);
                let expected = [0, 1, 2].map(|i| point[i] + sign * 2. * normal[i]);
                if !(0..3).all(|i| (actual[i] - expected[i]).abs() <= 1e-7) {
                    failures.push(format!(
                        "{name}: expected {expected:?}, measured {actual:?}"
                    ));
                }
            }
        }
    }
    assert!(
        failures.is_empty(),
        "Files in {}\n{}",
        root.display(),
        failures.join("\n")
    );
    fs::remove_dir_all(root).unwrap();
}
