//! Report individual trimmed STEP hits. This is a read-only diagnostic.
use partdown_measure::quiddity::kernel::{classify::Classifier, read_step};
use std::{env, fs};

fn main() {
    let mut args = env::args().skip(1);
    let mut triple = || std::array::from_fn(|_| {
        args.next().expect("origin and direction").parse::<f64>().unwrap()
    });
    let origin = triple();
    let direction = triple();
    for path in args {
        let part = read_step(&fs::read(&path).expect("read STEP")).expect("import STEP");
        let classifier = Classifier::new(&part);
        print!("{path}");
        match classifier.rays().trimmed_hits(origin, direction, f64::INFINITY) {
            Some(hits) => {
                for h in hits {
                    print!(" {}@{}", h.face, h.t);
                }
            }
            None => print!(" unavailable"),
        }
        println!();
    }
}
