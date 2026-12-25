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
            Self::Step { part, values, .. } => values.get_or_init(|| mass(part)).clone(),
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
            } => cache
                .get_or_init(|| moments(part))
                .clone()
                .map(|(c, m)| (Some(c), m)),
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
            if !part.solid_is_geometrically_valid(i) {
                issues.push(format!("invalid solid {i}"));
            }
        }
        issues
    }
    pub fn classify(&self, points: &[Point]) -> R<Vec<Side>> {
        if let Self::Occt { file, .. } = self {
            return file.classify(points);
        }
        let Self::Step { part, .. } = self else {
            return Ok(vec![Side::Out; points.len()]);
        };
        let classifier = Classifier::new(part);
        points
            .iter()
            .map(|&p| match classifier.classify(p) {
                State::In => Ok(Side::In),
                State::Out => Ok(Side::Out),
                State::On => Ok(Side::On),
                _ => Err(Refusal::failed("ambiguous STEP point")),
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
        rays.iter()
            .map(|&(o, d)| {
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
fn mass(s: &Part) -> R<(f64, f64)> {
    let mut volume = 0.;
    let mut area = 0.;
    for i in 0..s.solids.len() {
        let (v, a) = s
            .solid_mass(i)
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
        let m = s
            .solid_inertia(i)
            .ok_or_else(|| Refusal::failed("no STEP inertia"))?;
        volume += m.volume;
        for (v, c) in center.iter_mut().zip(m.centroid) {
            *v += m.volume * c
        }
        parts.push(m);
    }
    if volume <= 0. || !volume.is_finite() {
        return Err(Refusal::failed("bad inertia volume"));
    }
    center = center.map(|v| v / volume);
    let mut tensor = [[0.; 3]; 3];
    for m in parts {
        let d: Point = std::array::from_fn(|i| m.centroid[i] - center[i]);
        let r2 = d.iter().map(|x| x * x).sum::<f64>();
        for i in 0..3 {
            for j in 0..3 {
                tensor[i][j] +=
                    m.tensor[i][j] + m.volume * ((if i == j { r2 } else { 0. }) - d[i] * d[j]);
            }
        }
    }
    Ok((center, tensor))
}
