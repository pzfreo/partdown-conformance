//! Diagnostic for the isolated round 3 and 22 spindles. Never participates in scoring.
use partdown_measure::quiddity::kernel::{
    classify::{Classifier, State},
    read_step,
};
use std::{env, fs};

fn main() {
    let file = env::args().nth(1).expect("supply the initial spindle STEP");
    let part = read_step(&fs::read(file).expect("read STEP")).expect("parse spindle");
    let reader = Classifier::new(&part);
    let (major, tube) = match env::args().nth(2).as_deref() {
        // The starting tube radius and outward translation come from the input.
        None | Some("round3") => (3.2105578371652257, 1.3985792714543483 + 3.3674811280740315),
        Some("round22") => {
            // From the two axis intercepts ±h and the equatorial radius b
            // of the authored arc, r+M=b and (r-M)b=h².
            let h = 4.624256345686292;
            let b = 10.028025425583682;
            ((b - h * h / b) / 2.0, (b + h * h / b) / 2.0)
        }
        _ => panic!("select round3 or round22"),
    };
    let b = major + tube;
    let bounds = ([-b, -b, -tube], [b, b, tube]);
    // A radial ray from the centre must exit only at major + tube.
    // The second algebraic root tube - major is on the excluded inner sheet.
    let trace = |p: [f64; 3], d: [f64; 3]| {
        let Some(hits) = reader.rays().clean_hits(p, d, 5.0 * b) else {
            println!("ambiguous ray from {p:?} along {d:?}");
            return;
        };
        for hit in hits {
            let [x, y, z] = std::array::from_fn(|i| p[i] + hit.t * d[i]);
            let rho = x.hypot(y);
            let outer = (rho - major).hypot(z) - tube;
            let inner = (rho + major).hypot(z) - tube;
            println!("hit t={} outer={outer} inner={inner}", hit.t);
        }
    };
    trace([0.0; 3], [0.0, 1.0, 0.0]);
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
            // First two directions in the locked classifier vote.
            if count == 0 {
                for d in [[0.5773, 0.6123, 0.5401], [-0.4364, 0.8018, 0.4082]] {
                    trace(p, partdown_measure::quiddity::kernel::geom::unit(d).unwrap());
                }
            }
            count += 1;
        }
    }
    println!("{count} discrepancies");
}
