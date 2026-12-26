use quiddity::kernel::{classify::Classifier, read_step};
use std::{env, fs, io};
fn main() {
    let part = read_step(&fs::read(env::args().nth(1).unwrap()).unwrap()).unwrap();
    let reader = Classifier::new(&part);
    for line in io::stdin().lines() {
        let p: Vec<f64> = line
            .unwrap()
            .split_whitespace()
            .map(|x| x.parse().unwrap())
            .collect();
        println!("{:?}", reader.classify([p[0], p[1], p[2]]));
    }
}
