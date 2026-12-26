#[derive(Default)]
struct Trace {
    native: bool,
    origins: Vec<Point>,
    points: Vec<Point>,
    normals: Vec<Option<Point>>,
    hits: Vec<Vec<f64>>,
}

impl Kernel for Trace {
    type Solid = Export;
    fn name(&self) -> String {
        "point probe".into()
    }
    fn version(&self) -> String {
        "1".into()
    }
    fn supports(&self) -> Vec<String> {
        vec!["raycast".into(), "normal".into()]
    }
    fn tolerance(&self) -> f64 {
        TOLERANCE
    }
    fn make(&mut self, _: &Primitive) -> R<Export> {
        unreachable!()
    }
    fn union(&mut self, _: &Export, _: &Export) -> R<Export> {
        unreachable!()
    }
    fn intersection(&mut self, _: &Export, _: &Export) -> R<Export> {
        unreachable!()
    }
    fn difference(&mut self, _: &Export, _: &Export) -> R<Export> {
        unreachable!()
    }
    fn volume(&mut self, _: &Export) -> R<f64> {
        unreachable!()
    }
    fn area(&mut self, _: &Export) -> R<f64> {
        unreachable!()
    }
    fn check(&mut self, _: &Export) -> R<Vec<String>> {
        unreachable!()
    }
    fn raycasts(&mut self, s: &Export, rays: &[(Point, Point)]) -> R<Vec<Vec<f64>>> {
        let hits = if self.native {
            native_hits(s, rays)?
        } else {
            s.hits(rays)?
        };
        for (&(origin, dir), ts) in rays.iter().zip(&hits) {
            if crossings(ts.clone(), dir).iter().any(|&t| t > 0.) {
                self.origins.push(origin);
                self.hits.push(ts.clone());
            }
        }
        Ok(hits)
    }
    fn normal(&mut self, s: &Export, p: &[Point]) -> R<Vec<Option<Point>>> {
        let values = s.normal(p)?;
        self.points.extend_from_slice(p);
        self.normals.extend_from_slice(&values);
        Ok(values)
    }
}

// Original diagnostic path for reproducing the archived reader reports.
fn native_hits(s: &Export, rays: &[(Point, Point)]) -> R<Vec<Vec<f64>>> {
    let Export::Step { part, .. } = s else {
        return s.hits(rays);
    };
    let classifier = quiddity::kernel::classify::Classifier::new(part);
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
