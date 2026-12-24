//! Diagnostic for the isolated round 3 spindle. Never participates in scoring.
use partdown_measure::quiddity::kernel::{
    classify::{Classifier, State},
    read_step,
};
use std::{env, fs};

fn main() {
    let file = env::args().nth(1).expect("supply the initial spindle STEP");
    let part = read_step(&fs::read(file).expect("read STEP")).expect("parse spindle");
    let reader = Classifier::new(&part);
    // The starting tube radius and the outward translation come from the input.
    let major = 3.2105578371652257_f64;
    let tube = 1.3985792714543483_f64 + 3.3674811280740315;
    let b = major + tube;
    let bounds = ([-b, -b, -tube], [b, b, tube]);
    let mut count = 0;
    for p in brep_conformance::oracle::samples(bounds, 4096) {
        // Nearest point on the generating circle has the same polar angle.
        let residual = (p[0].hypot(p[1]) - major).hypot(p[2]) - tube;
        let state = match reader.classify(p) {
            State::In => "inside",
            State::Out => "outside",
            State::On => "boundary",
            _ => "ambiguous",
        };
        let expected = if residual < 0.0 { "inside" } else { "outside" };
        if state != expected {
            println!("{p:?} residual {residual} mm, expected {expected}, read {state}");
            count += 1;
        }
    }
    println!("{count} discrepancies");
}
