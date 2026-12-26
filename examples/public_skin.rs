//! Read only the pinned public Partdown 3 skin examples and their published STEP.
//! Measure interpolation at supplied grid sites and thickness at trimmed vertices.
use serde_json::json;
use sha2::{Digest, Sha256};
use std::{collections::HashMap, env, fs};
type Point = [f64; 3];
fn read(path: &str, hash: &str) -> String {
    let bytes = fs::read(path).unwrap();
    let actual: String = Sha256::digest(&bytes)
        .iter()
        .map(|b| format!("{b:02x}"))
        .collect();
    assert_eq!(actual, hash);
    String::from_utf8(bytes).unwrap()
}
fn numbers(s: &str) -> Vec<f64> {
    s.split(',').map(|x| x.parse().unwrap()).collect()
}
fn delta(a: Point, b: Point) -> Point {
    [0, 1, 2].map(|i| a[i] - b[i])
}
fn length(v: Point) -> f64 {
    v[0].hypot(v[1]).hypot(v[2])
}
// Cox-de Boor basis at the distinct knots of a clamped cubic.
fn weights(knots: &[f64], i: usize) -> Vec<f64> {
    let mut t = vec![knots[0]; 3];
    t.extend(knots);
    t.extend([*knots.last().unwrap(); 3]);
    let mut w = vec![0.; t.len() - 1];
    w[3 + i.min(knots.len() - 2)] = 1.;
    for d in 1..=3 {
        let ratio = |a: usize| {
            if t[a] == t[a + d] {
                0.
            } else {
                (knots[i] - t[a]) / (t[a + d] - t[a])
            }
        };
        w = (0..w.len() - 1)
            .map(|j| ratio(j) * w[j] + (1. - ratio(j + 1)) * w[j + 1])
            .collect();
    }
    w
}
fn main() {
    let args: Vec<_> = env::args().skip(1).collect();
    let [bract, leaf, step] = args.as_slice() else {
        panic!("expected bract.part.txt leaf.part.txt poinsettia-stand.step")
    };
    let bract = read(
        bract,
        "268389262442802720e6f24c72317101dbbf3386e3e39035e95ee473e5bc940f",
    );
    let leaf = read(
        leaf,
        "41096171609d42bb3215afc78aff36b86b5b1b24b154b7a7d379503543b53d3e",
    );
    let step = read(
        step,
        "7f51e7b0b01f642126eb754917dd2b586e72cd69624f35c417180f1fb0044e5f",
    );
    let entities: HashMap<usize, _> = step
        .lines()
        .filter_map(|l| l.strip_prefix('#')?.split_once('='))
        .map(|(id, v)| (id.parse().unwrap(), v))
        .collect();
    let point = |id: usize| -> Point {
        numbers(
            entities[&id]
                .strip_prefix("CARTESIAN_POINT('',(")
                .unwrap()
                .strip_suffix("));")
                .unwrap(),
        )
        .try_into()
        .unwrap()
    };
    let mut rows = vec![];
    for (surface, src, [long, wide, droop]) in [
        (19080, &bract, [4.6, 2.7, 0.7]),
        (20031, &bract, [2.3, 1.2, 0.3]),
        (22122, &leaf, [4.4, 2.4, 1.5]),
        (23147, &bract, [3., 1.8, 0.4]),
    ] {
        let grid = src.lines().find(|l| l.contains("= skin(")).unwrap();
        let sites: Vec<Point> = grid
            .split('[')
            .filter(|s| s.contains("* long"))
            .map(|s| {
                let terms: Vec<f64> = s
                    .split(']')
                    .next()
                    .unwrap()
                    .split([',', ' '])
                    .filter_map(|v| v.parse().ok())
                    .collect();
                let [x, y, z, d] = terms.try_into().unwrap();
                [
                    25.4 * x * long,
                    25.4 * y * wide,
                    25.4 * (z * wide - d * droop),
                ]
            })
            .collect();
        assert_eq!(sites.len(), 21);
        assert!(grid.contains("thick: 0.03 inch"));
        let (controls, parameters) = entities[&surface]
            .strip_prefix("B_SPLINE_SURFACE_WITH_KNOTS('',3,3,((")
            .unwrap()
            .split_once(")),.UNSPECIFIED.,.F.,.F.,.F.,(4,1,1,1,1,1,4),(4,1,4),(")
            .unwrap();
        let u = numbers(
            parameters
                .strip_suffix("),(0.,0.5,1.),.UNSPECIFIED.);")
                .unwrap(),
        );
        assert_eq!(u.len(), 7);
        let poles: Vec<Point> = controls
            .split('#')
            .skip(1)
            .map(|r| point(r.split([',', ')']).next().unwrap().parse().unwrap()))
            .collect();
        assert_eq!(poles.len(), 45);
        let mut error = 0f64;
        for (n, p) in sites.iter().enumerate() {
            let a = weights(&u, n / 3);
            let b = weights(&[0., 0.5, 1.], n % 3);
            let measured = [0, 1, 2].map(|d| {
                poles
                    .iter()
                    .enumerate()
                    .map(|(i, q)| a[i / 5] * b[i % 5] * q[d])
                    .sum()
            });
            error = error.max(length(delta(*p, measured)));
        }
        // The nearest opposite vertex at each corner is unambiguous for these four products.
        let mut normal_error = 0f64;
        let mut ids = vec![];
        for (i, j) in [(0, 0), (0, 4), (8, 0), (8, 4)] {
            let anchor = poles[5 * i + j];
            let a = delta(poles[5 * i.min(7) + 5 + j], poles[5 * i.min(7) + j]);
            let b = delta(poles[5 * i + j.min(3) + 1], poles[5 * i + j.min(3)]);
            let cross = [0, 1, 2]
                .map(|d| a[(d + 1) % 3] * b[(d + 2) % 3] - a[(d + 2) % 3] * b[(d + 1) % 3]);
            let unit = cross.map(|x| x / length(cross));
            let (id, err) = (0..4)
                .map(|n| {
                    let id = surface - 53 + 2 * n;
                    assert_eq!(entities[&(id + 1)], format!("VERTEX_POINT('',#{id});"));
                    let displacement = delta(point(id), anchor);
                    (
                        id,
                        length(delta(displacement, unit.map(|x| -0.03 * 25.4 * x))),
                    )
                })
                .min_by(|a, b| a.1.total_cmp(&b.1))
                .unwrap();
            assert!(!ids.contains(&id));
            ids.push(id);
            normal_error = normal_error.max(err);
        }
        rows.push(
            json!({"surface":surface,"dimensions_in":[long,wide,droop],"max_grid_error_mm":error,
                "opposite_points":ids,"max_normal_offset_error_mm":normal_error}),
        );
    }
    println!("{}", serde_json::to_string_pretty(&rows).unwrap());
}
