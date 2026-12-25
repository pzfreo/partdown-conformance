//! Non-scoring rigid-frame check on five exports of the same elliptical turn.
use partdown_measure::quiddity::kernel::read_step;
use std::{env, fs};

fn main() {
    for path in env::args().skip(1) {
        let part = read_step(&fs::read(&path).expect("read file")).expect("read STEP");
        assert_eq!(part.solids.len(), 1);
        assert!(part.unresolved_faces().is_empty());
        assert!(part.solid_is_geometrically_valid(0));
        let faces = &part.solids[0].faces;
        println!("shell {:?}, refused {}", part.shell_mass(faces), part.solid_volume_refused(0));
        for &face in faces {
            println!(
                "face {face} {:?} integration refused {} net {:?}",
                part.face_mass(face),
                part.integration_refused(face),
                part.net_refusal(face)
            );
        }
        println!("{path} mass {:?}", part.solid_mass(0));
    }
}
