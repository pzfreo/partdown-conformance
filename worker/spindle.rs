//! Read-only point tests for trimmed spindle surfaces in STEP.
//! The implicit torus quartic includes a second sheet. Use distances to
//! the observed outer patches instead of counting roots of that quartic.
use quiddity::kernel::{
    Part,
    classify::{ON_TOLERANCE, State},
    geom::{Curve, Frame, Surface, V3, dot, sub},
};
use std::f64::consts::{FRAC_PI_2, PI, TAU};

enum Patch {
    Flat(V3, V3),
    Barrel(Frame, f64, f64, f64),
    Round(Frame, f64, f64, f64, f64),
    Apple(Frame, f64, f64),
}

// Maximum dot product with a unit radial vector over the trimmed arc.
fn support(x: f64, y: f64, a: f64, b: f64) -> f64 {
    if (y.atan2(x) - a).rem_euclid(TAU) <= b - a {
        x.hypot(y)
    } else {
        let at = |u: f64| x * u.cos() + y * u.sin();
        at(a).max(at(b))
    }
}
impl Patch {
    fn gap(&self, p: V3) -> f64 {
        match *self {
            Self::Flat(o, n) => dot(sub(p, o), n),
            Self::Barrel(frame, r, a, b) => {
                let [x, y, _] = frame.to_local(p);
                support(x, y, a, b) - r
            }
            Self::Round(frame, r, f, a, b) => {
                let [x, y, z] = frame.to_local(p);
                // cos(v) >= 0 on this quarter, so maximize u first.
                support(support(x, y, a, b) - r, z, 0., FRAC_PI_2) - f
            }
            Self::Apple(frame, r, f) => {
                let [x, y, z] = frame.to_local(p);
                (x.hypot(y) - r).hypot(z) - f
            }
        }
    }
}

pub(super) struct Shell(Vec<Patch>);
impl Shell {
    pub(super) fn read(p: &Part) -> Option<Self> {
        if p.solids.len() != 1
            || !p.faces.iter().any(
                |f| matches!(f.surface,Surface::Torus{major,minor,..} if major>0. && major<minor),
            )
            || !p.solid_is_geometrically_valid(0)
        {
            return None;
        }
        let mut patches = Vec::new();
        let (mut planes, mut cylinders, mut rounds) = (0, 0, 0);
        for (i, f) in p.faces.iter().enumerate() {
            let [boundary] = f.loops.as_slice() else {
                return None;
            };
            if f.solid.is_none() {
                return None;
            }
            let (a, b, c, d) = p.uv_bounds(i)?;
            let patch = match f.surface {
                Surface::Plane { frame } => {
                    planes += 1;
                    Patch::Flat(frame.origin, p.face_normal(i, 0., 0.)?)
                }
                Surface::Cylinder { frame, radius } if !f.reversed && frame.direct() => {
                    cylinders += 1;
                    Patch::Barrel(frame, radius, a, b)
                }
                Surface::Torus {
                    frame,
                    major,
                    minor,
                } if !f.reversed && frame.direct() && major > 0. && major < minor => {
                    rounds += 1;
                    if p.faces.len() == 2 {
                        // A meridian cut through the axis. Both bounding
                        // arcs must run pole to pole on the outer sheet.
                        if boundary.edges.len() != 2 || (b - a - PI).abs() > 1e-8 {
                            return None;
                        }
                        let patch = Patch::Apple(frame, major, minor);
                        for &(j, _) in &boundary.edges {
                            let e = &p.edges[j];
                            let Curve::Circle { radius, .. } = e.curve else {
                                return None;
                            };
                            if (radius - minor).abs() > 1e-8 || e.samples.len() < 3 {
                                return None;
                            }
                            let pole = |q| {
                                let [x, y, z] = frame.to_local(q);
                                (x.hypot(y) < 1e-8).then_some(z)
                            };
                            if pole(e.start)? * pole(e.end)? >= 0.
                                || e.samples.iter().any(|&q| patch.gap(q).abs() > 1e-8)
                            {
                                return None;
                            }
                        }
                        patch
                    } else {
                        if c.abs() > 1e-9 || (d - FRAC_PI_2).abs() > 1e-9 {
                            return None;
                        }
                        Patch::Round(frame, major, minor, a, b)
                    }
                }
                _ => return None,
            };
            if matches!(patch, Patch::Barrel(..) | Patch::Round(..)) {
                // Rectangular parameter trims only. Both a meridian
                // and a latitude can be split at the angular seam.
                if boundary.edges.len() != 4 || b <= a || b - a > TAU + 1e-8 {
                    return None;
                }
                let domain = p.domain(i)?;
                for u in 1..=3 {
                    for v in 1..=3 {
                        if !domain
                            .contains(a + (b - a) * u as f64 / 4., c + (d - c) * v as f64 / 4.)
                        {
                            return None;
                        }
                    }
                }
                for &(j, _) in &boundary.edges {
                    let e = &p.edges[j];
                    if !matches!(e.curve, Curve::Line { .. } | Curve::Circle { .. })
                        || e.samples.len() < 2
                    {
                        return None;
                    }
                    for &q in &e.samples {
                        let (u, v) = f.surface.parameters(q, None)?;
                        let distance =
                            |s, t| quiddity::kernel::geom::dist(q, f.surface.value(s, t));
                        if distance(a, v)
                            .min(distance(b, v))
                            .min(distance(u, c))
                            .min(distance(u, d))
                            > 1e-8
                        {
                            return None;
                        }
                    }
                }
            }
            patches.push(patch);
        }
        if planes == 1 && rounds == 1 && cylinders == 0 {
            let (frame, n, o) = match (&patches[0], &patches[1]) {
                (Patch::Flat(o, n), Patch::Apple(f, ..))
                | (Patch::Apple(f, ..), Patch::Flat(o, n)) => (f, n, o),
                _ => return None,
            };
            if dot(*n, frame.z).abs() > 1e-9 || dot(*n, sub(frame.origin, *o)).abs() > 1e-8 {
                return None;
            }
            let i = usize::from(matches!(patches[0], Patch::Flat(..)));
            let (a, b, _, _) = p.uv_bounds(i)?;
            if dot(*n, sub(p.faces[i].surface.value((a + b) / 2., 0.), *o)) >= 0. {
                return None;
            }
        } else if !((planes, cylinders, rounds) == (2, 1, 1)
            || (rounds >= 3 && cylinders == 2 * rounds && planes == rounds + 2))
        {
            return None;
        }
        // Reject samples outside any proposed supporting half-space.
        let reader = Self(patches);
        for e in &p.edges {
            for &q in e
                .samples
                .iter()
                .step_by((e.samples.len() / 16).max(1))
                .chain([&e.start, &e.end])
            {
                if reader.gap(q).abs() > 1e-8 {
                    return None;
                }
            }
        }
        Some(reader)
    }
    fn gap(&self, p: V3) -> f64 {
        self.0
            .iter()
            .map(|s| s.gap(p))
            .fold(f64::NEG_INFINITY, f64::max)
    }
    pub(super) fn classify(&self, p: V3) -> Option<State> {
        let gap = self.gap(p);
        if gap.abs() <= ON_TOLERANCE || !gap.is_finite() {
            return None;
        }
        Some(if gap > 0. { State::Out } else { State::In })
    }
}
