//! Independent measurement of planar wires that are two full circles.
//! A chord of the outer circle can cut inside the inner circle. Count
//! crossings of Quiddity's sampled loops separately from the exact test.
use quiddity::kernel::{
    Part,
    geom::{Curve, Surface, dist, dot, scale, sub},
};
type Point = (f64, f64);

fn crossings(a: &[Point], b: &[Point]) -> usize {
    let turn = |p: Point, q: Point, r: Point| (q.0 - p.0) * (r.1 - p.1) - (q.1 - p.1) * (r.0 - p.0);
    let mut count = 0;
    for x in a.windows(2) {
        for y in b.windows(2) {
            let (p, q, r, s) = (x[0], x[1], y[0], y[1]);
            if turn(p, q, r) * turn(p, q, s) < 0. && turn(r, s, p) * turn(r, s, q) < 0. {
                count += 1;
            }
        }
    }
    count
}

pub struct Evidence {
    pub radii: [f64; 2],
    pub offset: f64,
    pub crossings: usize,
}

impl Evidence {
    fn nested(&self) -> bool {
        let [outer, inner] = self.radii;
        inner > 0.
            && outer.is_finite()
            && self.offset.is_finite()
            && self.offset + inner + 1e-9 < outer
    }
}

pub fn inspect(p: &Part, i: usize) -> Option<Evidence> {
    let f = &p.faces[i];
    let Surface::Plane { frame } = f.surface else {
        return None;
    };
    let [a, b] = f.loops.as_slice() else {
        return None;
    };
    let [u, v] = p.uv_loops(i)? else { return None };
    let outer = p.outer_loop(i)?;
    let mut centers = [[0.; 3]; 2];
    let mut radii = [0.; 2];
    for (j, l) in [a, b].into_iter().enumerate() {
        let &[(index, forward)] = l.edges.as_slice() else {
            return None;
        };
        let edge = &p.edges[index];
        let Curve::Circle { frame: c, radius } = edge.curve else {
            return None;
        };
        let aligned = dot(frame.z, c.z) > 0.;
        let direction = if aligned {
            frame.z
        } else {
            scale(frame.z, -1.)
        };
        let [x, y, z] = c.to_local(edge.start);
        let errors = [
            dist(direction, c.z) * radius,
            dot(sub(c.origin, frame.origin), frame.z).abs(),
            z.abs(),
            (x.hypot(y) - radius).abs(),
            dist(edge.start, edge.end),
        ];
        // Orient the curve by its use on the wire, then look along the
        // outward face normal. Material stays on the left of both loops.
        let positive = (forward == edge.same_sense) == (aligned != f.reversed);
        if !edge.is_closed()
            || positive != (j == outer)
            || errors.iter().any(|v| !v.is_finite() || *v > 1e-10)
        {
            return None;
        }
        let slot = usize::from(j != outer);
        radii[slot] = radius;
        centers[slot] = c.origin;
    }
    let evidence = Evidence {
        radii,
        offset: dist(centers[0], centers[1]),
        crossings: crossings(&u.points, &v.points),
    };
    evidence.nested().then_some(evidence)
}

pub fn valid(p: &Part, solid: usize) -> bool {
    if p.solid_is_geometrically_valid(solid) {
        return true;
    }
    p.solid_is_valid(solid)
        && !p.bad_faces(solid).is_empty()
        && p.bad_faces(solid)
            .iter()
            .all(|&i| inspect(p, i).is_some_and(|e| e.crossings > 0))
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn strict_containment_rejects_crossing_tangent_and_reversed_loops() {
        let nested = |radii, offset| {
            Evidence {
                radii,
                offset,
                crossings: 0,
            }
            .nested()
        };
        assert!(nested([2.0001, 2.], 0.));
        assert!(!nested([2., 2.0001], 0.));
        assert!(!nested([3., 2.], 1.));
        assert!(!nested([3., 2.], 1.01));
        assert!(!nested([3., 2.], f64::NAN));
    }
}
