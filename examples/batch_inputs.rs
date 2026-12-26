//! Read only the supplied operands. No compiler, construction or judge calls.
use brep_conformance::generate;
use brep_protocol::model::{Frame, Primitive};
use std::collections::BTreeSet;

fn main() {
    let mut cases = generate::cases(1);
    cases.sort_by(|a, b| a.id.cmp(&b.id));
    let mut ids = BTreeSet::new();
    println!("id,nx,ny,tools,radius,tool_height,plate_height,min_web,max_web,spacing");
    for c in cases {
        let Some(m) = c.exact.many else { continue };
        let Some(Primitive::Box {
            frame,
            size: [_, _, t],
        }) = m.target
        else {
            continue;
        };
        assert_eq!(frame, Frame::at([0.; 3]));
        let Primitive::Cylinder { radius, height, .. } = m.tools[0] else {
            panic!()
        };
        assert_eq!(height, t + 2.);
        let mut xs = Vec::new();
        let mut ys = Vec::new();
        for tool in &m.tools {
            let [x, y, z] = tool.frame().origin;
            assert_eq!(z, -1.);
            assert_eq!(
                *tool,
                Primitive::Cylinder {
                    frame: Frame::at([x, y, z]),
                    radius,
                    height
                }
            );
            if !xs.contains(&x) {
                xs.push(x)
            }
            if !ys.contains(&y) {
                ys.push(y)
            }
        }
        assert_eq!(xs.len() * ys.len(), m.tools.len());
        for (tool, (x, y)) in m
            .tools
            .iter()
            .zip(xs.iter().flat_map(|x| ys.iter().map(move |y| (*x, *y))))
        {
            assert_eq!(tool.frame().origin, [x, y, -1.]);
        }
        let gaps = xs
            .windows(2)
            .chain(ys.windows(2))
            .map(|w| w[1] - w[0] - 2. * radius);
        let min = gaps.clone().fold(f64::INFINITY, f64::min);
        let max = gaps.fold(f64::NEG_INFINITY, f64::max);
        // Report the sign only when all adjacent pairs agree. Preserve
        // exact zeros and mixed roundoff without a classification tolerance.
        let spacing = if min > 0. {
            "separated"
        } else if max < 0. {
            "overlap"
        } else if min == 0. && max == 0. {
            "tangent"
        } else {
            "mixed or zero"
        };
        println!(
            "{},{},{},{},{radius},{height},{t},{min},{max},{spacing}",
            c.id,
            xs.len(),
            ys.len(),
            m.tools.len()
        );
        ids.insert(c.id);
    }
    let inventory = std::fs::read_to_string("suite/inventory.csv").unwrap();
    assert_eq!(
        ids,
        inventory
            .lines()
            .filter(|l| l.contains(",difference_all,"))
            .map(|l| l.split(',').next().unwrap().to_owned())
            .collect()
    );
}
