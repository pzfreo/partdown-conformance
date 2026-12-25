//! Read-only diagnostic for a PartUp export. No judge verdict is assigned.
use quiddity::kernel::read_step;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    for path in std::env::args().skip(1) {
        let part = read_step(&std::fs::read(&path)?).expect("unreadable STEP");
        println!("volume centroid {:?}", part.volume_centroid());
        println!("{path} unresolved {:?}", part.unresolved_faces());
        for (i, solid) in part.solids.iter().enumerate() {
            println!(
                "solid {i} valid {} geometric {} mass {:?} volume refused {} bad faces {:?}",
                part.solid_is_valid(i),
                part.solid_is_geometrically_valid(i),
                part.solid_mass(i),
                part.solid_volume_refused(i),
                part.bad_faces(i)
            );
            for &face in &solid.faces {
                if part.face_mass(face).is_none() {
                    for boundary in &part.faces[face].loops {
                        for &(edge, forward) in &boundary.edges {
                            let e = &part.edges[edge];
                            let p = if forward { e.start } else { e.end };
                            println!("    edge {edge} from {p:?}");
                        }
                    }
                }
                println!(
                    "  face {face} mass {:?} integration refused {} source {:?}",
                    part.face_mass(face),
                    part.integration_refused(face),
                    part.face_source(face)
                );
            }
        }
    }
    Ok(())
}
