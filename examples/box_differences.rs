//! Measure the recorded round 2 linear STEP boundaries without importing or repairing them.
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{
    collections::{BTreeMap, BTreeSet},
    env, fs,
    io::Write,
    path::Path,
    process::{Command, Stdio},
};
type Point = [f64; 3];
fn sub(a: Point, b: Point) -> Point {
    [0, 1, 2].map(|i| a[i] - b[i])
}
fn dot(a: Point, b: Point) -> f64 {
    (0..3).map(|i| a[i] * b[i]).sum()
}
fn cross(a: Point, b: Point) -> Point {
    [0, 1, 2].map(|i| a[(i + 1) % 3] * b[(i + 2) % 3] - a[(i + 2) % 3] * b[(i + 1) % 3])
}
fn norm(a: Point) -> f64 {
    dot(a, a).sqrt()
}

// Only the single-line, single-outer-loop planar subset emitted by these four files.
struct Text<'a>(BTreeMap<usize, &'a str>);
impl Text<'_> {
    fn entity(&self, id: usize, kind: &str) -> &str {
        let line = self.0[&id];
        assert_eq!(line.split_once('(').unwrap().0, kind);
        line
    }
    fn refs(&self, id: usize, kind: &str) -> Vec<usize> {
        self.entity(id, kind)
            .split('#')
            .skip(1)
            .map(|p| p.split([',', ')']).next().unwrap().parse().unwrap())
            .collect()
    }
    fn one(&self, id: usize, kind: &str) -> usize {
        let [v] = self.refs(id, kind).try_into().unwrap();
        v
    }
    fn point(&self, id: usize, kind: &str) -> Point {
        self.entity(id, kind)
            .rsplit_once('(')
            .unwrap()
            .1
            .trim_end_matches("));")
            .split(',')
            .map(|s| s.parse().unwrap())
            .collect::<Vec<_>>()
            .try_into()
            .unwrap()
    }
    fn vertex(&self, id: usize) -> Point {
        self.point(self.one(id, "VERTEX_POINT"), "CARTESIAN_POINT")
    }
    fn shell(&self, id: usize, input: &Value, forward_cut: bool) -> Value {
        let faces = self.refs(id, "CLOSED_SHELL");
        let mut edges = BTreeMap::<usize, Vec<bool>>::new();
        let mut verts = BTreeSet::new();
        let mut lo = [f64::INFINITY; 3];
        let mut hi = [f64::NEG_INFINITY; 3];
        let (mut volume, mut area, mut plane_error, mut line_error) = (0., 0., 0f64, 0f64);
        let mut flipped = vec![];
        let mut vertex_residual = 0f64;
        let gap = |name: &str, p: Point| {
            let b = &input[name];
            let vec = |k: &str| serde_json::from_value::<Point>(b["frame"][k].clone()).unwrap();
            let delta = sub(p, vec("origin"));
            ["x", "y", "z"]
                .iter()
                .enumerate()
                .map(|(j, k)| {
                    let x = dot(delta, vec(k));
                    x.min(b["size"][j].as_f64().unwrap() - x)
                })
                .fold(f64::INFINITY, f64::min)
        };
        for &face in &faces {
            let [bound, plane] = self.refs(face, "ADVANCED_FACE").try_into().unwrap();
            assert!(self.entity(bound, "FACE_OUTER_BOUND").ends_with(".T.);"));
            let cycle = self.one(bound, "FACE_OUTER_BOUND");
            let placement = self.one(plane, "PLANE");
            let axes = self.refs(placement, "AXIS2_PLACEMENT_3D");
            let origin = self.point(axes[0], "CARTESIAN_POINT");
            let normal = self.point(axes[1], "DIRECTION");
            let mut path = vec![];
            for oe in self.refs(cycle, "EDGE_LOOP") {
                let edge = self.one(oe, "ORIENTED_EDGE");
                let forward = self.entity(oe, "ORIENTED_EDGE").ends_with(".T.);");
                edges.entry(edge).or_default().push(forward);
                let [a, b, curve] = self.refs(edge, "EDGE_CURVE").try_into().unwrap();
                let line = self.refs(curve, "SURFACE_CURVE")[0];
                let [base, vector] = self.refs(line, "LINE").try_into().unwrap();
                let start = self.point(base, "CARTESIAN_POINT");
                let dir = self.point(self.one(vector, "VECTOR"), "DIRECTION");
                assert_eq!(
                    dot(sub(self.vertex(b), self.vertex(a)), dir) > 0.,
                    self.entity(edge, "EDGE_CURVE").ends_with(".T.);")
                );
                for v in [a, b] {
                    verts.insert(v);
                    let p = self.vertex(v);
                    let (a, b) = (gap("a", p), gap("b", p));
                    let signed = if forward_cut { a.min(-b) } else { b.min(-a) };
                    vertex_residual = vertex_residual.max(signed.abs());
                    for i in 0..3 {
                        lo[i] = lo[i].min(p[i]);
                        hi[i] = hi[i].max(p[i]);
                    }
                    plane_error = plane_error.max(dot(sub(p, origin), normal).abs());
                    line_error = line_error.max(norm(cross(sub(p, start), dir)) / norm(dir));
                }
                path.push(if forward { (a, b) } else { (b, a) });
            }
            let mut twice = [0.; 3];
            let anchor = self.vertex(path[0].0);
            for (i, &(a, b)) in path.iter().enumerate() {
                assert_eq!(b, path[(i + 1) % path.len()].0);
                let u = self.vertex(a);
                let v = self.vertex(b);
                let c = cross(sub(u, anchor), sub(v, anchor));
                for j in 0..3 {
                    twice[j] += c[j];
                }
                volume += dot(anchor, c) / 6.;
            }
            area += norm(twice) / 2.;
            if (dot(normal, twice) > 0.) != self.entity(face, "ADVANCED_FACE").ends_with(".T.);") {
                flipped.push(face);
            }
        }
        assert!(edges.values().all(|v| v.len() == 2 && v[0] != v[1]));
        json!({"shell":id,"bounds":[lo,hi],"vertices":verts.len(),"edges":edges.len(),"faces":faces.len(),
            "orientation_disagreements":flipped, "max_plane_residual":plane_error,
            "max_line_residual":line_error, "max_difference_residual":vertex_residual,
            "signed_volume":volume,"area":area})
    }
}
fn trace(path: &Path) -> Value {
    let mut child = Command::new(
        env::current_exe()
            .unwrap()
            .parent()
            .unwrap()
            .parent()
            .unwrap()
            .join("occt-measure"),
    )
    .stdin(Stdio::piped())
    .stdout(Stdio::piped())
    .spawn()
    .unwrap();
    writeln!(
        child.stdin.take().unwrap(),
        "{}\nmass_trace",
        path.display()
    )
    .unwrap();
    let out = child.wait_with_output().unwrap();
    assert!(out.status.success());
    let mut lines = std::str::from_utf8(&out.stdout).unwrap().lines();
    let version = lines.next().unwrap();
    let data: Value = serde_json::from_str(lines.next().unwrap()).unwrap();
    json!({"version":version,"signed_volume":data["signed_volume"],"integration_return":data["integration_return"]})
}
fn main() {
    let session = env::args().nth(1).unwrap();
    let read = |name: &str| -> Value {
        serde_json::from_slice(&fs::read(format!("results/round2/{name}.json")).unwrap()).unwrap()
    };
    let record = read("record");
    let mut rows = vec![];
    for pair in read("comparison")["cases"].as_array().unwrap() {
        let id = pair["id"].as_str().unwrap();
        let (i, input) = record["cases"]
            .as_array()
            .unwrap()
            .iter()
            .enumerate()
            .find(|(_, c)| c["id"] == id)
            .unwrap();
        let size: Point = serde_json::from_value(input["a"]["size"].clone()).unwrap();
        let axes: [Point; 3] = ["x", "y", "z"]
            .map(|k| serde_json::from_value(input["b"]["frame"][k].clone()).unwrap());
        // First variation of volume lost under rotation. Mean absolute normal shift per face pair.
        let estimate: f64 = (0..3)
            .map(|i| {
                let j = (i + 1) % 3;
                let k = (i + 2) % 3;
                let u = axes[j][i].abs() * size[j] / 2.;
                let v = axes[k][i].abs() * size[k] / 2.;
                let a = u.max(v);
                let b = u.min(v);
                size[j] * size[k] * (a / 2. + b * b / (6. * a))
            })
            .sum();
        for (call, file) in [
            ("0006", "difference.part"),
            ("0007", "reverse-difference.part"),
        ] {
            let dir = Path::new(&session).join(format!("{i:05}/{call}"));
            assert_eq!(
                fs::read(dir.join("input.part")).unwrap(),
                fs::read(format!("suite/cases/{id}/{file}")).unwrap()
            );
            let path = dir.join("output.step");
            let bytes = fs::read(&path).unwrap();
            let hash: String = Sha256::digest(&bytes)
                .iter()
                .map(|b| format!("{b:02x}"))
                .collect();
            assert_eq!(pair["exports"][call]["sha256"], hash);
            let step = Text(
                std::str::from_utf8(&bytes)
                    .unwrap()
                    .lines()
                    .filter_map(|line| line.strip_prefix('#')?.split_once('='))
                    .map(|(id, row)| (id.parse().unwrap(), row))
                    .collect(),
            );
            let shells: Vec<_> = step
                .0
                .iter()
                .filter(|(_, s)| s.starts_with("MANIFOLD_SOLID_BREP("))
                .map(|(&n, _)| {
                    step.shell(step.one(n, "MANIFOLD_SOLID_BREP"), input, call == "0006")
                })
                .collect();
            let part = quiddity::kernel::read_step(&bytes).unwrap();
            let mass: Vec<_> = (0..part.solids.len()).map(|j| part.solid_mass(j)).collect();
            rows.push(
                json!({"id":id,"call":call,"sha256":hash,"first_order_volume":estimate,
                      "occt":trace(&path),"quiddity_solids":mass,"shells":shells}),
            );
        }
    }
    println!("{}", serde_json::to_string_pretty(&rows).unwrap());
}
