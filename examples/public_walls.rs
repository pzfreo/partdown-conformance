//! Measure only the pinned public STEP. IDs refer to the published assembly.
use sha2::{Digest, Sha256};
use std::{collections::HashMap, env, fs};

fn close(a: f64, b: f64) {
    assert!((a - b).abs() < 1e-10, "{a} vs {b}");
}
fn main() {
    let paths: Vec<_> = env::args().skip(1).collect();
    assert_eq!(
        paths.len(),
        3,
        "expected drip_pan.part.txt pot.part.txt stand.step"
    );
    let manifest = include_str!("../evidence/discovery/dec26/files.csv");
    for (path, name) in
        paths
            .iter()
            .zip(["drip_pan.part.txt", "pot.part.txt", "poinsettia-stand.step"])
    {
        let hash: String = Sha256::digest(fs::read(path).unwrap())
            .iter()
            .map(|b| format!("{b:02x}"))
            .collect();
        let suffix = format!("/{name}");
        assert!(manifest.lines().any(|line| {
            let mut fields = line.split(',');
            fields.next().unwrap().ends_with(&suffix) && fields.nth(4) == Some(hash.as_str())
        }));
    }
    let step = fs::read_to_string(&paths[2]).unwrap();
    let e: HashMap<usize, _> = step
        .lines()
        .filter_map(|s| s.strip_prefix('#')?.split_once('='))
        .map(|(id, v)| (id.parse().unwrap(), v))
        .collect();
    let refs = |id: usize| -> Vec<usize> {
        e[&id]
            .split('#')
            .skip(1)
            .map(|r| {
                r.split(|c: char| !c.is_ascii_digit())
                    .next()
                    .unwrap()
                    .parse()
                    .unwrap()
            })
            .collect()
    };
    let vector = |id: usize| -> [f64; 3] {
        e[&id]
            .split_once("',(")
            .unwrap()
            .1
            .strip_suffix("));")
            .unwrap()
            .split(',')
            .map(|s| s.parse().unwrap())
            .collect::<Vec<_>>()
            .try_into()
            .unwrap()
    };
    let inch = 25.4;
    let draft = 12f64.to_radians();
    // Dimensions from drip_pan lines 8-10 and pot lines 8-11, in inches.
    let pan = 0.05 * inch;
    let pot = 0.06 * inch;
    let slope: f64 = (6.4 - 4.9) / (2. * 6.);
    println!("product,outer_surface,inner_surface,kind,radial_gap_mm,normal_gap_mm,wall_mm");
    for (shell, outer, inner) in [
        (15598, 15372, 15509),
        (15598, 15386, 15495),
        (15598, 15400, 15481),
        (15598, 15414, 15467),
        (15598, 15379, 15502),
        (15598, 15393, 15488),
        (15598, 15407, 15474),
        (15598, 15421, 15460),
        (15598, 15453, 15520),
        (16860, 16767, 16760),
        (16860, 16789, 16753),
    ] {
        assert!([outer, inner].iter().all(|id| refs(shell).contains(id)));
        assert!(e[&outer].ends_with(",.T.);") && e[&inner].ends_with(",.F.);"));
        let [a, b] = [outer, inner].map(|f| *refs(f).last().unwrap());
        let [(p, n), (q, m)] = [a, b].map(|s| {
            let frame = refs(refs(s)[0]);
            (vector(frame[0]), vector(frame[1]))
        });
        assert_eq!(n, m);
        close(n.iter().map(|x| x * x).sum::<f64>(), 1.);
        let (name, wall, angle) = if shell == 15598 {
            ("pan", pan, draft)
        } else {
            ("pot", pot, slope.atan())
        };
        let (kind, radial, gap) = if e[&a].starts_with("CONICAL_SURFACE") {
            assert_eq!(n, [0., 0., 1.]);
            for i in 0..3 {
                close(p[i], q[i]);
            }
            let [r, s] = [a, b].map(|id| {
                let v: Vec<_> = e[&id].strip_suffix(");").unwrap().split(',').collect();
                close(v[3].parse().unwrap(), angle);
                v[2].parse::<f64>().unwrap()
            });
            close(r, inch * if name == "pan" { 0.9 } else { 4.9 / 2. });
            ("cone", format!("{:.12}", r - s), (r - s) * angle.cos())
        } else {
            assert!(e[&a].starts_with("PLANE") && e[&b].starts_with("PLANE"));
            let gap = (0..3).map(|i| (p[i] - q[i]) * n[i]).sum::<f64>();
            if n[2] == -1. {
                close(p[2], 0.);
                ("floor", String::new(), gap)
            } else {
                close(n[2], -draft.sin());
                close(p[2], inch);
                ("side", String::new(), gap)
            }
        };
        close(gap, wall);
        println!("{name},{a},{b},{kind},{radial},{gap:.12},{wall:.12}");
    }
    // Compare actual outer floor vertices with the sketch at z=1 inch.
    for (id, i, size) in [(14943, 1, 17.3), (14949, 0, 12.3)] {
        let vertex = vector(id);
        close(vertex[2], 0.);
        close(size * inch / 2. - vertex[i].abs(), inch * draft.tan());
    }
}
