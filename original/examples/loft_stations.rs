//! Extract only circular station input data from the seed-one generator.
use brep_conformance::generate;
use serde_json::json;

fn main() {
    for c in generate::cases(1) {
        if c.family != "lofts-smooth" {
            continue;
        }
        let l = c.exact.loft.unwrap();
        let stations: Vec<_> = l.profiles.iter().map(|p| p.to_json()).collect();
        println!("{} {}", c.id, json!({"heights":l.heights, "profiles":stations}));
    }
}
