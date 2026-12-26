//! Scalar membership tests for the two recorded chain outputs.
use serde_json::Value;
type Point = [f64; 3];
fn num(v: &Value) -> f64 {
    v.as_f64().unwrap()
}
fn local(shape: &Value, p: Point) -> Point {
    let frame = &shape["frame"];
    ["x", "y", "z"].map(|axis| {
        (0..3)
            .map(|i| (p[i] - num(&frame["origin"][i])) * num(&frame[axis][i]))
            .sum()
    })
}
fn cone(c: &Value, p: Point) -> f64 {
    let [x, y, z] = local(c, p);
    let h = num(&c["height"]);
    let base = num(&c["bottom"]);
    let slope = (num(&c["top"]) - base) / h;
    z.min(h - z)
        .min((base + slope * z - x.hypot(y)) / slope.hypot(1.))
}
// Positive values mean inside. Min, max and negation implement the Boolean signs.
pub fn chain(c: &Value, p: Point) -> f64 {
    let cut = &c["a"]["a"];
    let t = &c["a"]["b"];
    let [x, y, z] = local(t, p);
    let ring = num(&t["minor"]) - (x.hypot(y) - num(&t["major"])).hypot(z);
    let b = &c["b"];
    let walls = local(b, p)
        .into_iter()
        .enumerate()
        .map(|(i, v)| v.min(num(&b["size"][i]) - v))
        .fold(f64::INFINITY, f64::min);
    cone(&cut["a"], p)
        .min(-cone(&cut["b"], p))
        .max(ring)
        .min(walls)
}
// At each height the revolved section extends from the axis to the rightmost arc.
pub fn turned(c: &Value, p: Point) -> f64 {
    let [x, y, z] = local(&c["b"], p);
    let profile = &c["b"]["profile"][0];
    let upper = &profile[1]["arc"];
    let lower = &profile[5]["arc"];
    let crown = &profile[2]["arc"];
    let top = num(&crown["center"][1]) + num(&crown["radius"]);
    let join = num(&upper["center"][1]) + num(&upper["radius"]) * num(&upper["sweep"]).sin();
    let arc = if z < num(&lower["center"][1]) {
        lower
    } else if z > join {
        crown
    } else if z > num(&upper["center"][1]) {
        upper
    } else {
        return num(&profile[0]["line"][0][0]) - x.hypot(y);
    };
    let dz = z - num(&arc["center"][1]);
    let dr = (x.hypot(y) - num(&arc["center"][0])).max(0.);
    z.min(top - z).min(num(&arc["radius"]) - dr.hypot(dz))
}

// Both cylinders are coaxial with the hole and extend beyond the box.
pub fn clearance(c: &Value, p: Point) -> f64 {
    let a = &c["a"];
    let [x, y, z] = local(a, p);
    let r = x.hypot(y);
    let hole = num(&a["profile"][1][0]["arc"]["radius"]);
    let outer = num(&c["b"]["radius"]);
    z.min(num(&a["height"]) - z).min(r - hole).min(outer - r)
}
