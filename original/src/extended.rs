//! Opt-in UpPart commands. Every modelling call builds a file in the worker.
//! Query extensions operate on its exported STEP, never on the original stimulus.
use super::*;
pub(super) use springrep::math::Vec3;
use springrep::topo::Brep;

pub(super) fn v([x, y, z]: Point) -> Vec3 {
    Vec3::new(x, y, z)
}
pub(super) fn xyz(p: Vec3) -> Point {
    [p.x, p.y, p.z]
}
pub(super) fn failed(e: impl std::fmt::Display) -> Refusal {
    Refusal::failed(e.to_string())
}

impl Bridge {
    pub(super) fn output_text(&mut self, s: &Solid) -> R<String> {
        fs::read_to_string(&self.cached(s)?.path).map_err(failed)
    }
    pub(super) fn exported_brep(&mut self, s: &Solid) -> R<Brep> {
        springrep::step::read_part(self.output_text(s)?.as_bytes(), "export").map_err(failed)
    }
    pub(super) fn direct(
        &mut self,
        s: &Solid,
        action: &str,
        points: &[Point],
        values: &[f64],
    ) -> R<Solid> {
        self.compile(
            json!({"op":"direct","a":s.recipe,"action":action,"points":points,"values":values}),
        )
    }
    pub(super) fn meeting(&mut self, a: &Solid, b: &Solid) -> R<brep_protocol::Meeting> {
        use springrep::overlap::{self, Meeting};
        let (volume, gap) = match overlap::between(&self.exported_brep(a)?, &self.exported_brep(b)?)
            .map_err(failed)?
        {
            Meeting::Shared(v) => (v, 0.),
            Meeting::Touching => (0., 0.),
            Meeting::Apart(d) => (0., d),
        };
        Ok(brep_protocol::Meeting { volume, gap })
    }
}
