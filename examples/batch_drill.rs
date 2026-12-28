//! Provisional one-call encoding for equal finite cylindrical tools only.
//! No official credit until its solid-input requirement has been reviewed.
use brep_conformance::{
    generate,
    model::{Op, Primitive, Shape},
};
use partdown_corpus::partdown::Document;
use quiddity::kernel::read_step;
use sha2::{Digest, Sha256};
use std::{env, fs, path::Path};

fn source(target: &Primitive, tools: &[Primitive]) -> String {
    let mut doc = Document::default();
    doc.shape(&Shape::Prim(target.clone()), true).unwrap();
    assert_eq!(doc.alternatives, ["box -> extrude"]);
    doc.batch_drill(tools).unwrap();
    doc.finish()
}
fn main() {
    let args: Vec<_> = env::args().collect();
    let dir = Path::new(&args[2]);
    let ids = fs::read_to_string(&args[1]).unwrap();
    let holds = include_str!("../evidence/holds/lead-overlap.csv");
    let cases = generate::cases(1);
    if args.len() > 3 {
        println!("id,tools,expected_volume,expected_area,step_sha256,solids,valid,volume,area");
    }
    for id in ids.lines() {
        assert!(!holds.contains(id));
        let c = cases.iter().find(|c| c.id == id).unwrap();
        let m = c.exact.many.as_ref().unwrap();
        let text = source(m.target.as_ref().unwrap(), &m.tools);
        let file = dir.join(format!("{id}.part"));
        let Some(out) = args.get(3) else {
            fs::write(file, text).unwrap();
            // The judge's separate ordered request is diagnostic only.
            let mut each = Document::default();
            each.shape(&Shape::Prim(m.target.clone().unwrap()), true)
                .unwrap();
            for tool in &m.tools {
                each.combine(Op::Difference, &Shape::Prim(tool.clone()), false)
                    .unwrap();
            }
            let ordered = dir.join("each");
            fs::create_dir_all(&ordered).unwrap();
            for (name, text) in each.bundle(&format!("{id}.part"), &format!("{id}-")) {
                fs::write(ordered.join(name), text).unwrap();
            }
            continue;
        };
        assert_eq!(text, fs::read_to_string(file).unwrap());
        print!("{id},{},{},{},", m.tools.len(), m.volume, m.area);
        let step = Path::new(out).join(format!("{id}.step"));
        if !step.exists() {
            println!(",,,,");
            continue;
        }
        let bytes = fs::read(step).unwrap();
        let hash: String = Sha256::digest(&bytes)
            .iter()
            .map(|b| format!("{b:02x}"))
            .collect();
        let part = read_step(&bytes).unwrap();
        let n = part.solids.len();
        let mut valid = n > 0 && part.unresolved_faces().is_empty();
        let mut v = 0.;
        let mut a = 0.;
        for i in 0..n {
            valid &= part.solid_is_valid(i) && part.solid_is_geometrically_valid(i);
            let (vol, area) = part.solid_mass(i).unwrap_or((f64::NAN, f64::NAN));
            v += vol;
            a += area;
        }
        println!("{hash},{n},{valid},{v},{a}");
    }
}
