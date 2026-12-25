//! Non-scoring reader check for the original compiler issue fixtures.
use partdown_measure::quiddity::kernel::read_step;
use std::{env, f64::consts::PI, fs, path::PathBuf};

fn main() {
    let folder = PathBuf::from(env::args_os().nth(1).expect("STEP directory"));
    println!("issue,fixture,analytic_mm3,reader_mm3,valid");
    for (i, (name, want)) in [
        ("helical-sweep", 4.0*PI*PI),
        ("ellipse", 72.0*PI),
        ("spline-path", 240.0),
        ("feature-pair", 1920.0+128.0*PI+2.0*PI*(29.0/6.0-5.0*PI/4.0)),
        ("pocket-rim", 2880.0-100.0*PI+2.0*PI*(25.0/6.0-PI)),
        ("all-edges", 2696.0+136.0*PI/3.0),
        ("near", 2856.0+6.0*PI),
        ("side-wall", 2580.0+3.0*PI),
        ("horn", 64.0*PI*PI),
    ].iter().enumerate() {
        let part = read_step(&fs::read(folder.join(format!("{name}.step"))).unwrap()).unwrap();
        assert_eq!(part.solids.len(),1);
        let volume = part.solid_mass(0).map_or("unavailable".into(), |v| v.0.to_string());
        println!("{},{name},{want},{volume},{}",i+5,part.solid_is_geometrically_valid(0));
    }
}
