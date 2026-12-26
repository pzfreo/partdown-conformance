//! Membership in a single solid with two full-turn bands and a pole.
//! Measure a horizontal section directly on Quiddity's STEP surfaces.
use super::pole_mass;
use quiddity::kernel::{
    Part,
    classify::{ON_TOLERANCE, State},
    geom::{Surface, V3, add, cross, dist, dot, norm, scale, sub, unit},
};
struct Band<'a> {
    surface: &'a Surface,
    u: [f64; 2],
    v: [f64; 2],
    h: [f64; 2],
}
pub(super) struct Sections<'a> {
    origin: V3,
    axis: V3,
    bands: Vec<Band<'a>>,
}
impl<'a> Sections<'a> {
    fn coordinates(&self, q: V3) -> (f64, V3) {
        let delta = sub(q, self.origin);
        let h = dot(delta, self.axis);
        (h, sub(delta, scale(self.axis, h)))
    }
    pub(super) fn read(p: &'a Part) -> Option<Self> {
        if p.solids.len() != 1 || !(2..=3).contains(&p.faces.len()) {
            return None;
        }
        let (s, l, r) = (0..p.faces.len()).find_map(|i| pole_mass::limits(p, i))?;
        if !p.solid_is_valid(0) || !p.solid_is_geometrically_valid(0) {
            return None;
        }
        let (a, b, _, _) = s.domain();
        let (tip, rim) = if dist(s.value(a, l), s.value((a + b) / 2., l)) < 1e-9 {
            (l, r)
        } else {
            (r, l)
        };
        let origin = s.value(a, tip);
        let center = scale(add(s.value(a, rim), s.value((a + b) / 2., rim)), 0.5);
        let axis = unit(sub(center, origin))?;
        let mut result = Self {
            origin,
            axis,
            bands: vec![],
        };
        let mut base = None;
        for (i, f) in p.faces.iter().enumerate() {
            let [boundary] = f.loops.as_slice() else {
                return None;
            };
            let uses = &boundary.edges;
            let (u0, u1, v0, v1) = p.uv_bounds(i)?;
            let u = match &f.surface {
                Surface::Plane { .. } if uses.len() == 1 && base.is_none() => {
                    if dot(p.face_normal(i, 0., 0.)?, axis) < 1. - 1e-12 {
                        return None;
                    }
                    base = Some(result.coordinates(p.edges[uses[0].0].start));
                    continue;
                }
                Surface::Freeform {
                    kind: "REVOLUTION" | "BSPLINE",
                    surface,
                } => {
                    let (a, b, _, _) = surface.domain();
                    [a, b]
                }
                Surface::Torus { major, minor, .. } if major > minor => [u0, u1],
                _ => return None,
            };
            let &(seam, _) = uses.iter().find(|&&(j, d)| uses.contains(&(j, !d)))?;
            let edge = &p.edges[seam];
            let value = |v| f.surface.value(u[0], v);
            let (first, last) = (value(v0), value(v1));
            if !(3..=4).contains(&uses.len())
                || dist(first, edge.start).min(dist(first, edge.end)) > 1e-8
                || dist(last, edge.start).min(dist(last, edge.end)) > 1e-8
            {
                return None;
            }
            let h0 = result.coordinates(first).0;
            let h1 = result.coordinates(last).0;
            let (v, h) = if h0 < h1 {
                ([v0, v1], [h0, h1])
            } else {
                ([v1, v0], [h1, h0])
            };
            if h[1] - h[0] < 2. * ON_TOLERANCE {
                return None;
            }
            // Check monotone heights, closed turns and circular sections.
            let mut prev = f64::NEG_INFINITY;
            for j in 0..=32 {
                let t = v[0] + (v[1] - v[0]) * j as f64 / 32.;
                let (z, d) = result.coordinates(value(t));
                if z <= prev || dist(value(t), f.surface.value(u[1], t)) > 1e-8 {
                    return None;
                }
                prev = z;
                for k in 1..16 {
                    let (zz, dd) = result
                        .coordinates(f.surface.value(u[0] + (u[1] - u[0]) * k as f64 / 16., t));
                    if (zz - z).abs() > 1e-8 || (norm(dd) - norm(d)).abs() > 1e-5 {
                        return None;
                    }
                }
            }
            for &(j, _) in uses {
                if j == seam {
                    continue;
                }
                let e = &p.edges[j];
                if dist(e.start, e.end) > 1e-8
                    || e.samples.iter().any(|&q| {
                        let z = result.coordinates(q).0;
                        (z - h[0]).abs().min((z - h[1]).abs()) > 1e-8
                    })
                {
                    return None;
                }
            }
            result.bands.push(Band {
                surface: &f.surface,
                u,
                v,
                h,
            });
        }
        result.bands.sort_by(|x, y| x.h[0].total_cmp(&y.h[0]));
        if let [cap] = result.bands.as_slice() {
            let (z, d) = base?;
            let radius = norm(result.coordinates(cap.surface.value(cap.u[0], cap.v[1])).1);
            return (cap.h[0].abs() < 1e-8
                && (cap.h[1] - z).abs() < 1e-8
                && (radius - norm(d)).abs() < 1e-8)
                .then_some(result);
        }
        let [top, bottom] = result.bands.as_slice() else {
            return None;
        };
        let radius =
            |b: &Band, k: usize| norm(result.coordinates(b.surface.value(b.u[0], b.v[k])).1);
        let (z, d) = base.unwrap_or((bottom.h[1], [0.; 3]));
        if top.h[0].abs() > 1e-8
            || (top.h[1] - bottom.h[0]).abs() > 1e-8
            || (radius(top, 1) - radius(bottom, 0)).abs() > 1e-8
            || (bottom.h[1] - z).abs() > 1e-8
            || (radius(bottom, 1) - norm(d)).abs() > 1e-8
        {
            return None;
        }
        Some(result)
    }
    pub(super) fn classify(&self, p: V3) -> Option<State> {
        let (z, d) = self.coordinates(p);
        let end = self.bands.last()?.h[1];
        if z < -ON_TOLERANCE || z > end + ON_TOLERANCE {
            return Some(State::Out);
        }
        if z <= ON_TOLERANCE || z >= end - ON_TOLERANCE {
            return None;
        }
        let b = self.bands.iter().find(|b| z <= b.h[1])?;
        let [mut lo, mut hi] = b.v;
        for _ in 0..48 {
            let v = (lo + hi) / 2.;
            if self.coordinates(b.surface.value(b.u[0], v)).0 < z {
                lo = v
            } else {
                hi = v
            }
        }
        let at = |u| self.coordinates(b.surface.value(u, lo));
        let mut radius = norm(at(b.u[0]).1);
        // A polynomial spline approximation can vary slightly in radius.
        // Evaluate the actual azimuth instead of treating it as a circle.
        if let Surface::Freeform {
            kind: "BSPLINE", ..
        } = b.surface
        {
            let [mut a, mut c] = b.u;
            let x = unit(at(a).1)?;
            let mut y = cross(self.axis, x);
            if dot(y, at(a + (c - a) / 4.).1) < 0. {
                y = scale(y, -1.)
            }
            let angle = |v| dot(y, v).atan2(dot(x, v)).rem_euclid(std::f64::consts::TAU);
            for _ in 0..48 {
                let m = (a + c) / 2.;
                if angle(at(m).1) < angle(d) {
                    a = m
                } else {
                    c = m
                }
            }
            let (h, q) = at((a + c) / 2.);
            if (h - z).abs() > 1e-8 || dist(unit(q)?, unit(d)?) > 1e-8 {
                return None;
            }
            radius = norm(q);
        }
        let delta = norm(d) - radius;
        if delta.abs() <= ON_TOLERANCE {
            return None;
        }
        Some(if delta < 0. { State::In } else { State::Out })
    }
}

pub(super) fn measured(sections: Option<&Sections<'_>>, p: V3, native: State) -> State {
    match native {
        State::On => State::On,
        _ => sections.and_then(|s| s.classify(p)).unwrap_or(native),
    }
}
