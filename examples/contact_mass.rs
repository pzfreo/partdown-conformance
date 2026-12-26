//! Independent Quiddity checks on the actual stock built before a blend.
use sha2::{Digest, Sha256};
use std::{env, fs, path::Path};
fn main() {
    println!("id,sha256,solids,volume,area,x,y,z");
    for run in env::args().skip(1) {
        let root = Path::new(&run);
        let sessions = fs::read_dir(root.join("session-1"))
            .unwrap()
            .collect::<Result<Vec<_>, _>>()
            .unwrap();
        assert_eq!(sessions.len(), 1);
        for (i, id) in fs::read_to_string(root.join("order.ids"))
            .unwrap()
            .lines()
            .enumerate()
        {
            if !id.starts_with("blend-") {
                continue;
            }
            let file = sessions[0].path().join(format!("{i:05}/0001/output.step"));
            let bytes = fs::read(file).unwrap();
            let part = quiddity::kernel::read_step(&bytes).unwrap();
            assert!(part.unresolved_faces().is_empty());
            let mut area = 0.;
            for i in 0..part.solids.len() {
                assert!(part.solid_is_valid(i) && part.solid_is_geometrically_valid(i));
                area += part.solid_mass(i).unwrap().1;
            }
            let (volume, [x, y, z]) = part.volume_centroid().unwrap();
            println!(
                "{id},{},{},{volume},{area},{x},{y},{z}",
                Sha256::digest(&bytes)
                    .iter()
                    .map(|b| format!("{b:02x}"))
                    .collect::<String>(),
                part.solids.len()
            );
        }
    }
}
