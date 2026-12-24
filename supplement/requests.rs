//! Export modelling requests only. Run inside the pinned brep-conformance checkout.
use brep_conformance::generate::{self, Step};
use brep_conformance::{
    generate::{ReadAs, StepAs},
    model::Shape,
    step,
};
use serde_json::json;
fn main() {
    for c in generate::cases(1) {
        let e = &c.exact;
        let chain = e.chain.as_ref().map(|s| {
            s.iter()
                .map(|step| match step {
                    Step::Act(f) => f.to_json(),
                    Step::Cut(t) => json!({"cut":t.to_json()}),
                    Step::Join(t) => json!({"join":t.to_json()}),
                    Step::Move(m) => json!({"move":m}),
                    Step::MirrorJoin(m) => json!({"mirror_join":m}),
                    Step::StepRoundTrip => json!({"exchange":true}),
                })
                .collect::<Vec<_>>()
        });
        let assembly=e.assembly.as_ref().map(|a|json!({"parts":a.parts,"shapes":a.shapes.iter().map(|p|p.to_json()).collect::<Vec<_>>(),"clearance":a.clearance}));
        let loft=e.loft.as_ref().map(|l|json!({"profiles":l.profiles.iter().map(|p|p.to_json()).collect::<Vec<_>>(),"heights":l.heights,"frame":{"origin":l.frame.origin,"x":l.frame.x,"y":l.frame.y,"z":l.frame.z}}));
        let query = if let Some(n) = &e.normals {
            json!({"op":n.op.map(|op|op.word()),"normals":n.points.iter().map(|p|p.0).collect::<Vec<_>>()})
        } else if let Some(s) = &e.section {
            json!({"section":[s.origin,s.normal]})
        } else if let Some(s) = &e.split {
            json!({"split":s})
        } else if let Some(s) = &e.drawing {
            json!({"projection":s.direction})
        } else if let Some(s) = &e.curvature {
            json!({"curvature":s.points})
        } else if !e.closest.is_empty() {
            json!({"closest":e.closest.iter().map(|p|p.0).collect::<Vec<_>>()})
        } else if e.display.is_some() {
            json!({"display":true})
        } else if e.distance.is_some() {
            json!({"distance":true})
        } else {
            json!(null)
        };
        // Only export B when the request needs a second operand. On edits B
        // may instead describe the intended result and must never be replayed.
        let pair = !c.refuse
            && c.feature.is_none()
            && c.matrix.is_none()
            && !c.step
            && !e.itself
            && e.bbox.is_none()
            && e.closest.is_empty()
            && e.sides.is_empty()
            && e.split.is_none()
            && e.section.is_none()
            && e.sew.is_none()
            && e.curvature.is_none()
            && e.drawing.is_none()
            && e.display.is_none()
            && e.chain.is_none()
            && e.assembly.is_none()
            && e.many.is_none()
            && e.mirror.is_none()
            && e.normals.is_none()
            && e.loft.is_none()
            && e.fixture.is_none();
        let b = (pair || e.normals.as_ref().is_some_and(|n| n.op.is_some())).then(|| c.b.to_json());
        let moved = pair.then(|| {
            [
                c.a.moved(&c.motion).to_json(),
                c.b.moved(&c.motion).to_json(),
            ]
        });
        let mut sew = None;
        let mut feature = c.feature.map(|f| f.to_json());
        let mut refuse = c.refuse;
        let mut flagged = false;
        let input = if let Some(f) = &e.fixture {
            match f.read {
                ReadAs::Sewn(d) | ReadAs::Unsewn(d) => sew = Some(d),
                ReadAs::Flagged => flagged = true,
                _ => {}
            }
            refuse |= matches!(f.read, ReadAs::Refused | ReadAs::Unsewn(_));
            feature = f.feature.as_ref().map(|f| f.to_json());
            Some(f.text.to_owned())
        } else if c.step || e.sew.is_some() {
            let Shape::Prim(p) = &c.a else {
                panic!("expected STEP input")
            };
            Some(
                if let Some(s) = &e.sew {
                    sew = Some(generate::SEW_TOLERANCE);
                    step::loose(p, &s.gaps, &s.flipped)
                } else {
                    match e.step_as {
                        None => step::write(p),
                        Some(StepAs::Schema(s)) => step::write(p).map(|t| s.apply(&t)),
                        Some(StepAs::Tessellated) => step::tessellated(p),
                    }
                }
                .expect("STEP generator"),
            )
        } else {
            None
        };
        let many=e.many.as_ref().map(|m|json!({"op":"many","a":m.target.as_ref().map(|p|p.to_json()),"tools":m.tools.iter().map(|p|p.to_json()).collect::<Vec<_>>()}));
        let mirror = e.mirror.as_ref().map(|m| m.matrix);
        let a = input.is_none().then(|| c.a.to_json());
        println!(
            "{}",
            json!({"id":c.id,"family":c.family,"test":c.test,"a":a,"b":b,"feature":feature,"chain":chain,"loft":loft,"assembly":assembly,"query":query,"matrix":c.matrix,"refuse":refuse,"flagged":flagged,"input":input,"sew":sew,"step":c.step,"mirror":mirror,"many":many,"moved":moved,"itself":e.itself})
        );
    }
}
