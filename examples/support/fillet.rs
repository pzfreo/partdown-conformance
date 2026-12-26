use serde_json::Value;
pub fn section(a: &Value) -> (f64, Vec<[f64; 2]>) {
    if a["kind"] == "cylinder" {
        return (a["radius"].as_f64().unwrap(), vec![[0., 0.]]);
    }
    let edges = a["profile"][0].as_array().unwrap();
    let r = edges[0]["arc"]["radius"].as_f64().unwrap();
    let centers = edges
        .iter()
        .filter_map(|e| e.get("arc"))
        .map(|arc| {
            assert_eq!(arc["radius"], r);
            serde_json::from_value(arc["center"].clone()).unwrap()
        })
        .collect();
    (r, centers)
}

// Distance to the closed convex polygon of corner centres, or the cylinder axis.
pub fn distance(poly: &[[f64; 2]], x: f64, y: f64) -> f64 {
    if poly.len() == 1 {
        return x.hypot(y);
    }
    let mut inside = true;
    let mut d = f64::INFINITY;
    for (i, &[a, b]) in poly.iter().enumerate() {
        let [c, e] = poly[(i + 1) % poly.len()];
        let (u, v) = (c - a, e - b);
        inside &= u * (y - b) >= v * (x - a);
        let t = (((x - a) * u + (y - b) * v) / (u * u + v * v)).clamp(0., 1.);
        d = d.min((x - a - t * u).hypot(y - b - t * v));
    }
    if inside { 0. } else { d }
}
