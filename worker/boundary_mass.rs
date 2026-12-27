//! Surface integrals from Quiddity STEP faces, independent of the request.
use super::pole_mass::{Moments, PAIRS, finish, nodes};
use quiddity::kernel::{
    Part,
    geom::{Curve, Surface, add, cross, dot, norm, scale, sub},
    nurbs::NurbsSurface,
};

pub(super) fn planar(p: &Part, i: usize) -> Option<(Moments, f64)> {
    let solid = &p.solids[i];
    if !solid
        .faces
        .iter()
        .all(|&f| matches!(p.faces[f].surface, Surface::Plane { .. }))
        || !p.solid_is_geometrically_valid(i)
        || p.solid_volume_refused(i)
    {
        return None;
    }
    let bounds = p.solid_bounds(i);
    let origin = scale(add(bounds.min, bounds.max), 0.5);
    let mut total = [0.; 10];
    let mut area = 0.;
    // Signed tetrahedral contributions from oriented linear boundary loops.
    for &f in &solid.faces {
        let [l] = p.faces[f].loops.as_slice() else {
            return None;
        };
        let mut vertices = vec![];
        for &(j, forward) in &l.edges {
            let e = &p.edges[j];
            if !matches!(e.curve, Curve::Line { .. }) {
                return None;
            }
            vertices.push(sub(if forward { e.start } else { e.end }, origin));
        }
        let a = *vertices.first()?;
        let mut vector = [0.; 3];
        for pair in vertices[1..].windows(2) {
            let (b, c) = (pair[0], pair[1]);
            let n = cross(sub(b, a), sub(c, a));
            vector = add(vector, n);
            let v = dot(a, n) / 6.;
            let sum = add(add(a, b), c);
            total[0] += v;
            for k in 0..3 {
                total[k + 1] += v * sum[k] / 4.;
            }
            for (k, (x, y)) in PAIRS.into_iter().enumerate() {
                total[k + 4] +=
                    v * (sum[x] * sum[y] + a[x] * a[y] + b[x] * b[y] + c[x] * c[y]) / 20.;
            }
        }
        if dot(vector, p.face_normal(f, 0., 0.)?) <= 0. {
            return None;
        }
        area += norm(vector) / 2.;
    }
    Some((finish(total, origin)?, area))
}

// A full periodic spline patch has opposite uses of every seam segment
// plus two closed ends. Integrate each nonzero knot span separately.
fn quadrature(s: &NurbsSurface, n: usize) -> [f64; 14] {
    let (a, b, c, d) = s.domain();
    let vs = nodes(&s.knots_v, s.degree_v, c, d, n);
    let mut total = [0.; 14];
    let mut corr = [0.; 14];
    let us = nodes(&s.knots_u, s.degree_u, a, b, n.min(2));
    let sample = |(u, wu): (f64, f64), (v, wv): (f64, f64)| {
        let (x, du, dv) = s.value_and_partials(u, v);
        let da = scale(cross(du, dv), wu * wv);
        let flux = dot(x, da);
        let mut t = [0.; 14];
        t[0] = flux / 3.;
        for k in 0..3 {
            t[1 + k] = flux * x[k] / 4.;
            t[11 + k] = da[k];
        }
        for (k, (i, j)) in PAIRS.into_iter().enumerate() {
            t[4 + k] = flux * x[i] * x[j] / 5.;
        }
        t[10] = norm(da);
        t
    };
    let mut accumulate = |t: [f64; 14]| {
        for k in 0..14 {
            let y = t[k] - corr[k];
            let next = total[k] + y;
            corr[k] = (next - total[k]) - y;
            total[k] = next;
        }
    };
    // Long degree-seven patches can exceed the volume query deadline.
    // Evaluate independent samples concurrently, preserving the serial
    // order of every compensated addition. Bound scratch space per batch.
    if s.degree_u == 7 && s.control_points.len() >= 4096 && vs.len() <= 512 {
        let mut buffer = vec![[0.; 14]; 65536];
        for batch in us.chunks(65536 / vs.len().max(1)) {
            let values = &mut buffer[..batch.len() * vs.len()];
            std::thread::scope(|scope| {
                let rows = batch.len().div_ceil(4);
                for (out, points) in values.chunks_mut(rows * vs.len().max(1)).zip(batch.chunks(rows)) {
                    let vs = &vs;
                    scope.spawn(move || {
                        for (row, &u) in out.chunks_mut(vs.len()).zip(points) {
                            for (slot, &v) in row.iter_mut().zip(vs) {
                                *slot = sample(u, v);
                            }
                        }
                    });
                }
            });
            for &t in values.iter() {
                accumulate(t);
            }
        }
    } else {
        for u in us {
            for &v in &vs {
                accumulate(sample(u, v));
            }
        }
    }
    total
}
pub(super) fn large(p: &Part) -> Option<(Moments, f64)> {
    if p.solids.len() != 1 {
        return None;
    }
    let mut area = 0.;
    let mut total = [0.; 10];
    let mut vector = [0.; 3];
    let mut found = false;
    for &i in &p.solids[0].faces {
        let f = &p.faces[i];
        if let Surface::Freeform {
            kind: "BSPLINE",
            surface: s,
        } = &f.surface
        {
            if found
                || s.control_points.len() < 4096
                || s.weights.iter().flatten().any(|&w| !(w > 0.))
            {
                return None;
            }
            let [l] = f.loops.as_slice() else { return None };
            let ends: Vec<_> = l
                .edges
                .iter()
                .filter(|&&(j, b)| !l.edges.contains(&(j, !b)))
                .collect();
            if ends.len() != 2 || l.edges.len() < 4 {
                return None;
            }
            let (a, b, c, d) = s.domain();
            let (u, v, w, z) = p.uv_bounds(i)?;
            if [a - u, b - v, c - w, d - z].iter().any(|x| x.abs() > 1e-7) {
                return None;
            }
            let closed = |u, v| norm(sub(u, v)) < 1e-7;
            let along_u = closed(s.value(a, c), s.value(b, c));
            for j in 0..=16 {
                let t = j as f64 / 16.;
                let x = a + (b - a) * t;
                let y = c + (d - c) * t;
                if !(if along_u {
                    closed(s.value(a, y), s.value(b, y))
                } else {
                    closed(s.value(x, c), s.value(x, d))
                }) {
                    return None;
                }
            }
            if !p.solid_is_geometrically_valid(0) {
                return None;
            }
            let fine_area = if s.degree_u == 7 && s.control_points.len() > 10000 {
                Some(area_long(s)?)
            } else {
                None
            };
            let mut prev = quadrature(s, 1);
            if let Some(value) = fine_area {
                prev[10] = value
            }
            let mut accepted = None;
            for n in [2, 4, 8] {
                let mut next = quadrature(s, n);
                if let Some(value) = fine_area {
                    next[10] = value
                }
                if (0..14).all(|k| (prev[k] - next[k]).abs() < 1e-9 * next[k].abs().max(1.)) {
                    accepted = Some(next);
                    break;
                }
                prev = next;
            }
            let values = accepted?;
            let sign = if f.reversed { -1. } else { 1. };
            for k in 0..10 {
                total[k] = sign * values[k];
            }
            area = values[10];
            vector = [11, 12, 13].map(|k| sign * values[k]);
            found = true;
        }
    }
    if !found {
        return None;
    }
    // On planes and on cones/cylinders through whose axes the origin
    // passes, x dot n is constant. Use the native surface moments there.
    for &i in &p.solids[0].faces {
        let f = &p.faces[i];
        match &f.surface {
            Surface::Freeform {
                kind: "BSPLINE", ..
            } => continue,
            Surface::Plane { .. } => {}
            Surface::Cone { frame, .. } | Surface::Cylinder { frame, .. }
                if norm(cross(frame.origin, frame.z)) < 1e-10 => {}
            _ => return None,
        }
        let m = p.face_moments(i)?;
        let [a, flux] = p.face_mass(i)?;
        let flux = if f.reversed { -flux } else { flux };
        if (a - m.area).abs() > 1e-8 {
            return None;
        }
        total[0] += flux / 3.;
        for k in 0..3 {
            total[k + 1] += flux * m.centroid[k] / 4.;
        }
        for (k, (x, y)) in PAIRS.into_iter().enumerate() {
            total[k + 4] +=
                flux * (m.second_moments[x][y] / a + m.centroid[x] * m.centroid[y]) / 5.;
        }
        area += a;
        vector = add(vector, m.area_vector);
    }
    if norm(vector) > 1e-7 || !area.is_finite() || area <= 0. {
        return None;
    }
    Some((finish(total, [0.; 3])?, area))
}

// Highly twisted faces have a sharp but smooth variation in |Su x Sv|
// around the section. Refine the two parameter directions separately.
fn area_long(s: &NurbsSurface) -> Option<f64> {
    let (a, b, c, d) = s.domain();
    let integrate = |m, n| {
        let us = nodes(&[a, b], 0, a, b, m);
        let vs = nodes(&s.knots_v, s.degree_v, c, d, n);
        let mut sum = 0.;
        for (u, wu) in us {
            let mut strip = 0.;
            for &(v, wv) in &vs {
                let (_, du, dv) = s.value_and_partials(u, v);
                strip += wv * norm(cross(du, dv));
            }
            sum += wu * strip;
        }
        sum
    };
    let mut prev = integrate(1, 4);
    for n in [8, 16, 32, 64, 128] {
        let next = integrate(1, n);
        if (prev - next).abs() < 1e-8 {
            let mut last = next;
            for m in [3, 7, 15] {
                let refined = integrate(m, n);
                if (last - refined).abs() < 1e-8 {
                    return Some(refined);
                }
                last = refined;
            }
            return None;
        }
        prev = next;
    }
    None
}
