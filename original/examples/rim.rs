//! Non-scoring check of the native reader on round 39's first cylinder end.
use partdown_measure::quiddity::kernel::{
    classify::{Classifier, State},
    read_step,
};
use std::{env, fs};

fn main() {
    let file = env::args().nth(1).expect("supply 6d7dd2370451c697 fillet STEP");
    let part = read_step(&fs::read(file).expect("read STEP")).expect("parse cylinder end");
    let reader = Classifier::new(&part);
    // Stock radius and height, and the radius of the retained top face.
    let (radius, height, flat) = (4.431418427283135, 11.045789756688157, 0.00044314184272842283);
    let tube = radius - flat;
    let base = height - tube;
    let z = base + tube / 2.0;
    let half = tube * 3.0f64.sqrt() / 2.0;
    println!("At z={z}, expected exit {}, excluded sheet {}", flat + half, half - flat);
    let ray = reader.rays().clean_hits([0.0, 0.0, z], [0.6, 0.8, 0.0], 2.0 * radius);
    println!("radial hits {:?}", ray.map(|hits| hits.iter().map(|hit| hit.t).collect::<Vec<_>>()));
    let bounds = ([-radius, -radius, 0.0], [radius, radius, height]);
    let mut counts = [0; 2];
    for p in brep_conformance::oracle::samples(bounds, 4096) {
        // Exact membership within this z range is distance to the axial core
        // capped by a flat disk, with only the positive radial excess counted.
        let excess = (p[0].hypot(p[1]) - flat).max(0.0);
        let residual = excess.hypot((p[2] - base).max(0.0)) - tube;
        let bucket = match reader.classify(p) {
            State::In if residual < 0.0 => continue,
            State::Out if residual > 0.0 => continue,
            State::In | State::Out | State::On => 0,
            _ => 1,
        };
        if counts[bucket] == 0 {
            println!("bucket {bucket}: {p:?}, radial residual {residual}");
        }
        counts[bucket] += 1;
    }
    println!("disagree {}, ambiguous {}", counts[0], counts[1]);
}
