//! Cross-check spherical measurement misses without supplying a judge response.
use quiddity::kernel::{
    geom::{Surface, dot, sub},
    hlr, read_step,
};
use std::{env, fs};
fn main() {
    let dir = std::path::PathBuf::from(env::args_os().nth(1).expect("pilot output"));
    let session = fs::read_dir(dir.join("session-1"))
        .unwrap()
        .next()
        .unwrap()
        .unwrap()
        .path();
    let cases = brep_conformance::generate::cases(1);
    for (index, id) in fs::read_to_string(dir.join("order.ids"))
        .unwrap()
        .lines()
        .enumerate()
    {
        if !id.starts_with("sections-near-a-crest-")
            && !matches!(
                id,
                "sections-ffb87920189c0f02" | "displays-0632df1ce6ed8959"
            )
        {
            continue;
        }
        let case = cases.iter().find(|c| c.id == id).unwrap();
        let bytes = fs::read(session.join(format!("{index:05}/0001/output.step"))).unwrap();
        let p = read_step(&bytes).unwrap();
        assert_eq!((p.solids.len(), p.faces.len()), (1, 1));
        assert!(p.solid_is_valid(0) && p.solid_is_geometrically_valid(0));
        let Surface::Sphere { frame, radius } = &p.faces[0].surface else {
            panic!("expected a sphere")
        };
        let (v, a) = p.solid_mass(0).unwrap();
        let full = 4. * std::f64::consts::PI * radius * radius;
        assert!((a - full).abs() < 1e-7 && (v - full * radius / 3.).abs() < 1e-7);
        println!("{id} radius {radius} area {a} volume {v}");
        if let Some(s) = &case.exact.section {
            let plane = hlr::Plane::new(s.origin, s.normal).unwrap();
            let h = dot(sub(frame.origin, s.origin), plane.normal).abs();
            let r = (radius * radius - h * h).sqrt();
            assert!(h < *radius && (std::f64::consts::TAU * r - s.length).abs() < 1e-7);
            println!(
                "plane distance {h} circle radius {r} returned pieces {}",
                hlr::section(&p, &plane).unwrap().len()
            );
        } else {
            let m = p.mesh(0.01, 0.15).remove(0).unwrap();
            println!("triangles {} converged {}", m.triangles.len(), m.converged);
        }
    }
}
