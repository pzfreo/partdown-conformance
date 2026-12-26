//! Check both winds on the actual insert STEP files. No modelling or judge calls.
use quiddity::kernel::{geom::dist, read_step};
use sha2::{Digest, Sha256};
use std::{
    env,
    f64::consts::{PI, TAU},
    fs,
    path::PathBuf,
};

fn main() {
    let root = PathBuf::from(env::args().nth(1).expect("recording directory"));
    let mut sessions = fs::read_dir(root.join("session-1")).unwrap();
    let session = sessions.next().unwrap().unwrap().path();
    assert!(sessions.next().is_none());
    let order = fs::read_to_string(root.join("order.ids")).unwrap();
    println!("id,call,sha256,band,twist_rad,vertices,max_error_mm,opposite_hand_max_error_mm");
    for (i, id) in order.lines().enumerate() {
        // Springcraft fasteners.rs, insert_dims and heat_set_insert.
        let (length, root_radius, peak) = if id.starts_with("part-insert-m3-") {
            (5.7, 2.05, 2.3)
        } else if id.starts_with("part-insert-m5-") {
            (9.5, 3.2, 3.5)
        } else {
            continue;
        };
        let u = length / 5.7;
        for (band, start, end, sign, tool) in
            [("lower", 1., 2.55, 1., 2), ("upper", 3.15, 5.1, -1., 4)]
        {
            let angle = sign * (end - start) * u * (PI / 6.).tan() / root_radius;
            for call in [tool, tool + 1, 13] {
                let file = session.join(format!("{i:05}/{call:04}/output.step"));
                let bytes = fs::read(file).unwrap();
                let part = read_step(&bytes).unwrap();
                let vertices = part
                    .edges
                    .iter()
                    .flat_map(|e| [e.start, e.end])
                    .collect::<Vec<_>>();
                // Each tooth tip has two outside corners at 5/8 and 7/8 of a tooth pitch.
                let error = |twist: f64| {
                    let mut worst = 0f64;
                    for tooth in 0..18 {
                        for offset in [0.625, 0.875] {
                            let phi = (tooth as f64 + offset) * TAU / 18. + twist;
                            let expected = [peak * phi.cos(), peak * phi.sin(), end * u];
                            let gap = vertices
                                .iter()
                                .map(|&v| dist(v, expected))
                                .fold(f64::INFINITY, f64::min);
                            worst = worst.max(gap);
                        }
                    }
                    worst
                };
                let correct = error(angle);
                let reversed = error(-angle);
                let digest: String = Sha256::digest(&bytes)
                    .iter()
                    .map(|b| format!("{b:02x}"))
                    .collect();
                println!("{id},{call:04},{digest},{band},{angle},36,{correct},{reversed}");
                assert!(correct <= 1e-7 && reversed > 1e-7);
            }
        }
    }
}
