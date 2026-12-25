// Emit only constructor data and operation parameters from the public inputs.
use brep_conformance::generate::{cases, Act, Step};

fn main() {
    for c in cases(1) {
        if !matches!(c.family, "chamfer-pipe-tee-junction" | "chamfer-surface-pair-matrix"
                    | "chamfer-analytic-pairs-ring-ring" | "chamfer-analytic-pairs-off-axis") {
            continue;
        }
        for step in c.exact.chain.unwrap() {
            if let Step::Act(f) = step {
                if matches!(f.act, Act::ChamferTwo) {
                    println!("{} ChamferTwo {} {:?} {:?} {}", c.id, f.size, f.radii,
                             f.points, c.a.to_json());
                }
            }
        }
    }
}
