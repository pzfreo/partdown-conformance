//! Measure a shared boundary between adjacent loft patches, without
//! constructing or changing geometry. Diagnostic only, outside the judge.
use quiddity::kernel::{
    geom::{self, Surface},
    read_step,
};
use serde_json::json;
use sha2::{Digest, Sha256};
use std::{env, fs};

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut args = env::args().skip(1);
    let input = fs::read(args.next().ok_or("expected INPUT_PART OUTPUT_STEP")?)?;
    let bytes = fs::read(args.next().ok_or("missing STEP")?)?;
    let part = read_step(&bytes).expect("unreadable STEP");
    let hash = |data: &[u8]| {
        Sha256::digest(data)
            .iter()
            .map(|b| format!("{b:02x}"))
            .collect::<String>()
    };
    let mut joins = Vec::new();
    for (i, face) in part.faces.iter().enumerate() {
        if !matches!(face.surface, Surface::Freeform { .. }) {
            continue;
        }
        let edges = part.face_edges(i);
        for j in i + 1..part.faces.len() {
            if !matches!(part.faces[j].surface, Surface::Freeform { .. }) {
                continue;
            }
            for e in part.face_edges(j) {
                if !edges.contains(&e) {
                    continue;
                }
                let samples = &part.edges[e].samples;
                let mut best = None;
                for &p in samples.iter().skip(1).take(samples.len().saturating_sub(2)) {
                    let evaluate = |k: usize| {
                        let surface = &part.faces[k].surface;
                        let (u, v) = surface.parameters(p, None)?;
                        let gap = geom::dist(surface.value(u, v), p);
                        if gap > 1e-7 {
                            return None;
                        }
                        Some((part.face_normal(k, u, v)?, gap))
                    };
                    if let (Some((a, da)), Some((b, db))) = (evaluate(i), evaluate(j)) {
                        let change = geom::dist(a, b);
                        if best.as_ref().is_none_or(|(max, _)| change > *max) {
                            best = Some((
                                change,
                                json!({"faces":[i,j],"edge":e,"point":p,
                                "distance":[da,db],"normals":[a,b]}),
                            ));
                        }
                    }
                }
                if let Some((_, witness)) = best {
                    joins.push(witness);
                }
            }
        }
    }
    let evidence = json!({"part_sha256":hash(&input),"step_sha256":hash(&bytes),"joins":joins});
    println!("{}", serde_json::to_string_pretty(&evidence)?);
    Ok(())
}
