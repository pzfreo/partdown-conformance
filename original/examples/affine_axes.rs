//! Offline test for a possible reduction to a surface of revolution.
use brep_conformance::generate;

type V = [f64; 3];

fn dot(x: V, y: V) -> f64 {
    x.into_iter().zip(y).map(|(a, b)| a*b).sum()
}

fn main() {
    for c in generate::cases(1) {
        if !matches!(c.family, "stretches" | "transform-limits") {
            continue;
        }
        let p = c.a.to_json();
        let matrix: [V; 3] = c.matrix.unwrap().map(|[x, y, z, _]|[x, y, z]);
        let [x, y, z] = matrix;
        if c.family == "transform-limits" && ((dot(x, x)/dot(y, y)).sqrt()-1.).abs() < 1e-8 {
            continue
        }
        if p["kind"] == "torus" {
            let image = |key: &str| {
                let v: V = serde_json::from_value(p["frame"][key].clone()).unwrap();
                matrix.map(|row| dot(row, v))
            };
            let (u, v) = (image("x"), image("y"));
            let gap = (dot(u, u)-dot(v, v)).hypot(2.0 * dot(u, v));
            println!("{} torus {gap:.12e}", c.id);
        } else if p["kind"] == "sphere" {
            // The generator permits one shear. Permute its two columns first.
            let mut cols: [V; 3] = std::array::from_fn(|i| [x[i], y[i], z[i]]);
            if dot(cols[0], cols[2]).abs() > 1e-11 { cols.swap(1, 2); }
            if dot(cols[1], cols[2]).abs() > 1e-11 { cols.swap(0, 2); }
            let [u, v, w] = cols;
            assert!(dot(u, w).abs()+dot(v, w).abs() < 1e-10);
            let trace = dot(u, u)+dot(v, v);
            let delta = (dot(u, u)-dot(v, v)).hypot(2.0 * dot(u, v));
            let mut radii = [((trace-delta)/2.).sqrt(), ((trace+delta)/2.).sqrt(), dot(w, w).sqrt()];
            radii.sort_by(f64::total_cmp);
            let gap = (radii[1]-radii[0]).min(radii[2]-radii[1]);
            println!("{} sphere {gap:.12e}", c.id);
        }
    }
}
