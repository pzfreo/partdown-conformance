//! Visibility transitions of a whole circular edge on the far end of
//! a cylinder. All positions and normals come from Quiddity's STEP reader.
use quiddity::kernel::{
    Part,
    geom::{Curve, Surface, add, cross, dist, dot, norm, scale, sub},
    hlr::{self, ProjectionOrigin, View},
};
use std::f64::consts::PI;

pub struct Rim {
    pub edge: usize,
    pub intervals: Vec<(bool, Vec<[f64; 2]>)>,
    pub audit: serde_json::Value,
}

pub fn measure(p: &Part, view: &View, lines: &[(hlr::Projected, ProjectionOrigin)]) -> Option<Rim> {
    let axis = view.toward;
    if p.solids.len() != 1
        || !matches!(p.faces.len(), 3 | 7)
        || !p.solid_is_valid(0)
        || !p.solid_is_geometrically_valid(0)
    {
        return None;
    }
    let wall = p
        .faces
        .iter()
        .position(|f| matches!(f.surface, Surface::Cylinder { .. }))?;
    if p.faces
        .iter()
        .enumerate()
        .any(|(i, f)| i != wall && !matches!(f.surface, Surface::Plane { .. }))
    {
        return None;
    }
    let Surface::Cylinder { frame, radius } = &p.faces[wall].surface else {
        return None;
    };
    if !(1e-6..1. - 1e-6).contains(&dot(frame.z, axis).abs()) {
        return None;
    }
    let mut rims = vec![];
    for i in p.face_edges(wall) {
        let edge = &p.edges[i];
        if let Curve::Circle {
            frame: f,
            radius: r,
        } = &edge.curve
        {
            if edge.vertices.0 != edge.vertices.1
                || norm(cross(f.z, frame.z)) > 1e-10
                || (r - radius).abs() > 1e-9
                || norm(cross(sub(f.origin, frame.origin), frame.z)) > 1e-9
            {
                return None;
            }
            let cap = *p.edge_faces()[i].iter().find(|&&j| j != wall)?;
            rims.push((i, f.origin, cap));
        } else if p.edge_faces()[i].len() != 1 {
            return None;
        }
    }
    rims.sort_by(|a, b| dot(a.1, axis).total_cmp(&dot(b.1, axis)));
    let &[(edge, far, _), (_, near, cap)] = rims.as_slice() else {
        return None;
    };
    // Only refine an actual visibility split reported by HLR.
    let mut old = vec![];
    let mut seen = false;
    for (l, origin) in lines {
        if *origin != ProjectionOrigin::Edge(edge) {
            continue;
        }
        if l.visible {
            seen = true;
            continue;
        }
        let curve = l.exact.as_ref()?;
        let (a, b) = curve.range();
        old.extend([curve.at(a), curve.at(b)]);
    }
    if !seen || old.is_empty() {
        return None;
    }
    let curve = &p.edges[edge].curve;
    let q = curve.value(0.);
    let bore = dot(p.normal_at_point(wall, q)?, sub(q, far)) < 0.;
    if (bore && p.faces.len() != 7) || (!bore && p.faces.len() != 3) {
        return None;
    }
    let score = |t| -> Option<f64> {
        let q = curve.value(t);
        if !bore {
            // On a convex solid the rear rim is exposed exactly when
            // the adjacent wall faces the viewer.
            return Some(dot(p.normal_at_point(wall, q)?, axis));
        }
        // A straight bore is convex. A sightline from its far rim stays
        // inside the bore iff it reaches the near plane inside its opening.
        let (hits, grazing) = p.faces[cap].surface.ray_hits(q, axis, f64::INFINITY)?;
        let [s] = hits.as_slice() else { return None };
        if grazing {
            return None;
        }
        Some(radius - dist(near, add(q, scale(axis, *s))))
    };
    // The extreme azimuths along the transverse view direction
    // bracket one transition on each half-turn, even for a narrow slit.
    let start = curve.parameter(add(far, axis));
    let mut cuts = vec![];
    for a in [start, start + PI] {
        let (mut lo, mut hi) = (a, a + PI);
        let visible = score(lo)? > 0.;
        if (score(hi)? > 0.) == visible {
            return None;
        }
        for _ in 0..56 {
            let t = (lo + hi) / 2.;
            if (score(t)? > 0.) == visible {
                lo = t;
            } else {
                hi = t;
            }
        }
        cuts.push((lo + hi) / 2.);
    }
    let mut intervals = vec![];
    for (a, b) in [(cuts[0], cuts[1]), (cuts[1], cuts[0] + 2. * PI)] {
        let count = (((b - a) * (radius / 0.008).sqrt()).ceil() as usize).max(2);
        if count > 1000000 {
            return None;
        }
        let points = (0..=count)
            .map(|i| view.map(curve.value(a + (b - a) * i as f64 / count as f64)))
            .collect();
        intervals.push((score((a + b) / 2.)? > 0., points));
    }
    let ends = cuts
        .iter()
        .map(|&t| view.map(curve.value(t)))
        .collect::<Vec<_>>();
    let audit = serde_json::json!({"edge":edge,"bore":bore,"old_hidden_ends":old,"transitions":ends,"residual":[score(cuts[0])?,score(cuts[1])?],"toward":axis});
    Some(Rim {
        edge,
        intervals,
        audit,
    })
}
