//! Read-only quadrature of a full-turn STEP face bounded by a repeated
//! meridian, a latitude and a pole. No primitive or judge inputs.
use quiddity::kernel::{
    Part,
    geom::{Surface, V3, add, cross, dist, dot, norm, scale, sub},
    nurbs::{NurbsSurface, breaks},
};

// Eight-point Gauss-Legendre rule on each subdivided knot interval.
pub(super) fn nodes(knots: &[f64], degree: usize, lo: f64, hi: f64, n: usize) -> Vec<(f64, f64)> {
    let mut out = Vec::new();
    for span in breaks(knots, degree).windows(2) {
        let l = lo.max(span[0]);
        let r = hi.min(span[1]);
        if r <= l {
            continue;
        }
        let h = (r - l) / (2. * n as f64);
        for i in 0..n {
            let mid = l + (2 * i + 1) as f64 * h;
            for (x, w) in [
                (0.1834346424956498, 0.3626837833783620),
                (0.5255324099163290, 0.3137066458778873),
                (0.7966664774136267, 0.2223810344533745),
                (0.9602898564975363, 0.1012285362903763),
            ] {
                out.extend([(mid - x * h, w * h), (mid + x * h, w * h)]);
            }
        }
    }
    out
}

fn integrate(s: &NurbsSurface, lo: f64, hi: f64, n: usize) -> [f64; 2] {
    let (a, b, _, _) = s.domain();
    let vs = nodes(&s.knots_v, s.degree_v, lo, hi, n);
    let mut sum = [0.; 2];
    for (u, wu) in nodes(&s.knots_u, s.degree_u, a, b, n) {
        for &(v, wv) in &vs {
            let (q, du, dv) = s.value_and_partials(u, v);
            let normal = cross(du, dv);
            sum[0] += wu * wv * norm(normal);
            sum[1] += wu * wv * dot(q, normal);
        }
    }
    sum
}

pub(super) fn limits(p: &Part, i: usize) -> Option<(&NurbsSurface, f64, f64)> {
    let face = &p.faces[i];
    let Surface::Freeform {
        kind: "REVOLUTION",
        surface: s,
    } = &face.surface
    else {
        return None;
    };
    let [boundary] = face.loops.as_slice() else {
        return None;
    };
    let uses = &boundary.edges;
    if !(3..=4).contains(&uses.len()) || p.integration_refused(i) || p.net_refusal(i).is_some() {
        return None;
    }
    let &(seam, _) = uses
        .iter()
        .find(|&&(e, sense)| uses.contains(&(e, !sense)))?;
    let (a, b, c, d) = s.domain();
    let e = &p.edges[seam];
    let mut bounds = [s.invert(e.start, None).1, s.invert(e.end, None).1];
    bounds.sort_by(f64::total_cmp);
    let [lo, hi] = bounds;
    if !(lo >= c && hi <= d && hi - lo > 1e-9) {
        return None;
    }
    let collapsed = |v| dist(s.value(a, v), s.value((a + b) / 2., v)) < 1e-9;
    let rim = match (collapsed(lo), collapsed(hi)) {
        (true, false) => hi,
        (false, true) => lo,
        _ => return None,
    };
    // The seam must follow the closed parameter boundary. All other
    // boundary samples must belong to a single latitude.
    for j in 0..=8 {
        let v = lo + (hi - lo) * j as f64 / 8.;
        if dist(s.value(a, v), s.value(b, v)) > 1e-9 {
            return None;
        }
    }
    for j in p.face_edges(i) {
        let samples = &p.edges[j].samples;
        if samples.len() < 2 {
            return None;
        }
        for &q in samples
            .iter()
            .step_by((samples.len() / 16).max(1))
            .chain(samples.last())
        {
            let (u, v) = s.invert(q, None);
            let on = if j == seam {
                s.value(a, v)
            } else {
                s.value(u, rim)
            };
            if dist(on, q) > 1e-8 {
                return None;
            }
        }
    }
    Some((s, lo, hi))
}
fn pole(p: &Part, i: usize) -> Option<[f64; 2]> {
    let (s, lo, hi) = limits(p, i)?;
    let mut prev = integrate(s, lo, hi, 1);
    for n in [2, 4, 8] {
        let next = integrate(s, lo, hi, n);
        if (0..2).all(|k| (prev[k] - next[k]).abs() <= 1e-10) {
            return Some(next);
        }
        prev = next;
    }
    None
}
pub fn fallback(p: &Part, solid: usize) -> Option<(f64, f64)> {
    if !p.solid_is_valid(solid)
        || !p.solid_is_geometrically_valid(solid)
        || p.solid_volume_refused(solid)
    {
        return None;
    }
    let (mut flux, mut area) = (0., 0.);
    let mut missing = false;
    for &i in &p.solids[solid].faces {
        let [a, f] = match p.face_mass(i) {
            Some(m) => m,
            None => {
                missing = true;
                pole(p, i)?
            }
        };
        if !a.is_finite() || a <= 0. || !f.is_finite() {
            return None;
        }
        area += a;
        flux += if p.faces[i].reversed { -f } else { f };
    }
    (missing && flux > 0. && flux.is_finite() && area.is_finite()).then_some((flux / 3., area))
}

// For a homogeneous polynomial of degree k, div(x f) = (3+k) f.
// Integrate about a nearby origin to limit cancellation.
pub(super) const PAIRS: [(usize, usize); 6] = [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)];
pub(super) type Terms = [f64; 10];
pub type Moments = (f64, V3, [[f64; 3]; 3]);

fn face_integrals(p: &Part, i: usize, origin: V3, n: usize) -> Option<Terms> {
    let face = &p.faces[i];
    let mut totals = [0.; 10];
    let (us, vs) = match &face.surface {
        Surface::Plane { .. } => {
            let m = p.face_moments(i)?;
            let x = sub(m.centroid, origin);
            let flux = dot(x, m.area_vector);
            totals[0] = flux / 3.;
            for j in 0..3 {
                totals[1 + j] = flux * x[j] / 4.;
            }
            for (k, (a, b)) in PAIRS.into_iter().enumerate() {
                totals[4 + k] = flux * (m.second_moments[a][b] / m.area + x[a] * x[b]) / 5.;
            }
            return Some(totals);
        }
        Surface::Freeform { surface: s, .. } => {
            let (lo, hi) = if let Some((_, lo, hi)) = limits(p, i) {
                (lo, hi)
            } else {
                // Only a validated full-turn companion band with native area.
                super::pole_points::Sections::read(p)?;
                p.face_mass(i)?;
                if p.integration_refused(i) || p.net_refusal(i).is_some() {
                    return None;
                }
                let (_, _, lo, hi) = p.uv_bounds(i)?;
                (lo, hi)
            };
            let (a, b, _, _) = s.domain();
            (
                nodes(&s.knots_u, s.degree_u, a, b, n),
                nodes(&s.knots_v, s.degree_v, lo, hi, n),
            )
        }
        Surface::Torus { .. } => {
            let (a, b, c, d) = p.uv_bounds(i)?;
            if (b - a - std::f64::consts::TAU).abs() > 1e-8 || face.loops.len() != 1 {
                return None;
            }
            (nodes(&[a, b], 0, a, b, n), nodes(&[c, d], 0, c, d, n))
        }
        _ => return None,
    };
    let mut area = 0.;
    for (u, wu) in us {
        for &(v, wv) in &vs {
            let x = sub(face.surface.value(u, v), origin);
            let (du, dv) = face.surface.partials(u, v);
            let da = scale(cross(du, dv), wu * wv);
            area += norm(da);
            let flux = dot(x, da) * if face.reversed { -1. } else { 1. };
            totals[0] += flux / 3.;
            for j in 0..3 {
                totals[1 + j] += flux * x[j] / 4.;
            }
            for (k, (a, b)) in PAIRS.into_iter().enumerate() {
                totals[4 + k] += flux * x[a] * x[b] / 5.;
            }
        }
    }
    if let Some([native, _]) = p.face_mass(i)
        && (native - area).abs() > 1e-8
    {
        return None;
    }
    Some(totals)
}
pub fn moments(p: &Part, solid: usize) -> Option<Moments> {
    let (expected, _) = fallback(p, solid)?;
    let bounds = p.solid_bounds(solid);
    let origin = scale(add(bounds.min, bounds.max), 0.5);
    let mut total = [0.; 10];
    for &i in &p.solids[solid].faces {
        let mut prev = face_integrals(p, i, origin, 2)?;
        let mut accepted = None;
        for n in [4, 8, 16] {
            let next = face_integrals(p, i, origin, n)?;
            if (0..10).all(|k| (next[k] - prev[k]).abs() <= 1e-10 * next[k].abs().max(1.)) {
                accepted = Some(next);
                break;
            }
            prev = next;
        }
        for (t, x) in total.iter_mut().zip(accepted?) {
            *t += x;
        }
    }
    let volume = total[0];
    if volume <= 0. || (volume - expected).abs() > 1e-8 {
        return None;
    }
    finish(total, origin)
}

pub(super) fn finish(total: Terms, origin: V3) -> Option<Moments> {
    let volume = total[0];
    if !(volume > 0. && volume.is_finite()) {
        return None;
    }
    let center = scale([total[1], total[2], total[3]], 1. / volume);
    let mut tensor = [[0.; 3]; 3];
    for (k, (a, b)) in PAIRS.into_iter().enumerate() {
        let term = total[4 + k] - volume * center[a] * center[b];
        if a == b {
            for j in 0..3 {
                if j != a {
                    tensor[j][j] += term;
                }
            }
        } else {
            tensor[a][b] = -term;
            tensor[b][a] = -term;
        }
    }
    if !(0..3).all(|j| tensor[j][j] > 0. && tensor[j].iter().all(|x| x.is_finite())) {
        return None;
    }
    Some((volume, add(origin, center), tensor))
}
