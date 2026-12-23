//! Run as an example of Springcraft brep-conformance 3.1.1.
use brep_conformance::{
    generate::{self, Step},
    model::Shape,
    oracle,
};
use serde_json::{Value, json};

fn shape(s: &Shape, valid: bool) -> Value {
    let mut value = s.to_json();
    if valid && let Shape::Prim(p) = s {
        value["volume"] = json!(p.volume());
        value["area"] = json!(p.area());
    }
    value
}

fn samples(a: &Shape, b: &Shape) -> Vec<Value> {
    let mut points = vec![];
    for bounds in [oracle::bounds(a), oracle::bounds(b)].into_iter().flatten() {
        // Include the space just outside the box, even for nearly coincident solids.
        let margin = std::array::from_fn::<_, 3, _>(|i| (bounds.1[i] - bounds.0[i]) * 0.05);
        let padded = (
            std::array::from_fn(|i| bounds.0[i] - margin[i]),
            std::array::from_fn(|i| bounds.1[i] + margin[i]),
        );
        for p in oracle::samples(padded, 96) {
            if [a, b]
                .iter()
                .any(|s| oracle::near_boundary(|q| oracle::contains(s, q), p, 2e-6))
            {
                continue;
            }
            points.push(json!([p, oracle::contains(a, p), oracle::contains(b, p)]));
        }
    }
    points
}

fn main() {
    for c in generate::cases(1) {
        let e = &c.exact;
        let points = if c.test.starts_with("booleans/")
            && (e.intersection_volume.is_none()
                || matches!(c.a, Shape::Bool(..))
                || matches!(c.b, Shape::Bool(..)))
            && !e.itself
            && e.chain.is_none()
            && e.many.is_none()
            && e.mirror.is_none()
        {
            samples(&c.a, &c.b)
        } else {
            vec![]
        };
        let chain = e.chain.as_ref().map(|steps| {
            steps
                .iter()
                .map(|s| match s {
                    Step::Cut(t) => json!({"cut":t.to_json()}),
                    Step::Join(t) => json!({"join":t.to_json()}),
                    Step::Act(f) => f.to_json(),
                    _ => json!({"unsupported":true}),
                })
                .collect::<Vec<_>>()
        });
        let many=e.many.as_ref().map(|m|json!({"target":m.target.as_ref().map(|t|t.to_json()),"tools":m.tools.iter().map(|t|t.to_json()).collect::<Vec<_>>(),"volume":m.volume,"area":m.area}));
        let mirror = e
            .mirror
            .as_ref()
            .map(|m| json!({"matrix":m.matrix,"volume":m.volume,"area":m.area}));
        println!(
            "{}",
            json!({
                "id":c.id,"test":c.test,"family":c.family,
                "a":shape(&c.a,!c.refuse),"b":shape(&c.b,!c.refuse),
                "feature":c.feature.map(|f|f.to_json()),"matrix":c.matrix,
                "refuse":c.refuse,"sound":e.sound.is_some(),"step":c.step,
                "iv":e.intersection_volume,"ia":e.intersection_area,
                "small":e.small_intersection,"volume":e.result_volume,"area":e.result_area,
                "many":many,"chain":chain,"mirror":mirror,"itself":e.itself,
                "loft":e.loft.is_some(),"bbox":e.bbox,"samples":points,
                "limit":e.at_limit.is_some(),"sides":e.sides.iter().map(|(p,side)|json!([p,format!("{side:?}")])).collect::<Vec<_>>()
            })
        );
    }
}
