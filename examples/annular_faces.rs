//! Audit on-disk STEP trims without building, changing or scoring a model.
#[path = "../worker/annulus.rs"]
mod annulus;
use quiddity::kernel::read_step;
use sha2::{Digest, Sha256};
fn main() {
    println!(
        "sha256,face,topology_ok,flagged,outer,inner,center_distance,polygon_crossings,verified_solid"
    );
    for path in std::env::args().skip(1) {
        let bytes = std::fs::read(path).unwrap();
        let hash: String = Sha256::digest(&bytes)
            .iter()
            .map(|v| format!("{v:02x}"))
            .collect();
        let p = read_step(&bytes).unwrap();
        assert_eq!(p.solids.len(), 1);
        for &i in &p.solids[0].faces {
            if let Some(e) = annulus::inspect(&p, i) {
                println!(
                    "{hash},{i},{},{},{},{},{},{},{}",
                    p.solid_is_valid(0),
                    p.bad_faces(0).contains(&i),
                    e.radii[0],
                    e.radii[1],
                    e.offset,
                    e.crossings,
                    annulus::valid(&p, 0)
                );
            }
        }
    }
}
