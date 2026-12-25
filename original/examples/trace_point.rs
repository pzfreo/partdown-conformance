//! Inspect one point against each input STEP, independently of scoring.
use partdown_measure::quiddity::kernel::{classify::Classifier, read_step};
use std::{env, fs};

fn main() {
    let mut args = env::args().skip(1);
    let point = std::array::from_fn(|_| args.next().expect("point").parse::<f64>().unwrap());
    for path in args {
        let part = read_step(&fs::read(&path).expect("read STEP")).expect("import STEP");
        let classifier = Classifier::new(&part);
        println!("{path} {:?}", classifier.classify(point));
    }
}
