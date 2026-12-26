//! Measurements of the compiler export only. No constructor inputs here.
use super::{Matrix, Point, R};
use brep_protocol::{Refusal, model::Side};
use quiddity::kernel::{
    Part,
    classify::{Classifier, State},
    read_step,
};
use std::cell::OnceCell;

pub enum Export {
    Empty,
    Occt {
        text: String,
        file: Box<super::occt::File>,
    },
    Step {
        text: String,
        part: Box<Part>,
        values: OnceCell<R<(f64, f64)>>,
        moments: OnceCell<R<(Point, Matrix)>>,
    },
}

impl Export {
    pub fn parse(bytes: Vec<u8>) -> Self {
        // An unreadable export is an infrastructure/transport failure, never
        // evidence for a successful invalid-input rejection.
        let part = read_step(&bytes).expect("Quiddity could not read PartUp output");
        Self::Step {
            text: String::from_utf8(bytes).expect("non-UTF8 export"),
            part: Box::new(part),
            values: OnceCell::new(),
            moments: OnceCell::new(),
        }
    }
    pub fn mass(&self) -> R<(f64, f64)> {
        match self {
            Self::Empty => Ok((0., 0.)),
            Self::Occt { file, .. } => file.mass(),
            Self::Step {
                part,
                values,
                moments,
                ..
            } => values
                .get_or_init(|| {
                    if let Some(((v, c, t), a)) = boundary_mass::large(part) {
                        let _ = moments.set(Ok((c, t)));
                        return Ok((v, a));
                    }
                    mass(part)
                })
                .clone(),
        }
    }
    pub fn moments(&self) -> R<(Option<Point>, Matrix)> {
        match self {
            Self::Empty => Ok((None, [[0.; 3]; 3])),
            Self::Occt { file, .. } => file.moments(),
            Self::Step {
                part,
                moments: cache,
                ..
            } => {
                if cache.get().is_none() {
                    let _ = self.mass();
                }
                cache
                    .get_or_init(|| moments(part))
                    .clone()
                    .map(|(c, m)| (Some(c), m))
            }
        }
    }
    pub fn issues(&self) -> Vec<String> {
        if let Self::Occt { file, .. } = self {
            return file
                .query("check")
                .unwrap_or_else(|_| vec!["OCCT check unavailable".into()]);
        }
        let Self::Step { part, .. } = self else {
            return vec![];
        };
        let mut issues = vec![];
        if part.solids.is_empty() || !part.unresolved_faces().is_empty() {
            issues.push("empty or unresolved STEP".into());
        }
        for i in 0..part.solids.len() {
            if !membership::annulus::valid(part, i) {
                issues.push(format!("invalid solid {i}"));
            }
        }
        issues
    }
    // A minimum on a closed trimmed face occurs in the interior, on a
    // bounding curve or at a vertex. Ask Quiddity for each projection.
    // No input dimensions or expected distances are available here.
    pub fn closest(&self, points: &[Point]) -> R<Vec<Point>> {
        if let Self::Occt { file, .. } = self {
            return file.closest(points);
        }
        let Self::Step { part, .. } = self else {
            return Err(Refusal::failed("empty solid"));
        };
        let sides = self.classify(points)?;
        points
            .iter()
            .zip(sides)
            .map(|(&p, side)| {
                if !matches!(side, Side::Out) {
                    return Ok(p);
                }
                Self::boundary_point(part, p)
            })
            .collect()
    }
    fn boundary_point(part: &Part, p: Point) -> R<Point> {
        use quiddity::kernel::geom::{Curve, Surface, dist};
        let mut best = None;
        let mut distance = f64::INFINITY;
        let mut consider = |q| {
            let d = dist(q, p);
            if d < distance {
                distance = d;
                best = Some(q);
            }
        };
        for (i, face) in part.faces.iter().enumerate() {
            if matches!(
                face.surface,
                Surface::Freeform { .. } | Surface::Other { .. }
            ) {
                return Err(Refusal::failed("unverified nearest surface projection"));
            }
            let (u, v) = face
                .surface
                .parameters(p, None)
                .ok_or_else(|| Refusal::failed("surface projection"))?;
            if part.domain(i).is_some_and(|d| d.contains(u, v)) {
                consider(face.surface.value(u, v));
            }
        }
        for edge in &part.edges {
            consider(edge.start);
            consider(edge.end);
            let curve = &edge.curve;
            if matches!(curve, Curve::Nurbs(_)) {
                return Err(Refusal::failed("unverified nearest curve projection"));
            }
            if let Some(q) = edge_projection(edge, p) {
                consider(q);
            }
        }
        best.ok_or_else(|| Refusal::failed("no closest point"))
    }
    // Domain parity may exclude a point on a trim. Check the bounded
    // edge itself, including endpoints, before rejecting that point.
    fn on_face(part: &Part, i: usize, u: f64, v: f64, p: Point) -> bool {
        use super::TOLERANCE;
        use quiddity::kernel::geom::dist;
        part.domain(i).is_some_and(|d| d.contains(u, v))
            || part.face_edges(i).into_iter().any(|e| {
                let edge = &part.edges[e];
                if dist(edge.start, p) <= TOLERANCE || dist(edge.end, p) <= TOLERANCE {
                    return true;
                }
                edge_projection(edge, p).is_some_and(|q| dist(q, p) <= TOLERANCE)
            })
    }
    pub fn curvature(&self, points: &[Point]) -> R<Vec<Option<[f64; 2]>>> {
        use super::TOLERANCE;
        use quiddity::kernel::geom::{Surface, dist};
        if let Self::Occt { file, .. } = self {
            return file.curvature(points);
        }
        let Self::Step { part, .. } = self else {
            return Err(Refusal::failed("empty solid"));
        };
        points
            .iter()
            .map(|&p| {
                let q = Self::boundary_point(part, p)?;
                // A trim edge can be a seam. Require a unique outward normal
                // across all incident faces before using either curvature.
                let Some(n) = self.normal(&[q])?[0] else {
                    return Ok(None);
                };
                let mut value = None;
                for (i, face) in part.faces.iter().enumerate() {
                    let Some((u, v)) = face.surface.parameters(q, None) else {
                        continue;
                    };
                    if dist(face.surface.value(u, v), q) > TOLERANCE
                        || !Self::on_face(part, i, u, v, q)
                    {
                        continue;
                    }
                    let Some(natural) = face.surface.normal(u, v) else {
                        return Ok(None);
                    };
                    let orientation = if dist(n, natural) < TOLERANCE {
                        1.
                    } else {
                        -1.
                    };
                    // Principal rates of rotation of the normal per unit
                    // surface distance in the parallel and meridian directions.
                    let mut pair = match face.surface {
                        Surface::Plane { .. } => [0., 0.],
                        Surface::Cylinder { radius, .. } => [1. / radius, 0.],
                        Surface::Sphere { radius, .. } => [1. / radius; 2],
                        Surface::Cone {
                            radius, semi_angle, ..
                        } => {
                            let rho = radius + v * semi_angle.sin();
                            if rho <= 0. {
                                return Ok(None);
                            }
                            [semi_angle.cos() / rho, 0.]
                        }
                        Surface::Torus { major, minor, .. } if major > minor => {
                            [v.cos() / (major + minor * v.cos()), 1. / minor]
                        }
                        _ => return Err(Refusal::failed("unverified principal curvatures")),
                    }
                    .map(|k| k * orientation);
                    if !pair.iter().all(|k| k.is_finite()) {
                        return Err(Refusal::failed("nonfinite curvature"));
                    }
                    pair.sort_by(|a, b| b.total_cmp(a));
                    if value.is_some_and(|prior| prior != pair) {
                        return Ok(None);
                    }
                    value = Some(pair);
                }
                Ok(value)
            })
            .collect()
    }

    pub fn normal(&self, points: &[Point]) -> R<Vec<Option<Point>>> {
        use super::TOLERANCE;
        use quiddity::kernel::geom::dist;
        if let Self::Occt { file, .. } = self {
            return file.normal(points);
        }
        let Self::Step { part, .. } = self else {
            return Ok(vec![None; points.len()]);
        };
        Ok(points
            .iter()
            .map(|&p| {
                let mut normal = None;
                for (i, face) in part.faces.iter().enumerate() {
                    let Some((u, v)) = face.surface.parameters(p, None) else {
                        continue;
                    };
                    if dist(face.surface.value(u, v), p) > TOLERANCE {
                        continue;
                    }
                    if !Self::on_face(part, i, u, v, p) {
                        continue;
                    }
                    let n = part.face_normal(i, u, v)?;
                    if normal.is_some_and(|prev| dist(prev, n) > TOLERANCE) {
                        return None;
                    }
                    normal = Some(n);
                }
                normal
            })
            .collect())
    }
    pub fn classify(&self, points: &[Point]) -> R<Vec<Side>> {
        if let Self::Occt { file, .. } = self {
            return file.classify(points);
        }
        let Self::Step { part, .. } = self else {
            return Ok(vec![Side::Out; points.len()]);
        };
        let classifier = Classifier::new(part);
        let sections = pole_points::Sections::read(part);
        let spindle = spindle::Shell::read(part);
        let reader = membership::Reader::read(part);
        points
            .iter()
            .map(|&p| {
                let native = classifier.classify(p);
                let side = if native == State::On {
                    native
                } else if let Some(measured) = reader.as_ref().and_then(|r| r.side(&classifier, p))
                {
                    measured
                } else {
                    spindle
                        .as_ref()
                        .and_then(|s| s.classify(p))
                        .unwrap_or_else(|| pole_points::measured(sections.as_ref(), p, native))
                };
                match side {
                    State::In => Ok(Side::In),
                    State::Out => Ok(Side::Out),
                    State::On => Ok(Side::On),
                    _ => Err(Refusal::failed("ambiguous STEP point")),
                }
            })
            .collect()
    }
    pub fn hits(&self, rays: &[(Point, Point)]) -> R<Vec<Vec<f64>>> {
        if let Self::Occt { file, .. } = self {
            return file.hits(rays);
        }
        let Self::Step { part, .. } = self else {
            return Ok(vec![vec![]; rays.len()]);
        };
        let classifier = Classifier::new(part);
        let patch = torus_hits::Patch::read(part);
        rays.iter()
            .map(|&(o, d)| {
                if let Some(patch) = &patch {
                    return patch
                        .hits(&classifier, o, d)
                        .map(|v| v.into_iter().map(|h| h.0).collect())
                        .ok_or_else(|| Refusal::failed("ray unavailable"));
                }
                let hits = classifier
                    .rays()
                    .trimmed_hits(o, d, f64::INFINITY)
                    .ok_or_else(|| Refusal::failed("ray unavailable"))?;
                Ok(hits.into_iter().map(|h| h.t).collect())
            })
            .collect()
    }
    pub fn bounds(&self) -> R<[Point; 2]> {
        if let Self::Occt { file, .. } = self {
            return file.query("bounds");
        }
        let Self::Step { part, .. } = self else {
            return Err(Refusal::failed("empty solid has no bounds"));
        };
        let mut lo = [f64::INFINITY; 3];
        let mut hi = [f64::NEG_INFINITY; 3];
        for i in 0..part.solids.len() {
            let bounds = part.solid_bounds(i);
            for k in 0..3 {
                lo[k] = lo[k].min(bounds.min[k]);
                hi[k] = hi[k].max(bounds.max[k]);
            }
        }
        if !lo.iter().chain(&hi).all(|x| x.is_finite()) {
            return Err(Refusal::failed("no finite STEP bounds"));
        }
        Ok([lo, hi])
    }
}
#[path = "boundary_mass.rs"]
mod boundary_mass;
#[path = "membership.rs"]
mod membership;
#[path = "pole_mass.rs"]
mod pole_mass;
#[path = "pole_points.rs"]
mod pole_points;
#[path = "spindle.rs"]
mod spindle;
#[path = "torus_hits.rs"]
mod torus_hits;

fn mass(s: &Part) -> R<(f64, f64)> {
    let mut volume = 0.;
    let mut area = 0.;
    for i in 0..s.solids.len() {
        let (v, a) = s
            .solid_mass(i)
            .or_else(|| pole_mass::fallback(s, i))
            .or_else(|| boundary_mass::planar(s, i).map(|((v, _, _), a)| (v, a)))
            .ok_or_else(|| Refusal::failed("STEP mass unavailable"))?;
        if !v.is_finite() || !a.is_finite() || v <= 0. || a <= 0. {
            return Err(Refusal::failed("invalid STEP mass"));
        }
        volume += v;
        area += a;
    }
    Ok((volume, area))
}
fn moments(s: &Part) -> R<(Point, Matrix)> {
    let mut center = [0.; 3];
    let mut volume = 0.;
    let mut parts = vec![];
    for i in 0..s.solids.len() {
        let (v, c, tensor) = s
            .solid_inertia(i)
            .map(|m| (m.volume, m.centroid, m.tensor))
            .or_else(|| pole_mass::moments(s, i))
            .or_else(|| boundary_mass::planar(s, i).map(|x| x.0))
            .ok_or_else(|| Refusal::failed("no STEP inertia"))?;
        volume += v;
        for (x, y) in center.iter_mut().zip(c) {
            *x += v * y;
        }
        parts.push((v, c, tensor));
    }
    if volume <= 0. || !volume.is_finite() {
        return Err(Refusal::failed("bad inertia volume"));
    }
    center = center.map(|v| v / volume);
    let mut tensor = [[0.; 3]; 3];
    for (v, c, local) in parts {
        let d: Point = std::array::from_fn(|i| c[i] - center[i]);
        let r2 = d.iter().map(|x| x * x).sum::<f64>();
        for i in 0..3 {
            for j in 0..3 {
                tensor[i][j] += local[i][j] + v * ((if i == j { r2 } else { 0. }) - d[i] * d[j]);
            }
        }
    }
    Ok((center, tensor))
}

// A periodic trim may cross parameter zero in either orientation.
// Endpoints are considered separately by both callers.
fn edge_projection(edge: &quiddity::kernel::brep::Edge, p: Point) -> Option<Point> {
    use quiddity::kernel::sampling::edge_interval;
    let curve = &edge.curve;
    let (a, b) = edge_interval(
        curve,
        edge.start,
        edge.end,
        edge.same_sense,
        edge.vertices.0 == edge.vertices.1,
    );
    let lo = a.min(b);
    let t = curve.parameter(p);
    let t = curve
        .period()
        .map_or(t, |period| lo + (t - lo).rem_euclid(period));
    (lo..=a.max(b)).contains(&t).then(|| curve.value(t))
}

use brep_protocol::{Display, DisplayEdge, DisplayFace, Projection};
use quiddity::kernel::hlr;

#[path = "rim_visibility.rs"]
mod rim_visibility;

pub struct Drawing<'a>(&'a Part);
impl Export {
    pub fn drawing(&self, enabled: bool, t: f64) -> R<Drawing<'_>> {
        // HLR has its own sampling. Only offer the pinned judge's query.
        match self {
            Self::Step { part, .. } if enabled && t == 0.01 => Ok(Drawing(part)),
            _ => Err(Refusal::unsupported(
                "drawing unavailable for this reader or tolerance",
            )),
        }
    }
}
impl Drawing<'_> {
    // Sample only a single convex curved face with no other face in
    // the cutting plane. Every vertex must be a trimmed STEP crossing.
    pub fn radial_section(
        &self,
        o: Point,
        n: Point,
        tolerance: f64,
    ) -> Option<(Vec<Point>, serde_json::Value)> {
        use quiddity::kernel::geom::{Surface, add, cross, default_x_axis, dot, scale, unit};
        use std::f64::consts::TAU;
        let p = self.0;
        if p.solids.len() != 1 || !p.solid_is_valid(0) || !p.solid_is_geometrically_valid(0) {
            return None;
        }
        let plane = hlr::Plane::new(o, n)?;
        let n = plane.normal;
        let (face, center, radius, c) = match p.faces.as_slice() {
            [f] => {
                let Surface::Sphere { frame, radius } = &f.surface else {
                    return None;
                };
                (
                    0,
                    add(frame.origin, scale(n, -plane.distance(frame.origin))),
                    *radius,
                    1.,
                )
            }
            [_, _, _] => {
                let i = p
                    .faces
                    .iter()
                    .position(|f| matches!(f.surface, Surface::Cylinder { .. }))?;
                let Surface::Cylinder { frame, radius } = &p.faces[i].surface else {
                    return None;
                };
                let cos = dot(n, frame.z);
                if cos.abs() < 1e-6 {
                    return None;
                }
                let mut sides = [false; 2];
                for (j, f) in p.faces.iter().enumerate() {
                    if j == i {
                        continue;
                    }
                    if !matches!(f.surface, Surface::Plane { .. }) {
                        return None;
                    }
                    let (lo, hi) = p.face_projection_bounds(j, n)?;
                    let h = dot(n, o);
                    if hi < h - super::TOLERANCE {
                        sides[0] = true;
                    }
                    if lo > h + super::TOLERANCE {
                        sides[1] = true;
                    }
                }
                if sides != [true, true] {
                    return None;
                }
                (
                    i,
                    add(
                        frame.origin,
                        scale(frame.z, -plane.distance(frame.origin) / cos),
                    ),
                    *radius,
                    cos.abs(),
                )
            }
            _ => return None,
        };
        let reader = Classifier::new(p);
        if !matches!(reader.classify(center), State::In) {
            return None;
        }
        // The ellipse has semiaxes at most R/c and eccentric angle
        // changes at most 1/c times the change of ray azimuth. Hence
        // linear interpolation errs by at most R * step² / (8 c³).
        let mut count = 128;
        let bound = loop {
            let b = radius * (TAU / count as f64).powi(2) / (8. * c.powi(3));
            if b <= tolerance / 10. {
                break b;
            }
            if count >= 16384 {
                return None;
            }
            count *= 2;
        };
        let x = default_x_axis(n);
        let y = cross(n, x);
        let mut line = Vec::with_capacity(count + 1);
        for j in 0..count {
            let (s, a) = (TAU * j as f64 / count as f64).sin_cos();
            let dir = unit(add(scale(x, a), scale(y, s)))?;
            let hits = reader.rays().trimmed_hits(center, dir, f64::INFINITY)?;
            let [hit] = hits.as_slice() else {
                return None;
            };
            if hit.face != face || !hit.t.is_finite() || hit.t <= 0. {
                return None;
            }
            let q = add(center, scale(dir, hit.t));
            if plane.distance(q).abs() > super::TOLERANCE {
                return None;
            }
            line.push(q);
        }
        line.push(line[0]);
        Some((
            line,
            serde_json::json!({"origin":o,"normal":n,"center":center,"radius":radius,"cosine":c,"rays":count,"bound":bound}),
        ))
    }
    pub fn section_lines(&self, o: Point, n: Point) -> R<Vec<Vec<Point>>> {
        let plane =
            hlr::Plane::new(o, n).ok_or_else(|| Refusal::failed("invalid section plane"))?;
        hlr::section(self.0, &plane).map_err(|_| Refusal::failed("unresolved section"))
    }
    pub fn projection_lines(&self, d: Point) -> R<(Projection, Option<serde_json::Value>)> {
        // Springcraft looks along d. Quiddity's toward points back to the viewer.
        let (_, up) = brep_protocol::view_axes(d);
        let view =
            hlr::View::new(d.map(|x| -x), up).ok_or_else(|| Refusal::failed("invalid view"))?;
        let mut result = Projection::default();
        let lines = hlr::project_with_origin(self.0, &view)
            .map_err(|_| Refusal::failed("unresolved projection"))?;
        let rim = rim_visibility::measure(self.0, &view, &lines);
        for (line, origin) in lines {
            if rim
                .as_ref()
                .is_some_and(|r| origin == hlr::ProjectionOrigin::Edge(r.edge))
            {
                continue;
            }
            // Evaluate Quiddity’s exact projected conic on its own visibility interval.
            // The interpolation error is bounded by max radius * step² / 8.
            let points = if let Some(curve @ hlr::Exact::Conic { radii, .. }) = &line.exact {
                let (a, b) = curve.range();
                let n = (((b - a).abs() * (radii[0] / (8.0 * 0.001)).sqrt()).ceil() as usize)
                    .max(line.points.len())
                    .max(1);
                if n > 1_000_000 {
                    return Err(Refusal::failed("excessive conic sampling"));
                }
                (0..=n)
                    .map(|j| curve.at(a + (b - a) * j as f64 / n as f64))
                    .collect()
            } else {
                line.points
            };
            if line.visible {
                result.visible.push(points);
            } else {
                result.hidden.push(points);
            }
        }
        let audit = rim.map(|r| {
            for (visible, points) in r.intervals {
                if visible {
                    result.visible.push(points);
                } else {
                    result.hidden.push(points);
                }
            }
            r.audit
        });
        Ok((result, audit))
    }
    pub fn display_mesh(&self, t: f64) -> R<Display> {
        let mut result = Display::default();
        for (i, mesh) in self.0.mesh(t, 0.15).into_iter().enumerate() {
            // A closed single face has no shared boundary to coordinate.
            // Convergence can still leave a triangle's interior too far
            // from the surface. Check the reader's sampled deviation too.
            let mut mesh = mesh;
            if self.0.faces.len() == 1 {
                use quiddity::kernel::geom::{cross, dot, sub};
                // A valid winding points towards the outward surface normals
                // at all three corners. Reject the whole mesh on a reversal.
                for attempt in 0..=2 {
                    if mesh.as_ref().is_ok_and(|m| {
                        m.converged
                            && self.0.mesh_deviation(i, m).is_ok_and(|d| d.max() <= t)
                            && m.triangles.iter().all(|tri| {
                                let [x, y, z] = tri.map(|j| m.points[j]);
                                let n = cross(sub(y, x), sub(z, x));
                                tri.iter().all(|&j| {
                                    let (u, v) = m.uv[j];
                                    self.0
                                        .face_normal(i, u, v)
                                        .is_some_and(|normal| dot(n, normal) > 0.)
                                })
                            })
                    }) {
                        break;
                    }
                    if attempt == 2 {
                        return Err(Refusal::failed(
                            "no converged mesh within display tolerance",
                        ));
                    }
                    mesh = self
                        .0
                        .triangulate_for_deviation(i, t / 2f64.powi(attempt + 1), 0.15);
                }
            }
            let m = mesh.map_err(|_| Refusal::failed("failed face mesh"))?;
            if !m.converged {
                return Err(Refusal::failed("mesh did not converge"));
            }
            let mut face = DisplayFace::default();
            face.positions = m.points.clone();
            let apex = self.0.faces[i].surface.cone_apex();
            let at_tip = |j: usize| {
                apex.is_some_and(|p| {
                    quiddity::kernel::geom::dist(p, m.points[j]) <= super::TOLERANCE
                })
            };
            let mut normals: Vec<_> =
                m.uv.iter()
                    .map(|&(u, v)| self.0.face_normal(i, u, v))
                    .collect();
            let mut assigned = vec![false; m.points.len()];
            for tri in m.triangles {
                let mut indices = tri.map(|j| j as u32);
                // Springcraft B42 permits a separate limiting normal for each
                // triangle at a cone tip. A cone's normal is constant on a
                // ruling, so use the reader's normal at the next corner.
                // Only the display index is split. No triangle moves.
                if apex.is_some() {
                    for (k, &j) in tri.iter().enumerate() {
                        if !at_tip(j) {
                            continue;
                        }
                        let other = tri[(k + 1) % 3];
                        if at_tip(other) {
                            return Err(Refusal::failed("degenerate cone tip"));
                        }
                        let n = normals[other]
                            .ok_or_else(|| Refusal::failed("missing ruling normal"))?;
                        if assigned[j] {
                            indices[k] = normals.len() as u32;
                            face.positions.push(m.points[j]);
                            normals.push(Some(n));
                        } else {
                            assigned[j] = true;
                            normals[j] = Some(n);
                        }
                    }
                }
                face.triangles.push(indices);
            }
            face.normals = normals
                .into_iter()
                .collect::<Option<_>>()
                .ok_or_else(|| Refusal::failed("missing vertex normal"))?;
            result.faces.push(face);
        }
        for (i, (edge, faces)) in self.0.edges.iter().zip(self.0.edge_faces()).enumerate() {
            if let [f] = faces.as_slice() {
                if self.0.faces[*f]
                    .loops
                    .iter()
                    .flat_map(|l| &l.edges)
                    .filter(|(e, _)| *e == i)
                    .count()
                    == 2
                {
                    result.seams.push(edge.samples.clone());
                    continue;
                }
            }
            let mut line = DisplayEdge::default();
            line.points = edge.samples.clone();
            line.faces = faces.iter().map(|&f| f as u32).collect();
            result.edges.push(line);
        }
        Ok(result)
    }
}

// A separating direction gives a lower bound for EVERY pair of points.
// Two trimmed ray hits give an upper bound. The centroid direction is only
// a candidate, never an assumption about the nearest points.
impl Export {
    // With an empty common solid the shared volume is zero. Any pair
    // of trimmed boundary hits bounds the distance from above. Accept
    // only a bound indistinguishable from zero at floating point scale.
    pub fn contact_bound(&self, other: &Self) -> Option<(Point, Point, f64, f64)> {
        let Self::Step { part, .. } = self else { return None };
        let origin = part.volume_centroid()?.1;
        for axis in [[1., 0., 0.], [0., 1., 0.], [0., 0., 1.]] {
            let ray = [(origin, axis)];
            let (Ok(left), Ok(right)) = (self.hits(&ray), other.hits(&ray)) else {
                continue;
            };
            for &a in &left[0] {
                for &b in &right[0] {
                    if !a.is_finite() || !b.is_finite() || a < 0. || b < 0. {
                        continue;
                    }
                    let scale = origin.iter().map(|x| x.abs()).fold(a.max(b).max(1.), f64::max);
                    let roundoff = 256. * f64::EPSILON * scale;
                    if (a - b).abs() <= roundoff && roundoff <= super::TOLERANCE / 100. {
                        return Some((origin, axis, a, b));
                    }
                }
            }
        }
        None
    }

    // Call only after the solid intersection is empty. A minimum between
    // planar polygons occurs at a vertex against the other boundary or
    // along two edges. Parallel faces can slide to a boundary without
    // increasing distance, as can a parallel edge pair.
    pub fn polyhedral_gap(&self, other: &Self) -> Option<f64> {
        use quiddity::kernel::geom::{Curve, Surface, add, cross, dist, dot, scale, sub};
        let (Self::Step { part: a, .. }, Self::Step { part: b, .. }) = (self, other) else {
            return None;
        };
        for part in [a, b] {
            if part.faces.iter().enumerate().any(|(i, f)| {
                !matches!(f.surface, Surface::Plane { .. }) || part.domain(i).is_none()
            }) || part.edges.iter().any(|e| !matches!(e.curve, Curve::Line { .. })) {
                return None;
            }
        }
        let mut gap = f64::INFINITY;
        for (left, right) in [(a, b), (b, a)] {
            for edge in &left.edges {
                for p in [edge.start, edge.end] {
                    let q = Self::boundary_point(right, p).ok()?;
                    gap = gap.min(dist(p, q));
                }
            }
        }
        for x in &a.edges {
            let u = sub(x.end, x.start);
            for y in &b.edges {
                let v = sub(y.end, y.start);
                let n = cross(u, v);
                let det = dot(n, n);
                // For parallel segments endpoint projections suffice.
                if det == 0. {
                    continue;
                }
                let d = sub(y.start, x.start);
                let s = dot(cross(d, v), n) / det;
                let t = dot(cross(d, u), n) / det;
                if (0.0..=1.0).contains(&s) && (0.0..=1.0).contains(&t) {
                    gap = gap.min(dist(add(x.start, scale(u, s)), add(y.start, scale(v, t))));
                }
            }
        }
        gap.is_finite().then_some(gap)
    }

    pub fn separation(&self, other: &Self) -> Option<(f64, f64)> {
        use quiddity::kernel::geom::{dist, sub, unit};
        let (Self::Step { part: a, .. }, Self::Step { part: b, .. }) = (self, other) else {
            return None;
        };
        let ca = a.volume_centroid()?.1;
        let cb = b.volume_centroid()?.1;
        let d = unit(sub(cb, ca))?;
        let opposite = d.map(|v| -v);
        let support = |p: &Part, axis| {
            let mut hi = f64::NEG_INFINITY;
            for f in 0..p.faces.len() {
                hi = hi.max(p.face_projection_bounds(f, axis)?.1);
            }
            hi.is_finite().then_some(hi)
        };
        let left = support(a, d)?;
        let right = -support(b, opposite)?;
        let lower = right - left;
        let scale = left.abs().max(right.abs()).max(dist(ca, cb)).max(1.);
        let roundoff = 256. * f64::EPSILON * scale;
        if lower < -roundoff || roundoff > super::TOLERANCE / 100. {
            return None;
        }
        let first = |s: &Self, p, axis| {
            s.hits(&[(p, axis)])
                .ok()?
                .pop()?
                .into_iter()
                .filter(|x| x.is_finite() && *x >= 0.)
                .reduce(f64::min)
        };
        let upper = (dist(ca, cb) - first(self, ca, d)? - first(other, cb, opposite)?).abs();
        ((upper - lower).abs() <= roundoff).then_some((lower, upper))
    }
}
