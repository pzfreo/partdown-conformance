//! Measure straight section intervals on an exported STEP. Only probe
//! planes containing a planar face or the axis of a capped cylinder.
use super::{Point, TOLERANCE as EPS};
use quiddity::kernel::{
    Part,
    brep::Edge,
    classify::{Classifier, State},
    geom::{Curve, Surface, add, cross, dist, dot, norm, scale, sub, unit},
    hlr::Plane,
};

// Find sign changes on a trimmed line or a whole circular rim. Use
// Quiddity's edge evaluator throughout, including the final sample.
fn crossings(edge: &Edge, plane: &Plane) -> Option<Vec<Point>> {
    let (start, end, count) = match &edge.curve {
        Curve::Line { .. } => (
            edge.curve.parameter(edge.start),
            edge.curve.parameter(edge.end),
            1,
        ),
        Curve::Circle { frame, .. }
            if edge.vertices.0 == edge.vertices.1
                && plane.distance(frame.origin).abs() <= EPS
                && dot(frame.z, plane.normal).abs() < 1e-12 =>
        {
            (0., std::f64::consts::TAU, 8)
        }
        _ => return None,
    };
    let mut result = vec![];
    let mut lo = start;
    for j in 0..=count {
        let hi = start + (end - start) * j as f64 / count as f64;
        let p = edge.curve.value(hi);
        let d = plane.distance(p);
        let prev = plane.distance(edge.curve.value(lo));
        if d.abs() <= EPS {
            result.push(p);
        } else if prev.abs() > EPS && d.is_sign_positive() != prev.is_sign_positive() {
            let (mut a, mut b) = (lo, hi);
            for _ in 0..56 {
                let t = (a + b) / 2.;
                if plane.distance(edge.curve.value(t)).is_sign_positive() == prev.is_sign_positive()
                {
                    a = t;
                } else {
                    b = t;
                }
            }
            let hit = edge.curve.value((a + b) / 2.);
            if plane.distance(hit).abs() > EPS {
                return None;
            }
            result.push(hit);
        }
        lo = hi;
    }
    Some(result)
}

pub fn measure(p: &Part, o: Point, n: Point) -> Option<Vec<Vec<Point>>> {
    let plane = Plane::new(o, n)?;
    if p.solids.len() != 1 || !p.solid_is_valid(0) || !p.solid_is_geometrically_valid(0) {
        return None;
    }
    let mut coplanar = 0;
    let mut cylinders = 0;
    let mut directions = vec![];
    for f in &p.faces {
        let dir = match &f.surface {
            Surface::Plane { frame } => {
                let d = cross(frame.z, plane.normal);
                if norm(d) < 1e-12 {
                    if plane.distance(frame.origin).abs() <= EPS {
                        coplanar += 1;
                    }
                    None
                } else {
                    Some(unit(d)?)
                }
            }
            Surface::Cylinder { frame, .. }
                if dot(frame.z, plane.normal).abs() < 1e-12
                    && plane.distance(frame.origin).abs() <= EPS =>
            {
                cylinders += 1;
                Some(frame.z)
            }
            _ => return None,
        };
        directions.push(dir);
    }
    if !matches!((coplanar, cylinders), (1, 0) | (0, 1)) || (cylinders == 1 && p.faces.len() != 3) {
        return None;
    }
    let hits = p
        .edges
        .iter()
        .map(|edge| crossings(edge, &plane))
        .collect::<Option<Vec<_>>>()?;
    let reader = Classifier::new(p);
    let mut lines = vec![];
    for (face, d) in directions.into_iter().enumerate() {
        let Some(d) = d else { continue };
        let mut points = vec![];
        for e in p.face_edges(face) {
            for &q in &hits[e] {
                if points.iter().all(|&v| dist(v, q) > EPS) {
                    points.push(q);
                }
            }
        }
        points.sort_by(|&a, &b| dot(a, d).total_cmp(&dot(b, d)));
        let side = unit(cross(plane.normal, d))?;
        for (i, &a) in points.iter().enumerate() {
            // Consecutive samples on the same ruling. A cylindrical
            // face has two distinct parallel rulings in the plane.
            let Some(&b) = points[i + 1..]
                .iter()
                .find(|&&b| norm(cross(sub(b, a), d)) <= EPS)
            else {
                continue;
            };
            let mid = scale(add(a, b), 0.5);
            if !matches!(reader.classify(mid), State::On) {
                continue;
            }
            // The closed solid includes a coincident face. An internal
            // ledge therefore has material on BOTH sides in the plane.
            let occupied = |step| match reader.classify(add(mid, scale(side, step))) {
                State::In | State::On => Some(true),
                State::Out => Some(false),
                _ => None,
            };
            let step = (dist(a, b) / 1000.).min(1000. * EPS);
            if step < 10. * EPS {
                return None;
            }
            if occupied(step)? != occupied(-step)? {
                lines.push(vec![a, b]);
            }
        }
    }
    (!lines.is_empty()).then_some(lines)
}
