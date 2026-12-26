//! Ray tests on two STEP trims with independently observed crossing errors.
use quiddity::kernel::{
    Part,
    classify::Classifier,
    geom::{Frame, Surface, V3, add, dot, norm, scale},
};
use std::f64::consts::{FRAC_PI_2, TAU};
pub(super) enum Patch {
    Quarter {
        face: usize,
        frame: Frame,
        major: f64,
        minor: f64,
    },
    HornUnion {
        face: usize,
        cylinder: Frame,
        radius: f64,
        lo: f64,
        hi: f64,
    },
}
impl Patch {
    pub(super) fn read(p: &Part) -> Option<Self> {
        if p.solids.len() != 1 {
            return None;
        }
        let (i, f) =
            p.faces.iter().enumerate().find(
                |(_, f)| matches!(f.surface,Surface::Torus{major,minor,..} if major<=minor),
            )?;
        let Surface::Torus {
            frame,
            major,
            minor,
        } = f.surface
        else {
            return None;
        };
        if major == minor && !f.reversed && p.faces.len() == 4 {
            let (j, c) = p
                .faces
                .iter()
                .enumerate()
                .find(|(_, s)| matches!(s.surface, Surface::Cylinder { .. }))?;
            let Surface::Cylinder {
                frame: cylinder,
                radius,
            } = c.surface
            else {
                return None;
            };
            let (a, b, lo, hi) = p.uv_bounds(j)?;
            if c.reversed || (b - a - TAU).abs() > 1e-8 {
                return None;
            }
            for (z, sense) in [(lo, -1.), (hi, 1.)] {
                if !p.faces.iter().enumerate().any(|(k, s)| {
                    let Surface::Plane { frame: g } = s.surface else {
                        return false;
                    };
                    (cylinder.to_local(g.origin)[2] - z).abs() < 1e-7
                        && p.face_normal(k, 0., 0.)
                            .is_some_and(|n| dot(n, cylinder.z) * sense > 1. - 1e-10)
                }) {
                    return None;
                }
            }
            return Some(Self::HornUnion {
                face: i,
                cylinder,
                radius,
                lo,
                hi,
            });
        }
        let (a, b, c, d) = p.uv_bounds(i)?;
        if major <= 0.
            || major >= minor
            || !f.reversed
            || f.loops.len() != 1
            || f.loops[0].edges.len() != 4
            || [a, c, b - FRAC_PI_2, d - FRAC_PI_2]
                .iter()
                .any(|x| x.abs() > 1e-9)
        {
            return None;
        }
        for j in p.face_edges(i) {
            for &q in &p.edges[j].samples {
                let [x, y, z] = frame.to_local(q);
                if x.min(y).min(z) < -1e-7
                    || ((x.hypot(y) - major).hypot(z) - minor).abs() > 1e-7
                    || x.min(y).min(z).min((z - minor).abs()) > 1e-7
                {
                    return None;
                }
            }
        }
        Some(Self::Quarter {
            face: i,
            frame,
            major,
            minor,
        })
    }
    pub(super) fn hits(&self, c: &Classifier, o: V3, d: V3) -> Option<Vec<(f64, usize)>> {
        let mut hits = vec![];
        for h in c.rays().trimmed_hits(o, d, f64::INFINITY)? {
            match *self {
                Self::Quarter { face, .. } if face == h.face => continue,
                Self::HornUnion {
                    face,
                    cylinder,
                    radius,
                    lo,
                    hi,
                } if face == h.face => {
                    let [x, y, z] = cylinder.to_local(add(o, scale(d, h.t)));
                    if z > lo + 1e-7 && z < hi - 1e-7 && x.hypot(y) < radius - 1e-7 {
                        continue;
                    }
                }
                _ => {}
            }
            hits.push((h.t, h.face));
        }
        if let Self::Quarter {
            face,
            frame,
            major: r,
            minor: m,
        } = *self
        {
            // Squared distance to the filled equatorial disk is convex on
            // a line. Its level m² contains the outer meridian for rho >= r.
            let p = frame.to_local(o);
            let v = frame.dir_to_local(d);
            let mid = -dot(p, v) / dot(v, v);
            let span = (r + m) / norm(v);
            let at = |t| add(p, scale(v, t));
            let gap = |t| {
                let [x, y, z] = at(t);
                (x.hypot(y) - r).max(0.).hypot(z) - m
            };
            let mut l = mid - span;
            let mut h = mid + span;
            for _ in 0..56 {
                let t = (l + h) / 2.;
                let [x, y, z] = at(t);
                let rho = x.hypot(y);
                let slope = z * v[2]
                    + if rho > r {
                        (1. - r / rho) * (x * v[0] + y * v[1])
                    } else {
                        0.
                    };
                if slope > 0. { h = t } else { l = t }
            }
            let min = (l + h) / 2.;
            if gap(min) < 0. {
                for mut out in [mid - span, mid + span] {
                    let mut inside = min;
                    for _ in 0..56 {
                        let t = (out + inside) / 2.;
                        if gap(t) > 0. { out = t } else { inside = t }
                    }
                    let t = (out + inside) / 2.;
                    let [x, y, z] = at(t);
                    if t > 0.
                        && x.min(y).min(z) >= -1e-10
                        && x.hypot(y) >= r - 1e-10
                        && gap(t).abs() < 1e-9
                    {
                        hits.push((t, face))
                    }
                }
            }
        }
        hits.sort_by(|a, b| a.0.total_cmp(&b.0));
        Some(hits)
    }
}
