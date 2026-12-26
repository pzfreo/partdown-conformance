//! Diagnostic only. Minimize distance to the exported edge intervals, without
//! changing any geometry or the points passed to the Springcraft judge.
use quiddity::kernel::{geom::dist, read_step, sampling::edge_interval};
use std::{fs, io};

// With --reference, also report every edge within the Springcraft
// selection distance and every bounded face containing the second point.
fn main() {
    let reference = std::env::args().nth(1).as_deref() == Some("--reference");
    for line in io::stdin().lines() {
        let line = line.unwrap();
        let (path, p, q): (String, [f64; 3], Option<[f64; 3]>) = if reference {
            serde_json::from_str(&line).unwrap()
        } else {
            let (path, p) = serde_json::from_str(&line).unwrap();
            (path, p, None)
        };
        let part = read_step(&fs::read(path).unwrap()).expect("read stock");
        let estimate = |n: usize| {
            let mut best = f64::INFINITY;
            let mut hits = vec![];
            for (index, e) in part.edges.iter().enumerate() {
                let mut nearest = f64::INFINITY;
                let (a, b) = edge_interval(
                    &e.curve,
                    e.start,
                    e.end,
                    e.same_sense,
                    e.vertices.0 == e.vertices.1,
                );
                let f = |t: f64| dist(e.curve.value(a + (b - a) * t), p);
                nearest = nearest
                    .min(dist(e.start, p))
                    .min(dist(e.end, p))
                    .min(f(0.))
                    .min(f(1.));
                // Refine each sampled local minimum, including boundary cells.
                let step = 1. / n as f64;
                let samples: Vec<_> = (0..=n).map(|i| f(step * i as f64)).collect();
                for i in 0..=n {
                    if (i > 0 && samples[i] > samples[i - 1])
                        || (i < n && samples[i] > samples[i + 1])
                    {
                        continue;
                    }
                    let mut lo = i.saturating_sub(1) as f64 * step;
                    let mut hi = (i + 1).min(n) as f64 * step;
                    for _ in 0..64 {
                        let h = (hi - lo) / 3.;
                        if f(lo + h) < f(hi - h) {
                            hi -= h
                        } else {
                            lo += h
                        }
                    }
                    nearest = nearest.min(f((lo + hi) * 0.5));
                }
                if nearest <= 1e-6 {
                    hits.push(index);
                }
                best = best.min(nearest);
            }
            assert!(best.is_finite());
            (best, hits)
        };
        let (coarse, _) = estimate(64);
        let (fine, edges) = estimate(256);
        if reference {
            let q = q.unwrap();
            let mut faces = vec![];
            let mut incident = vec![];
            for (i, f) in part.faces.iter().enumerate() {
                let Some((u, v)) = f.surface.parameters(q, None) else {
                    continue;
                };
                let d = dist(f.surface.value(u, v), q);
                if d <= 1e-6 && part.domain(i).unwrap().contains(u, v) {
                    faces.push((i, d));
                    for &e in &edges {
                        if part.face_edges(i).contains(&e) {
                            incident.push((e, i));
                        }
                    }
                }
            }
            let valid = part.solids.len() == 1
                && part.solid_is_valid(0)
                && part.solid_is_geometrically_valid(0)
                && part.unresolved_faces().is_empty();
            println!(
                "{}",
                serde_json::json!({"gap":fine,"edges":edges,"faces":faces,"incident":incident,"valid":valid})
            );
        } else {
            println!("{} {}", coarse, fine);
        }
    }
}
