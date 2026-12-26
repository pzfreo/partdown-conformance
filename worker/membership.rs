//! Membership on closed STEP solids, using Quiddity surface intersections.
#[path = "annulus.rs"]
pub(crate) mod annulus;
use quiddity::kernel::{
    Part,
    classify::{Classifier, ON_TOLERANCE, State},
    geom::{Surface, V3, add, dist, dot, scale, unit},
};
use std::f64::consts::TAU;
fn wrap(x: f64, center: f64) -> f64 {
    x - TAU * ((x - center) / TAU).round()
}

// Unwrap the sampled edge trace across periodic seams. Membership uses
// the even-odd rule in this chart. Near an ambiguous crossing discard
// the ray and measure in another direction.
struct Trim {
    points: Vec<[f64; 2]>,
    periodic: [bool; 2],
    center: [f64; 2],
}
impl Trim {
    fn read(s: &Surface, points: impl Iterator<Item = V3>) -> Option<Self> {
        let (a, b) = s.periodic();
        let periodic = [a, b];
        let mut path: Vec<[f64; 2]> = Vec::new();
        for q in points {
            let (u, v) = s.parameters(q, None)?;
            let mut uv = [u, v];
            if let Some(prev) = path.last() {
                for i in 0..2 {
                    if periodic[i] {
                        uv[i] = wrap(uv[i], prev[i]);
                    }
                }
            }
            path.push(uv);
        }
        let mut center = [0.; 2];
        for i in 0..2 {
            if (path.first()?[i] - path.last()?[i]).abs() > 1e-6 {
                return None;
            }
            let lo = path.iter().map(|p| p[i]).fold(f64::INFINITY, f64::min);
            let hi = path.iter().map(|p| p[i]).fold(f64::NEG_INFINITY, f64::max);
            if periodic[i] && hi - lo > TAU + 1e-7 {
                return None;
            }
            center[i] = (lo + hi) / 2.;
        }
        Some(Self {
            points: path,
            periodic,
            center,
        })
    }
    fn inside(&self, mut p: [f64; 2]) -> Option<bool> {
        for i in 0..2 {
            if self.periodic[i] {
                p[i] = wrap(p[i], self.center[i])
            }
        }
        let [x, y] = p;
        let mut parity = false;
        for edge in self.points.windows(2) {
            let [a, b] = edge[0];
            let [c, d] = edge[1];
            if (b > y) != (d > y) {
                let x0 = a + (y - b) * (c - a) / (d - b);
                if (x0 - x).abs() < 1e-4 {
                    return None;
                }
                parity ^= x < x0;
            }
        }
        Some(parity)
    }
}
enum Mode {
    Constraints,
    NativeLines,
    Quarter(super::torus_hits::Patch),
    Trimmed(Vec<(Vec<Trim>, bool)>),
    Turned,
    RoundedRevolution,
}
pub(super) struct Reader<'a> {
    part: &'a Part,
    reach: f64,
    mode: Mode,
}
impl<'a> Reader<'a> {
    pub(super) fn read(part: &'a Part) -> Option<Self> {
        let mut counts = [0; 7];
        for f in &part.faces {
            let k = match f.surface {
                Surface::Plane { .. } => 0,
                Surface::Cylinder { .. } => 1,
                Surface::Sphere { .. } => 2,
                Surface::Torus { .. } => 3,
                Surface::Cone { .. } => 4,
                Surface::Freeform {
                    kind: "BSPLINE", ..
                } => 5,
                Surface::Freeform {
                    kind: "REVOLUTION", ..
                } => 6,
                _ => return None,
            };
            counts[k] += 1;
        }
        let mode = match counts {
            [0, 1, 1, 0, 0, 0, 0] if part.faces.iter().all(|f| !f.reversed) => Mode::Constraints,
            [2, 2, 0, 0, 0, 0, 0]
                if part
                    .faces
                    .iter()
                    .filter(|f| matches!(f.surface, Surface::Cylinder { .. }) && f.reversed)
                    .count()
                    == 1
                    && part
                        .faces
                        .iter()
                        .filter(|f| matches!(f.surface, Surface::Plane { .. }))
                        .all(|f| f.loops.len() == 2) =>
            {
                Mode::Constraints
            }
            [9, 3, 0, 1, 0, 0, 0] => Mode::Quarter(super::torus_hits::Patch::read(part)?),
            [planes, 0, 0, rounds, 0, 0, bands] if planes > 0 && rounds > 0 && bands > 0 => {
                Mode::RoundedRevolution
            }
            [2, 0, 0, 0, 0, 0, 4] => Mode::NativeLines,
            [1, 1, 1, 2, 0, 0, 0] => Mode::Turned,
            [15, 24, 0, 12, 0, 0, 0] | [4, 0, 0, 1, 4, 0, 0] | [0, 0, 0, 2, 0, 2, 0] => {
                let rings = counts[5] > 0;
                let mut trims = Vec::new();
                for (i, f) in part.faces.iter().enumerate() {
                    let mut loops = Vec::new();
                    if !matches!(f.surface, Surface::Freeform { .. }) {
                        for l in &f.loops {
                            let mut points = Vec::new();
                            for &(j, sense) in &l.edges {
                                if rings && part.edge_faces()[j].len() == 1 {
                                    continue;
                                }
                                let e = &part.edges[j];
                                if sense {
                                    points.extend(e.samples.iter().copied())
                                } else {
                                    points.extend(e.samples.iter().rev().copied())
                                }
                            }
                            if !points.is_empty() {
                                loops.push(Trim::read(&f.surface, points.into_iter())?)
                            }
                        }
                        if loops.is_empty() {
                            return None;
                        }
                    } else {
                        // Each joining spline must cover its full rectangular
                        // parameter domain. Never extend a trimmed patch.
                        let Surface::Freeform { surface, .. } = &f.surface else {
                            return None;
                        };
                        let (a, b, c, d) = surface.domain();
                        let (u0, u1, v0, v1) = part.uv_bounds(i)?;
                        if f.loops.len() != 1
                            || f.loops[0].edges.len() != 4
                            || [a - u0, b - u1, c - v0, d - v1]
                                .iter()
                                .any(|t| t.abs() > 1e-7)
                        {
                            return None;
                        }
                        for j in part.face_edges(i) {
                            let samples = &part.edges[j].samples;
                            if samples.len() < 2 {
                                return None;
                            }
                            for &q in samples.iter().step_by((samples.len() / 12).max(1)) {
                                let (u, v) = surface.invert(q, None);
                                if (u - a)
                                    .abs()
                                    .min((u - b).abs())
                                    .min((v - c).abs())
                                    .min((v - d).abs())
                                    > 1e-6
                                {
                                    return None;
                                }
                            }
                        }
                    }
                    trims.push((loops, rings));
                }
                Mode::Trimmed(trims)
            }
            _ => return None,
        };
        // Apply structural checks in addition to face type counts.
        if part.faces.iter().any(|f| f.solid.is_none()) {
            return None;
        }
        if counts[4] == 0 && part.solids.len() != 1 {
            return None;
        }
        if matches!(mode, Mode::Constraints) && counts[1] == 2 {
            let (axis, center) = part.faces.iter().find_map(|f| match f.surface {
                Surface::Cylinder { frame, .. } => Some((frame.z, frame.origin)),
                _ => None,
            })?;
            for (i, f) in part.faces.iter().enumerate() {
                match f.surface {
                    Surface::Cylinder { frame, .. } => {
                        let (a, b, _, _) = part.uv_bounds(i)?;
                        let [x, y, _] = frame.to_local(center);
                        if (b - a - TAU).abs() > 1e-8
                            || x.hypot(y) > 1e-8
                            || dot(frame.z, axis).abs() < 1. - 1e-10
                        {
                            return None;
                        }
                    }
                    Surface::Plane { frame } if dot(frame.z, axis).abs() > 1. - 1e-10 => {}
                    _ => return None,
                }
            }
        }
        if matches!(mode, Mode::Turned | Mode::RoundedRevolution) {
            // Closed latitudes and a single repeated meridian per band.
            for (i, f) in part.faces.iter().enumerate() {
                if matches!(f.surface, Surface::Plane { .. }) {
                    // Planar holes are tested against the face domain.
                    if matches!(mode, Mode::Turned) && f.loops.len() != 1 {
                        return None;
                    }
                    continue;
                }
                let [l] = f.loops.as_slice() else { return None };
                let (a, b, c, d) = part.uv_bounds(i)?;
                if matches!(f.surface, Surface::Freeform { .. }) {
                    // A spline revolution can span a non-angular parameter
                    // interval. Its two seam traces must still coincide.
                    for v in [c, (c + d) / 2., d] {
                        if dist(f.surface.value(a, v), f.surface.value(b, v)) > 1e-8 {
                            return None;
                        }
                    }
                } else if (b - a - TAU).abs() > 1e-8 {
                    return None;
                }
                let &(seam, _) = l.edges.iter().find(|&&(j, s)| l.edges.contains(&(j, !s)))?;
                for &(j, _) in &l.edges {
                    if j == seam {
                        continue;
                    }
                    let e = &part.edges[j];
                    if dist(e.start, e.end) > 1e-8 {
                        return None;
                    }
                    if matches!(f.surface, Surface::Freeform { .. }) {
                        let quiddity::kernel::geom::Curve::Circle { frame, radius } = e.curve else {
                            return None;
                        };
                        // Check the circle in 3D. Parameter inversion can
                        // select the wrong branch next to the periodic seam.
                        if ![c, d].into_iter().any(|v| {
                            (0..8).all(|k| {
                                let u = a + (b - a) * k as f64 / 8.;
                                let [x, y, z] = frame.to_local(f.surface.value(u, v));
                                z.abs() < 1e-8 && (x.hypot(y) - radius).abs() < 1e-8
                            })
                        }) {
                            return None;
                        }
                        continue;
                    }
                    for &q in &e.samples {
                        let (u, _) = f.surface.parameters(q, None)?;
                        if dist(q, f.surface.value(u, c)).min(dist(q, f.surface.value(u, d))) > 1e-8
                        {
                            return None;
                        }
                    }
                }
            }
        }
        if part.solids.is_empty()
            || !(0..part.solids.len()).all(|i| annulus::valid(part, i))
        {
            return None;
        }
        Some(Self {
            part,
            reach: 2. * part.bounds().diagonal() + 1.,
            mode,
        })
    }
    fn parity(&self, c: &Classifier, p: V3, d: V3) -> Option<bool> {
        let mut crossings = vec![];
        if let Mode::Quarter(patch) = &self.mode {
            for (t, i) in patch.hits(c, p, d)? {
                let q = add(p, scale(d, t));
                crossings.push((t, dot(self.part.normal_at_point(i, q)?, d)));
            }
        } else if matches!(self.mode, Mode::NativeLines) {
            for hit in c.rays().clean_hits(p, d, self.reach)? {
                let q = add(p, scale(d, hit.t));
                crossings.push((hit.t, dot(self.part.normal_at_point(hit.face, q)?, d)));
            }
        } else {
            for (i, f) in self.part.faces.iter().enumerate() {
                let s = &f.surface;
                if let Surface::Freeform { surface, .. } = s {
                    let (hits, grazing) = surface.ray_hits(p, d, self.reach);
                    if grazing {
                        return None;
                    }
                    for (t, u, v) in hits {
                        if matches!(self.mode, Mode::RoundedRevolution) {
                            let (a, b, lo, hi) = self.part.uv_bounds(i)?;
                            if u < a || u > b || v < lo || v > hi {
                                continue;
                            }
                        }
                        crossings.push((t, dot(self.part.face_normal(i, u, v)?, d)))
                    }
                    continue;
                }
                let (hits, grazing) = s.ray_hits(p, d, self.reach)?;
                if grazing {
                    return None;
                }
                for t in hits {
                    let q = add(p, scale(d, t));
                    let (u, v) = s.parameters(q, None)?;
                    if dist(s.value(u, v), q) > 1e-7 {
                        continue;
                    }
                    let inside = match &self.mode {
                        Mode::Trimmed(faces) => {
                            let (loops, complement) = &faces[i];
                            let mut inside = *complement;
                            for l in loops {
                                inside ^= l.inside([u, v])?;
                            }
                            inside
                        }
                        Mode::Turned | Mode::RoundedRevolution => {
                            if matches!(s, Surface::Plane { .. }) {
                                self.part.domain(i)?.contains(u, v)
                            } else {
                                let (_, _, a, b) = self.part.uv_bounds(i)?;
                                let v = if s.periodic().1 {
                                    wrap(v, (a + b) / 2.)
                                } else {
                                    v
                                };
                                v >= a && v <= b
                            }
                        }
                        _ => return None,
                    };
                    if inside {
                        crossings.push((t, dot(self.part.face_normal(i, u, v)?, d)))
                    }
                }
            }
        }
        crossings.sort_by(|a, b| a.0.total_cmp(&b.0));
        // Starting in empty space, entrances and exits must alternate.
        let mut inside = false;
        let mut prev = f64::INFINITY;
        for (t, cosine) in crossings.into_iter().rev() {
            if prev - t < ON_TOLERANCE
                || t < ON_TOLERANCE
                || cosine.abs() < 1e-6
                || (cosine > 0.) == inside
            {
                return None;
            }
            inside = !inside;
            prev = t;
        }
        Some(inside)
    }
    pub(super) fn side(&self, c: &Classifier, p: V3) -> Option<State> {
        if matches!(self.mode, Mode::Constraints) {
            let mut gap = f64::NEG_INFINITY;
            for (i, f) in self.part.faces.iter().enumerate() {
                let delta = match f.surface {
                    Surface::Plane { frame } => dot(
                        quiddity::kernel::geom::sub(p, frame.origin),
                        self.part.face_normal(i, 0., 0.)?,
                    ),
                    Surface::Sphere { frame, radius } => dist(p, frame.origin) - radius,
                    Surface::Cylinder { frame, radius } => {
                        let [x, y, _] = frame.to_local(p);
                        (x.hypot(y) - radius) * if f.reversed { -1. } else { 1. }
                    }
                    _ => return None,
                };
                gap = gap.max(delta);
            }
            return (gap.abs() > ON_TOLERANCE).then_some(if gap > 0. {
                State::Out
            } else {
                State::In
            });
        }
        // The native trimmer can count the unused continuation of a
        // revolution behind a fillet. Recheck only in the torus slab.
        if matches!(self.mode, Mode::RoundedRevolution)
            && !self.part.faces.iter().any(|f| match f.surface {
                Surface::Torus { frame, minor, .. } => frame.to_local(p)[2].abs() <= minor,
                _ => false,
            })
        {
            return None;
        }
        // Golden-angle directions on a hemisphere. Both halves of a
        // line must agree before it contributes one observation.
        let mut counts = [0; 2];
        for i in 0..12 {
            let z = (i as f64 + 0.5) / 12.;
            let t = i as f64 * 2.399963229728653;
            let r = (1. - z * z).sqrt();
            let d = unit([r * t.cos(), r * t.sin(), z])?;
            if let Some(a) = self.parity(c, p, d)
                && Some(a) == self.parity(c, p, scale(d, -1.))
            {
                counts[a as usize] += 1;
                if counts[a as usize] >= 3 && counts[!a as usize] == 0 {
                    break;
                }
            }
        }
        match counts {
            [a, b] if a >= b + 2 => Some(State::Out),
            [a, b] if b >= a + 2 => Some(State::In),
            _ => None,
        }
    }
}
