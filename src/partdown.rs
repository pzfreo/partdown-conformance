//! Format the input of one Springcraft call at a time. No solver or STEP reader.
mod crossed;
use brep_conformance::{
    generate::{Act, Feature},
    model::{Frame, Op, Primitive, Shape},
    profile::{Profile, Seg},
};
use std::f64::consts::TAU;
use std::fmt::Write;

pub type Result<T> = std::result::Result<T, String>;

/// Raw constructor requests must preserve each boundary. Region
/// subtraction can clip a protruding wire or discard an outside one.
pub fn check_raw_profile(p: &Primitive) -> Result<()> {
    if matches!(p, Primitive::Extrude { profile, .. } | Primitive::Revolve { profile, .. }
        if profile.loops.len() > 1)
    {
        return Err("raw multi-loop constructor input".into());
    }
    Ok(())
}

// Region subtraction clips holes at the outer wire. A point outside
// even Springcraft's conservative outer bounds cannot survive that
// translation. This is a necessary condition, not a validity oracle.
fn region_outer(profile: &Profile) -> Result<Option<usize>> {
    match profile.loops.len() {
        0 => return Err("empty sketch".into()),
        1 => return Ok(None),
        _ => (),
    }
    // Springcraft can list clockwise circular holes before the outer wire.
    let outer = profile
        .loops
        .iter()
        .position(|wire| !matches!(wire.as_slice(), [Seg::Arc { sweep, .. }] if *sweep == -TAU))
        .ok_or("no outer loop for circular holes")?;
    let (lo, hi) = Profile {
        loops: vec![profile.loops[outer].clone()],
    }
    .bounds();
    let outside = |p: &[f64; 2]| (0..2).any(|i| p[i] < lo[i] || p[i] > hi[i]);
    for (index, segments) in profile.loops.iter().enumerate() {
        if index == outer {
            continue;
        }
        let clipped = segments.iter().any(|s| match s {
            // Compare centres to keep tangent inputs expressed as lo + r.
            Seg::Arc {
                center,
                radius,
                sweep,
                ..
            } if sweep.abs() == TAU => {
                (0..2).any(|i| center[i] < lo[i] + radius || center[i] > hi[i] - radius)
            }
            // Control points may lie outside even when the curve does not.
            Seg::Line { a, b } | Seg::Conic { a, b, .. } => outside(a) || outside(b),
            _ => false,
        });
        if clipped {
            return Err("raw multi-loop constructor input".into());
        }
    }
    Ok(Some(outer))
}

fn vector<const N: usize>(v: [f64; N]) -> String {
    format!("[{}]", v.map(|x| x.to_string()).join(", "))
}

// Recognise the complete analytic ellipse encoding used by Springcraft.
// Check all four rational quarters bit for bit with the protocol's own
// portable functions, including cyclic choices of the first quadrant.
// No fit, tolerance or substitution for an individual conic segment.
fn ellipse_axes(segs: &[Seg]) -> Option<[f64; 2]> {
    use brep_protocol::portable::Portable;
    use std::f64::consts::FRAC_PI_2;
    if segs.len() != 4 {
        return None;
    }
    let mut axes = [0.0_f64; 2];
    for seg in segs {
        let Seg::Conic { a, .. } = seg else {
            return None;
        };
        for i in 0..2 {
            axes[i] = axes[i].max(a[i].abs());
        }
    }
    if axes.iter().any(|v| !v.is_finite() || *v <= 0.) {
        return None;
    }
    let point = |t: f64| {
        let (s, c) = t.psin_cos();
        [axes[0] * c, axes[1] * s]
    };
    (0..4)
        .any(|k| {
            let first = FRAC_PI_2 * k as f64;
            segs.iter().enumerate().all(|(i, seg)| {
                let Seg::Conic { a, b, apex, w } = seg else {
                    return false;
                };
                let t = first + FRAC_PI_2 * i as f64;
                let end = t + FRAC_PI_2;
                let weight = (0.5 * (end - t)).pcos();
                *a == point(t)
                    && *b == point(end)
                    && *w == weight
                    && *apex == point(0.5 * (t + end)).map(|x| x / weight)
            })
        })
        .then_some(axes)
}

// Some inputs supply the cardinal points directly, with no trigonometric
// roundoff. A quarter of an ellipse has tangent intersection at the
// bounding rectangle corner and middle weight 1/sqrt(2).
fn cardinal_ellipse(segs: &[Seg]) -> Option<String> {
    use std::f64::consts::FRAC_1_SQRT_2;
    if segs.len() != 4 {
        return None;
    }
    for start in 0..4 {
        let get = |i: usize| &segs[(start + i) % 4];
        let [
            Seg::Conic { a: [right, y], .. },
            Seg::Conic { a: [x, top], .. },
            Seg::Conic { a: [left, _], .. },
            Seg::Conic { a: [_, bottom], .. },
        ] = [get(0), get(1), get(2), get(3)]
        else {
            return None;
        };
        if !(left < x
            && x < right
            && bottom < y
            && y < top
            && right - x == x - left
            && top - y == y - bottom)
        {
            continue;
        }
        let ends = [[*right, *y], [*x, *top], [*left, *y], [*x, *bottom]];
        let corners = [
            [*right, *top],
            [*left, *top],
            [*left, *bottom],
            [*right, *bottom],
        ];
        if (0..4).all(|i| {
            let Seg::Conic { a, b, apex, w } = get(i) else {
                return false;
            };
            *a == ends[i] && *b == ends[(i + 1) % 4] && *apex == corners[i] && *w == FRAC_1_SQRT_2
        }) {
            return Some(format!(
                "ellipse({}, {}, center: {})",
                right - left,
                top - bottom,
                vector([*x, *y])
            ));
        }
    }
    None
}

// Two exact encodings used for Springcraft meridians. The rectangle
// encodes the straight edges of the input sketch, never a solid edit.
fn ellipse_meridian(segs: &[Seg]) -> Option<String> {
    use brep_protocol::portable::Portable;
    use std::f64::consts::{FRAC_1_SQRT_2, FRAC_PI_2, FRAC_PI_6};
    let (a, c, low) = match segs {
        [
            Seg::Conic {
                a: start,
                apex: p,
                b: equator,
                w: u,
            },
            Seg::Conic {
                a: next,
                apex: q,
                b: top,
                w: v,
            },
            Seg::Line { a: end, b: base },
        ] => {
            let (a, c) = (equator[0], top[1]);
            if *start != [0., -c]
                || *p != [a, -c]
                || *equator != [a, 0.]
                || next != equator
                || *q != [a, c]
                || *top != [0., c]
                || end != top
                || base != start
                || *u != FRAC_1_SQRT_2
                || v != u
            {
                return None;
            }
            (a, c, -c)
        }
        [
            Seg::Line { a: base, b: rim },
            Seg::Conic {
                a: start,
                apex,
                b: tip,
                w,
            },
            Seg::Line { a: top, b: end },
        ] => {
            // Cap from latitude pi/6 to the pole. Recheck every conic
            // parameter with the same portable functions as the request.
            let c = top[1];
            let middle = (FRAC_PI_6 + FRAC_PI_2) / 2.;
            let weight = ((FRAC_PI_2 - FRAC_PI_6) / 2.).pcos();
            // Recover the same scale from either the rim or tangent
            // intersection. Division can lose the last bit. Only accept
            // a candidate which reproduces every supplied value exactly.
            let a = [
                rim[0] / FRAC_PI_6.psin_cos().1,
                apex[0] / (middle.pcos() / weight),
            ]
            .into_iter()
            .find(|a| {
                let point = |t: f64| {
                    let (s, k) = t.psin_cos();
                    [a * k, c * s]
                };
                *rim == point(FRAC_PI_6)
                    && *tip == point(FRAC_PI_2)
                    && *apex == point(middle).map(|x| x / weight)
            })?;
            if *base != [0., c / 2.]
                || start != rim
                || *w != weight
                || *top != [0., c]
                || end != base
            {
                return None;
            }
            (a, c, base[1])
        }
        _ => return None,
    };
    if !(a > 0. && c > 0. && a.is_finite() && c.is_finite()) {
        return None;
    }
    if a == c {
        // A circular meridian uses the usual three-point arcs. Retain
        // both quarters and use the axis endpoints from the line.
        let first = if low < 0. {
            format!(
                "arc({}, through: {})",
                vector([a, 0.]),
                vector(segs[0].eval(0.5).0)
            )
        } else {
            let Seg::Line { b, .. } = segs[0] else {
                return None;
            };
            format!("line({})", vector(b))
        };
        return Some(format!(
            "path({}, {first}, arc({}, through: {}))",
            vector([0., low]),
            vector([0., c]),
            vector(segs[1].eval(0.5).0)
        ));
    }
    Some(format!(
        "ellipse({}, {}) & rect({a}, {}, center: {})",
        2. * a,
        2. * c,
        c - low,
        vector([a / 2., (low + c) / 2.])
    ))
}

// A path's closing straight line is implicit. Arc witnesses come from
// Springcraft's own parameterization, never from a fitted curve.
// Exact input encodings in Springcraft generate/{faces,bodies}.rs.
// Recognise the entire closed sketch, including weights and tangent
// intersections. Never infer an ellipse by fitting an arbitrary conic.
fn clipped_ellipse(segs: &[Seg]) -> Option<String> {
    use brep_protocol::portable::Portable;
    use std::f64::consts::{FRAC_1_SQRT_2, PI};
    let line = |s: &Seg, p, q| matches!(s,Seg::Line{a,b} if *a==p && *b==q);
    match segs {
        [Seg::Conic { a, apex, b, w }, l, r] => {
            let (x, y) = (b[0], -a[1]);
            if !(x > 0.
                && y > 0.
                && x.is_finite()
                && y.is_finite()
                && *a == [0., -y]
                && *b == [x, 0.]
                && *apex == [x, -y]
                && *w == FRAC_1_SQRT_2
                && line(l, *b, [0., 0.])
                && line(r, [0., 0.], *a))
            {
                return None;
            }
            if x == y {
                let mid = x * FRAC_1_SQRT_2;
                return Some(format!(
                    "path([0, -{y}], arc([{x}, 0], through: [{mid}, -{mid}]), line([0, 0]))"
                ));
            }
            Some(format!(
                "ellipse({}, {}) & rect({x}, {y}, center: {})",
                2. * x,
                2. * y,
                vector([x / 2., -y / 2.])
            ))
        }
        [l, first, last] => {
            let t = 0.8f64.pacos();
            let y = 3. * t.psin();
            let point = |t: f64| {
                let (s, c) = t.psin_cos();
                [5. * c, 3. * s]
            };
            let arc = |s: &Seg, start: f64, end: f64| {
                let weight = ((end - start) / 2.).pcos();
                matches!(s,Seg::Conic{a,apex,b,w} if *a==point(start) && *b==point(end) && *w==weight && *apex==point((start+end)/2.).map(|v|v/weight))
            };
            (line(l, [4., -y], [4., y]) && arc(first, t, PI) && arc(last, PI, TAU - t))
                .then(|| "ellipse(10, 6) & rect(10, 8, center: [-1, 0])".into())
        }
        // Three sides of a rectangle plus a left half ellipse. Preserve
        // the negative radius when the revolution must be refused.
        [
            Seg::Line { a, b },
            side,
            top,
            Seg::Conic {
                a: p,
                apex: q,
                b: r,
                w: u,
            },
            Seg::Conic {
                a: s,
                apex: t,
                b: end,
                w: v,
            },
        ] => {
            let (width, h, d) = (b[0], -a[1], -r[0]);
            (width >= d
                && d > 0.
                && h > 0.
                && [width, h, d].iter().all(|x| x.is_finite())
                && *a == [0., -h]
                && *b == [width, -h]
                && line(side, *b, [width, h])
                && line(top, [width, h], [0., h])
                && *p == [0., h]
                && *q == [-d, h]
                && *r == [-d, 0.]
                && r == s
                && *t == [-d, -h]
                && end == a
                && *u == FRAC_1_SQRT_2
                && v == u)
                .then(|| {
                    format!(
                        "rect({width}, {}, center: [{}, 0]) + ellipse({}, {})",
                        2. * h,
                        width / 2.,
                        2. * d,
                        2. * h
                    )
                })
        }
        [floor, lower, first, last, upper, top, axis] => {
            let point = |t: f64| {
                let (s, c) = t.psin_cos();
                [6. + 3. * c, 6. + 1.5 * s]
            };
            let arc = |s: &Seg, start: f64, end: f64| {
                let half = (end - start) / 2.;
                let weight = half.pcos();
                let apex = point(start + half).map(|v| 6. + (1. / weight) * (v - 6.));
                matches!(s,Seg::Conic{a,apex:p,b,w} if *a==point(start) && *b==point(end) && *w==weight && *p==apex)
            };
            (line(floor, [0., 0.], [6., 0.])
                && line(lower, [6., 0.], [6., 4.5])
                && arc(first, 1.5 * PI, PI)
                && arc(last, PI, 0.5 * PI)
                && line(upper, [6., 7.5], [6., 12.])
                && line(top, [6., 12.], [0., 12.])
                && line(axis, [0., 12.], [0., 0.]))
            .then(|| "rect(6, 12, center: [3, 6]) - ellipse(6, 3, center: [6, 6])".into())
        }
        _ => None,
    }
}
// A quarter parabola with equal run and rise up to rotation/reflection.
// For Q(t) = (t,t²), choose stations so the square roots of the
// successive chord lengths are proportional to the parameter intervals.
// The four-point centripetal interpolant is then Q itself. See
// pilots/parabolic/tips for the equations and the independent check.
fn quarter_parabola(seg: &Seg) -> bool {
    let Seg::Conic { a, apex, b, w } = seg else { return false };
    let dx = b[0] - a[0];
    let dy = b[1] - a[1];
    *w == 1. && dx != 0. && dx.abs() == dy.abs()
        && ((apex[1] == a[1] && apex[0] - a[0] == dx / 2.)
            || (apex[0] == a[0] && apex[1] - a[1] == dy / 2.))
}

const QUARTER_STATIONS: [f64; 2] = [0.2475105807249709, 0.5556726269088509];

// Convert one cubic polynomial to four interpolation sites. For the
// public open path form, normalized square-root chords must equal the
// parameter intervals. Evaluate only the supplied Springcraft curve.
fn cubic_sites(s: &brep_protocol::model::Spline, lo: f64, hi: f64) -> Option<[[f64; 2]; 3]> {
    let at = |t: f64| s.eval(lo + (hi - lo) * t).0;
    let (a, b) = (at(0.), at(1.));
    let h = |p: [f64; 2], q: [f64; 2]| (p[0] - q[0]).hypot(p[1] - q[1]).sqrt();
    let (mut u, mut v) = (1. / 3., 2. / 3.);
    for _ in 0..96 {
        let (p, q) = (at(u), at(v));
        let (x, y, z) = (h(a, p), h(p, q), h(q, b));
        let sum = x + y + z;
        let (next_u, next_v) = (x / sum, (x + y) / sum);
        if !(0. < next_u && next_u < next_v && next_v < 1.) {
            return None;
        }
        if (next_u - u).abs().max((next_v - v).abs()) <= 16. * f64::EPSILON {
            return Some([p, q, b]);
        }
        (u, v) = (next_u, next_v);
    }
    None
}

// Springcraft contract, "Translating form": preserve one closed profile.
fn periodic_loop(s: &brep_protocol::model::Spline) -> Option<String> {
    let d = s.degree;
    let n = s.ctrl.len().checked_sub(d)?;
    let k = &s.knots;
    if !(1..=3).contains(&d)
        || n < 3
        || k.len() != n + 2 * d + 1
        || s.ctrl[n..] != s.ctrl[..d]
        || !s.ctrl.iter().flatten().all(|x| x.is_finite())
        || !k.iter().all(|x| x.is_finite())
        || !k.windows(2).all(|w| w[0] < w[1])
        || !(0..2 * d).all(|i| k[i + 1] - k[i] == k[i + n + 1] - k[i + n])
        || s.ctrl.windows(2).any(|p| p[0] == p[1])
    {
        return None;
    }
    if d == 1 {
        // On every nonempty span the two basis functions are 1-u and u.
        // Preserve every vertex, including the seam, in the supplied order.
        let points = s.ctrl[..n].iter().copied().map(vector).collect::<Vec<_>>();
        return Some(format!("polygon([\n      {}\n    ])", points.join(",\n      ")));
    }
    // Both higher-degree representations below require uniform knots.
    if !k.windows(2).all(|w| w[1] - w[0] == k[1] - k[0]) {
        return None;
    }
    if d == 3 {
        if n < 4 {
            return None;
        }
        let knots: Vec<_> = k[d..=d + n].iter().map(|&t| s.eval(t).0).collect();
        let mut chords = knots.windows(2).map(|w| {
            (w[1][0] - w[0][0]).hypot(w[1][1] - w[0][1])
        });
        let first = chords.next()?;
        // Uniform centripetal sites give the original periodic cubic
        // when the successive knot chords are equal to roundoff.
        if first > 0. && chords.all(|c| (c - first).abs() <= 16. * f64::EPSILON * first) {
            // Only plotted stations have periodic closure. The plot index
            // runs through integers. Exactly one weight is 1 and all other
            // weights vanish there, preserving the supplied site verbatim.
            let coordinate = |axis: usize| {
                knots[..n].iter().enumerate().map(|(j, p)| {
                    format!("max(0, 1 - (i - {j}) * (i - {j})) * ({})", p[axis])
                }).collect::<Vec<_>>().join(" +\n      ")
            };
            return Some(format!(
                "spline(plot(i, from: 0, to: {}, count: {n}, at: [\n      {},\n      {}\n    ]))",
                n - 1, coordinate(0), coordinate(1)
            ));
        }
        let mut items = vec![vector(knots[0])];
        for w in k[d..=d + n].windows(2) {
            let points = cubic_sites(s, w[0], w[1])?.map(vector);
            items.push(format!("spline([{}])", points.join(", ")));
        }
        return Some(format!("path(\n      {}\n    )", items.join(",\n      ")));
    }
    // A uniform quadratic span over equilateral control edges is a
    // symmetric parabola. Never snap or average the legs.
    let scale = s.ctrl.iter().flatten().fold(0_f64, |m, x| m.max(x.abs()));
    let mut lengths = s.ctrl.windows(2).map(|p| {
        (p[0][0] - p[1][0]).hypot(p[0][1] - p[1][1])
    });
    let first = lengths.next()?;
    if first <= scale * f64::EPSILON * 16.
        || lengths.any(|h| (h - first).abs() > scale * f64::EPSILON * 16.)
    {
        return None;
    }
    // Use the upstream curve evaluator at each knot and half knot.
    // The middle station goes into a spline, never a line segment.
    let mut items = vec![vector(s.eval(k[d]).0)];
    for span in k[d..=d+n].windows(2) {
        let mid = s.eval(span[0].midpoint(span[1])).0;
        let end = s.eval(span[1]).0;
        items.push(format!("spline([{}, {}])", vector(mid), vector(end)));
    }
    Some(format!("path(\n      {}\n    )", items.join(",\n      ")))
}

fn wire(segs: &[Seg]) -> Result<String> {
    if let [Seg::Spline(s)] = segs {
        return periodic_loop(s).ok_or_else(|| "periodic control spline".into());
    }
    if let Some(ellipse) = ellipse_meridian(segs)
        .or_else(|| cardinal_ellipse(segs))
        .or_else(|| clipped_ellipse(segs))
    {
        return Ok(ellipse);
    }
    if let Some([a, b]) = ellipse_axes(segs) {
        return Ok(format!("ellipse({}, {})", 2. * a, 2. * b));
    }
    if let [
        Seg::Arc {
            center,
            radius,
            sweep,
            ..
        },
    ] = segs
        && sweep.abs() == TAU
    {
        return Ok(format!("circle(r: {radius}, center: {})", vector(*center)));
    }
    for s in segs {
        match s {
            Seg::Line { .. } => (),
            Seg::Arc { sweep, .. } if sweep.abs() < TAU && *sweep != 0. => (),
            Seg::Arc { .. } => return Err("arc sweep cannot be preserved".into()),
            Seg::Gn { .. } => return Err("Gn curve".into()),
            // The documented three-sample parabolic arch applies to
            // equal chords. Weight one makes the conic polynomial.
            Seg::Conic { a, apex, b, w }
                if *w == 1.
                    && a != b
                    && (0..2).any(|j| {
                        a[j] == b[j] && apex[j] != a[j] && 2. * apex[1 - j] == a[1 - j] + b[1 - j]
                    }) =>
            {
                ()
            }
            Seg::Conic { .. } if quarter_parabola(s) => (),
            Seg::Conic { .. } => return Err("rational conic".into()),
            Seg::Spline(_) => return Err("periodic control spline".into()),
            _ => return Err("unknown curve".into()),
        }
    }
    // A polygon lists each visit to a vertex explicitly. Keep a point
    // contact in one ordered loop, without splitting it into regions.
    if segs.len() >= 3
        && segs.iter().enumerate().all(|(i, seg)| {
            matches!((seg, &segs[(i + 1) % segs.len()]),
            (Seg::Line { a, b }, Seg::Line { a: next, .. }) if a != b && b == next)
        })
    {
        let vertices: Vec<_> = segs
            .iter()
            .map(|seg| match seg {
                Seg::Line { a, .. } => *a,
                _ => unreachable!(),
            })
            .collect();
        if vertices
            .iter()
            .enumerate()
            .any(|(i, a)| vertices[..i].contains(a))
        {
            let points = vertices
                .into_iter()
                .map(vector)
                .collect::<Vec<_>>()
                .join(", ");
            return Ok(format!("polygon([{points}])"));
        }
    }
    let first = segs.first().ok_or("empty loop")?;
    // A reversal on the same circle must keep the common centre. Fitting
    // each arc through a rounded midpoint can split a retraced sector.
    let shared_circle = if let Seg::Arc {
        center,
        radius,
        sweep,
        ..
    } = first
    {
        segs.iter()
            .all(|s| matches!(s, Seg::Arc {center:c, radius:r, ..} if c==center && r==radius))
            && segs
                .iter()
                .any(|s| matches!(s, Seg::Arc {sweep:d,..} if d.signum()!=sweep.signum()))
    } else {
        false
    };
    let start = match first {
        Seg::Line { a, .. } => *a,
        _ => match segs.last() {
            Some(Seg::Line { b, .. }) => *b,
            _ => first.eval(0.).0,
        },
    };
    let mut items = vec![vector(start)];
    for (i, seg) in segs.iter().enumerate() {
        match seg {
            Seg::Line { b, .. } if i + 1 < segs.len() => {
                items.push(format!("line({})", vector(*b)))
            }
            Seg::Line { .. } => (),
            Seg::Conic { b, .. } if quarter_parabola(seg) => {
                let [u, v] = QUARTER_STATIONS;
                items.push(format!(
                    "spline([{}, {}, {}])",
                    vector(seg.eval(u).0),
                    vector(seg.eval(v).0),
                    vector(*b)
                ));
            }
            Seg::Conic { b, .. } => {
                // The first station is the path's current point. Pass
                // the exact midpoint of the quadratic, never its pole.
                items.push(format!(
                    "spline([{}, {}])",
                    vector(seg.eval(0.5).0),
                    vector(*b)
                ));
            }
            Seg::Arc { center, sweep, .. } => {
                let end = match segs.get(i + 1) {
                    Some(Seg::Line { a, .. }) => *a,
                    None => start,
                    _ => seg.eval(1.).0,
                };
                if shared_circle {
                    let way = if *sweep > 0. { "ccw" } else { "cw" };
                    items.push(format!(
                        "arc({}, center: {}, way: {way})",
                        vector(end),
                        vector(*center)
                    ));
                    continue;
                }
                items.push(format!(
                    "arc({}, through: {})",
                    vector(end),
                    vector(seg.eval(0.5).0)
                ));
            }
            _ => unreachable!(),
        }
    }
    Ok(format!("path({})", items.join(", ")))
}

// The final two CSV fields are plain tokens and a pinned URL. Earlier
// columns may contain quoted commas. Validate generated calls, including
// helpers nested in expressions and methods on named features.
pub fn check_commands(text: &str) -> Result<()> {
    static ALLOWED: std::sync::OnceLock<std::collections::BTreeSet<&str>> = std::sync::OnceLock::new();
    let allowed = ALLOWED.get_or_init(|| {
        include_str!("../evidence/operations.csv").lines().filter_map(|row| {
            let mut fields = row.rsplitn(3, ',');
            let url = fields.next()?;
            let command = fields.next()?;
            if command.is_empty() || !row.starts_with(&format!("command.{command},,public,")) {
                return None;
            }
            let (repo, tail) = url.strip_prefix("https://github.com/")?.split_once("/blob/")?;
            let (sha, path) = tail.split_once('/')?;
            let path = path.split('#').next()?;
            let design = path.ends_with(".part") || path.ends_with(".part.txt");
            let adapter = repo == "theironchef/cads-last-stand"
                && sha == "2c47b14d64112896ef5e129b0d7a28994a96e2cf"
                && path == "adapters/threedbuilds.py";
            (sha.len() == 40 && sha.bytes().all(|b| b.is_ascii_hexdigit())
                && !repo.starts_with("pzfreo/") && (design || adapter)).then_some(command)
        }).collect()
    });
    let mut depth = 0;
    for chunk in text.split('"').step_by(2) {
        // The serializer emits numeric products inside argument lists.
        // A product of sketch regions is never a public intersection.
        if chunk.contains('&') && !allowed.contains("&") {
            return Err("missing sketch intersection evidence".into());
        }
        for (i, c) in chunk.char_indices() {
            match c {
                '(' => depth += 1,
                ')' => depth -= 1,
                '*' => {
                    let right = chunk[i+1..].trim_start().split_once('(');
                    if depth == 0 || right.is_some_and(|(name, _)| matches!(name.trim(),
                        "ellipse" | "rect" | "path" | "circle" | "polygon"))
                    {
                        return Err("use & for sketch intersection".into());
                    }
                }
                _ => {}
            }
        }
        for (pos, _) in chunk.match_indices('(') {
            let name = chunk[..pos].trim_end().rsplit(|c: char| !c.is_alphanumeric() && c != '_')
                .next().unwrap();
            if !name.is_empty() && (!allowed.contains(name)
                || matches!(name, "union" | "difference" | "intersection" | "directEdit" | "precisionSweep" | "readStep"))
            {
                return Err(format!("no permitted public evidence for {name}"));
            }
        }
        for line in chunk.lines() {
            if let Some(word) = line.split_whitespace().next()
                && matches!(word, "part" | "sketch" | "frame") && !allowed.contains(word)
            {
                return Err(format!("missing declaration evidence for {word}"));
            }
        }
    }
    Ok(())
}

#[derive(Default, Clone)]
pub struct Document {
    v3: bool,
    combined: bool,
    pub siblings: std::collections::BTreeMap<String, String>,
    extrusion: Option<(String, Frame, f64)>,
    body: String,
    count: usize,
    pub alternatives: Vec<String>,
}

impl Document {
    pub fn finish(&self) -> String {
        let version = if self.v3 { 3 } else { 2 };
        let text = format!("partdown {version}\npart \"Springcraft\" {{\n{}}}\n", self.body);
        check_commands(&text).expect("unaudited Partdown program");
        text
    }

    fn feature(&mut self, expr: String) -> String {
        let name = format!("solid{}", self.count);
        writeln!(self.body, "  {name} = {expr}").unwrap();
        self.count += 1;
        name
    }

    pub fn input(&mut self) -> String {
        self.feature("import(\"input.step\")".into())
    }

    /// STEP origin is a source frame, so import maps p to Fᵀ(p − o).
    /// For the requested R p + t, use F = Rᵀ and o = −Rᵀ t.
    pub fn placed_input(&mut self, m: [[f64; 4]; 3]) -> Result<String> {
        // One placed import maps p to D R (p - o). The row lengths
        // give D and o = -Rᵀ D⁻¹ t. Preserve uniform output byte for byte.
        let roundoff = 32. * f64::EPSILON;
        let mut scales = [1.; 3];
        if cfg!(feature = "inferred") {
            let lengths = m.map(|r| r[..3].iter().map(|x| x*x).sum::<f64>().sqrt());
            if lengths.iter().any(|s| !s.is_finite() || *s <= 0.) {
                return Err("invalid scale".into());
            }
            let first = if (lengths[0] - 1.).abs() > roundoff { lengths[0] } else { 1. };
            scales = lengths.map(|s| if (s / first - 1.).abs() <= roundoff { first } else { s });
        }
        let m = [0, 1, 2].map(|i| m[i].map(|v| v / scales[i]));
        let [x, y, z] = m.map(|[a, b, c, _]| [a, b, c]);
        let dot = |a: [f64; 3], b: [f64; 3]| a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
        let cross = [
            z[1] * x[2] - z[2] * x[1],
            z[2] * x[0] - z[0] * x[2],
            z[0] * x[1] - z[1] * x[0],
        ];
        // Reject shears and reflections even after removing the row scales.
        if !m.iter().flatten().all(|v| v.is_finite())
            || (dot(x, x) - 1.).abs() > roundoff
            || (dot(z, z) - 1.).abs() > roundoff
            || dot(x, z).abs() > roundoff
            || (0..3).any(|k| (cross[k] - y[k]).abs() > roundoff)
        {
            return Err("STEP placement requires a proper rigid motion".into());
        }
        let origin = [0, 1, 2].map(|k| -(0..3).map(|i| m[i][k] * m[i][3]).sum::<f64>());
        if !origin.iter().all(|v| v.is_finite()) {
            return Err("nonfinite source frame".into());
        }
        let suffix = if scales != [1.; 3] { format!(", scale: {}", vector(scales)) } else { String::new() };
        Ok(self.feature(format!(
            "import(\"input.step\", origin: place(origin: {}, z: {}, x: {}){suffix})",
            vector(origin),
            vector(z),
            vector(x)
        )))
    }

    /// Use Springcraft's plane basis for both the STEP import and its inverse.
    /// Local height is dot(p - origin, normal), so half 1 is returned first.
    pub fn split_input(&mut self, plane: &Frame, positive: bool) -> String {
        self.feature(format!(
            "import(\"input.step\", origin: place(origin: {}, z: {}, x: {}))",
            vector(plane.origin),
            vector(plane.z),
            vector(plane.x)
        ));
        self.feature(format!("split(by: xy(0), half: {})", u8::from(positive)))
    }

    pub fn to_world(plane: &Frame) -> [[f64; 4]; 3] {
        [0, 1, 2].map(|i| [plane.x[i], plane.y[i], plane.z[i], plane.origin[i]])
    }

    fn sketch(
        &mut self,
        profile: &Profile,
        frame: &Frame,
        turn: bool,
        h: f64,
        index: usize,
    ) -> Result<String> {
        let outer = region_outer(profile)?;
        let name = format!("plan{}_{}", self.count, index);
        // Springcraft meridians have local axes X,Z. For lofts leave the
        // section translation as a Partdown expression, in the given frame.
        let z = if turn { frame.y.map(|x| -x) } else { frame.z };
        let origin = if h == 0. {
            vector(frame.origin)
        } else {
            let coords =
                [0, 1, 2].map(|i| format!("{} + ({h}) * ({})", frame.origin[i], frame.z[i]));
            format!("[{}]", coords.join(", "))
        };
        let plane = if !turn && *frame == Frame::at([0.; 3]) {
            format!("xy({h})")
        } else {
            format!(
                "place(origin: {origin}, z: {}, x: {})",
                vector(z),
                vector(frame.x)
            )
        };
        writeln!(self.body, "  sketch {name} on {plane} {{").unwrap();
        let mut names = Vec::new();
        for (i, segments) in profile.loops.iter().enumerate() {
            let id = format!("loop{}_{}_{}", self.count, index, i);
            writeln!(self.body, "    {id} = {}", wire(segments)?).unwrap();
            names.push(id);
        }
        if let Some(outer) = outer {
            // Move only the minuend, preserving the order of holes.
            names[..=outer].rotate_right(1);
            writeln!(
                self.body,
                "    region{}_{} = {}",
                self.count,
                index,
                names.join(" - ")
            )
            .unwrap();
        }
        self.body.push_str("  }\n");
        Ok(name)
    }

    pub fn loft(&mut self, frame: &Frame, sections: &[(&Profile, f64)]) -> Result<String> {
        let mut names = vec![];
        for (i, (profile, h)) in sections.iter().enumerate() {
            names.push(self.sketch(profile, frame, false, *h, i)?);
        }
        Ok(self.feature(format!("loft([{}])", names.join(", "))))
    }

    // Opt-in diagnostic. One native finite batch cut, never a tool union.
    // Each station is the complete original cylinder in the entry frame.
    pub fn batch_drill(&mut self, tools: &[Primitive]) -> Result<String> {
        let err = "batch drill needs identical upright finite cylinders on one plane";
        let Some(Primitive::Cylinder { frame, radius, height }) = tools.first() else {
            return Err(err.into());
        };
        if self.count == 0 || !(*height > 0. && *radius > 0.) {
            return Err(err.into());
        }
        let z = frame.origin[2];
        let mut positions = Vec::new();
        for tool in tools {
            let [x, y, _] = tool.frame().origin;
            let expected = Primitive::Cylinder {
                frame: Frame::at([x, y, z]),
                radius: *radius,
                height: *height,
            };
            if *tool != expected {
                return Err(err.into());
            }
            positions.push(format!("    [{x}, 0 - ({y})]"));
        }
        writeln!(self.body, "  frame entry = place(origin: [0, 0, {z}], z: [0, 0, -1], x: [1, 0, 0])").unwrap();
        Ok(self.feature(format!(
            "hole(entry, at: [\n{}\n  ], d: {}, depth: {height})",
            positions.join(",\n"), 2. * radius
        )))
    }

    // Springcraft names a translated pattern as a union_all. Use a single
    // additive feature. Spell out the supplied coordinates in Partdown
    // even when the seed is away from zero. Do not infer a circular array.
    pub fn translated_union(&mut self, tools: &[Primitive]) -> Result<String> {
        let unsupported = "no direct union_all mapping";
        let [first, _, ..] = tools else {
            return Err(unsupported.into());
        };
        let origin = first.frame().origin;
        let mut offsets = Vec::new();
        for (i, tool) in tools.iter().enumerate() {
            let mut translated = first.clone();
            let at = tool.frame().origin;
            match &mut translated {
                Primitive::Extrude { frame, .. } if origin == [0.; 3] => frame.origin = at,
                Primitive::Cylinder { frame, .. } => frame.origin = at,
                _ => return Err(unsupported.into()),
            }
            if &translated != tool || tools[..i].iter().any(|p| p.frame().origin == at) {
                return Err(unsupported.into());
            }
            let components = [0, 1, 2].map(|j| match (at[j], origin[j]) {
                (x, y) if x == y => "0".to_string(),
                (x, 0.) => x.to_string(),
                (x, y) => format!("{x} - ({y})"),
            });
            offsets.push(format!("[{}]", components.join(", ")));
        }
        let seed = self.direct(first)?;
        Ok(self.feature(format!("repeat({seed}, at: [{}])", offsets.join(", "))))
    }

    pub fn direct(&mut self, p: &Primitive) -> Result<String> {
        self.primitive(p, false)
    }

    fn primitive(&mut self, p: &Primitive, permit: bool) -> Result<String> {
        // A direct arm always wins, including when its input cannot be
        // serialized or a compiler later refuses it. Never retry.
        match p {
            Primitive::Extrude {
                frame,
                profile,
                height,
            } => {
                let plan = self.sketch(profile, frame, false, 0., 0)?;
                let name = self.feature(format!("extrude({plan}, {height})"));
                self.extrusion = Some((name.clone(), *frame, *height));
                Ok(name)
            }
            Primitive::Sweep {
                frame,
                profile,
                path,
            } => {
                use brep_protocol::model::{
                    PathSeg::{Arc, Line},
                    add, scale,
                };
                let [Line { length: a }, Arc { radius, angle }, rest @ ..] = path.as_slice() else {
                    return Err("sweep needs an initial line and circular bend".into());
                };
                // An arc ending at its tangent point has no trailing line.
                let b = match rest {
                    [] => 0.,
                    [Line { length }] if *length > 0. => *length,
                    _ => return Err("sweep needs separate bend radii".into()),
                };
                if !(*angle > 0. && *angle < std::f64::consts::PI && *a > 0. && *radius > 0.) {
                    return Err("unsupported sweep bend dimensions".into());
                }
                // Partdown takes the intersection of the two tangents.
                // Each tangent point is R tan(angle/2) from this corner.
                let (sin, cos) = angle.sin_cos();
                let setback = radius * (angle / 2.).tan();
                let corner = add(frame.origin, scale(frame.z, a + setback));
                let outgoing = add(scale(frame.x, sin), scale(frame.z, cos));
                let end = add(corner, scale(outgoing, b + setback));
                let plan = self.sketch(profile, frame, false, 0., 0)?;
                let stations = [frame.origin, corner, end].map(vector).join(", ");
                Ok(self.feature(format!(
                    "sweep({plan}, along: [{stations}], bend: {radius})"
                )))
            }
            Primitive::SweepPath {
                frame,
                profile,
                path,
                twist,
            } if twist.is_finite()
                && *twist != 0.
                && path.degree == 3
                && path.knots == [0., 0., 0., 0., 1., 1., 1., 1.]
                && path.ctrl.len() == 4
                && path.ctrl[0] == [0.; 3]
                && path.ctrl.iter().all(|p| p[0] == 0. && p[1] == 0.)
                && path.ctrl.windows(2).all(|p| p[1][2] > p[0][2]) =>
            {
                // A straight spine has a constant transport frame. The
                // twist therefore rotates the original transverse sketch
                // about local Z in direct proportion to axial distance.
                let axis = format!("spindle{}", self.count);
                writeln!(
                    self.body,
                    "  frame {axis} = place(origin: {}, z: {}, x: {})",
                    vector(frame.origin),
                    vector(frame.z),
                    vector(frame.x)
                )
                .unwrap();
                let plan = self.sketch(profile, frame, false, 0., 0)?;
                let turns = twist.abs() / TAU;
                let hand = if *twist < 0. { ", hand: left" } else { "" };
                let pitch = path.ctrl[3][2] / turns;
                Ok(self.feature(format!(
                    "sweep({plan}, along: helix(pitch: {pitch}, turns: {turns}, about: {axis}{hand}))"
                )))
            }
            Primitive::Screw {
                frame,
                profile,
                rise,
                angle,
            } if *rise > 0. && *angle > 0. => {
                // A screw carries its axial section by a rotation and a
                // translation. Pitch is travel per turn, rise is per radian.
                let axis = format!("spindle{}", self.count);
                writeln!(
                    self.body,
                    "  frame {axis} = place(origin: {}, z: {}, x: {})",
                    vector(frame.origin),
                    vector(frame.z),
                    vector(frame.x)
                )
                .unwrap();
                let plan = self.sketch(profile, frame, true, 0., 0)?;
                Ok(self.feature(format!(
                    "sweep({plan}, along: helix(pitch: {}, turns: {}, about: {axis}))",
                    rise * TAU,
                    angle / TAU
                )))
            }
            Primitive::Revolve {
                frame,
                profile,
                angle,
            } => {
                let plan = self.sketch(profile, frame, true, 0., 0)?;
                let arg = if *angle == TAU {
                    String::new()
                } else {
                    // Springcraft turns X toward Y. Positive Partdown XZ turns X
                    // toward -Y. The local angle convention must travel with the sketch.
                    format!(", angle: {} deg", -angle.to_degrees())
                };
                Ok(self.feature(format!("revolve({plan}, axis: y, at: 0{arg})")))
            }
            Primitive::Loft {
                frame,
                profile,
                height,
                top,
                ..
            } => self.loft(frame, &[(profile, 0.), (top, *height)]),
            // Direct constructor requests use the two-station tube capability.
            // Existing stand-in selections keep their recorded capability set.
            Primitive::Cylinder {
                frame,
                radius,
                height,
            } if !permit => {
                if *height < 0. {
                    return Err("two endpoints cannot preserve negative height".into());
                }
                let end = [0, 1, 2].map(|i| frame.origin[i] + height * frame.z[i]);
                Ok(self.feature(format!(
                    "tube(along: [{}, {}], d: {})",
                    vector(frame.origin),
                    vector(end),
                    radius * 2.
                )))
            }
            Primitive::Box { .. }
            | Primitive::Cylinder { .. }
            | Primitive::Sphere { .. }
            | Primitive::Cone { .. }
            | Primitive::Torus { .. }
                if permit =>
            {
                let supplied = p.stand_in().ok_or_else(|| p.kind().to_string())?;
                self.alternatives
                    .push(format!("{} -> {}", p.kind(), supplied.kind()));
                self.primitive(&supplied, false)
            }
            _ => Err(format!("no direct {} constructor", p.kind())),
        }
    }

    pub fn shape(&mut self, s: &Shape, permit: bool) -> Result<String> {
        match s {
            Shape::Prim(p @ Primitive::Cylinder { .. }) => self.direct(p),
            Shape::Prim(p) => self.primitive(p, permit),
            Shape::Bool(op, left, right) => {
                self.shape(left, permit)?;
                self.combine(*op, right, permit)
            }
        }
    }

    pub fn combine(&mut self, op: Op, right: &Shape, permit: bool) -> Result<String> {
        let mut tool = Document::default();
        tool.shape(right, permit)?;
        Ok(self.boolean(op, tool))
    }

    // Sibling paths are relative to the calling file. Give each subtree a
    // separate prefix so nested tools never shadow another part's inputs.
    pub fn bundle(&self, file: &str, prefix: &str) -> std::collections::BTreeMap<String, String> {
        let rename = |text: &str| {
            let mut out = String::new();
            for (i, token) in text.split('"').enumerate() {
                if i != 0 { out.push('"'); }
                if i % 2 == 1 && self.siblings.contains_key(token) { out.push_str(prefix); }
                out.push_str(token);
            }
            out
        };
        let mut files = std::collections::BTreeMap::from([(file.to_string(), rename(&self.finish()))]);
        for (name, text) in &self.siblings {
            assert!(files.insert(format!("{prefix}{name}"), rename(text)).is_none());
        }
        files
    }

    fn attach(&mut self, stem: &str, child: Document) -> String {
        let file = format!("{stem}.part");
        for (name, text) in child.bundle(&file, &format!("{stem}-")) {
            assert!(self.siblings.insert(name, text).is_none());
        }
        self.alternatives.extend(child.alternatives);
        file
    }

    pub fn boolean(&mut self, op: Op, tool: Document) -> String {
        let stem = if self.siblings.contains_key("b.part") {
            format!("b{}", self.count)
        } else {
            "b".to_owned()
        };
        let file = self.attach(&stem, tool);
        self.combined = true;
        self.extrusion = None;
        self.feature(match op {
            Op::Union => format!(r#"import("{file}")"#),
            Op::Difference => format!(r#"cut(import: "{file}")"#),
            Op::Intersection => format!(r#"cut(import: "{file}", outside: true)"#),
        })
    }

    // For inward offsets on straight walls the original outline already
    // contains the whole removed strip. Never construct a new mask.
    pub fn local_offset(&mut self, p: &Primitive, f: &Feature) -> Result<String> {
        let missing = || "no direct offset_faces mapping".to_string();
        let [point] = f.points.as_slice() else {
            return Err(missing());
        };
        if self.count != 0 || f.act != Act::OffsetFaces || f.size >= 0. {
            return Err(missing());
        }
        let supplied;
        let stock = if matches!(p, Primitive::Box { .. }) {
            supplied = p.stand_in().ok_or_else(missing)?;
            self.alternatives
                .push(format!("{} -> {}", p.kind(), supplied.kind()));
            &supplied
        } else {
            p
        };
        let Primitive::Extrude {
            frame,
            profile,
            height,
        } = stock
        else {
            return Err(missing());
        };
        let [wire] = profile.loops.as_slice() else {
            return Err(missing());
        };
        if *height <= 0. || !matches!(wire.len(), 4 | 6) {
            return Err(missing());
        }
        let mut vertices = vec![];
        for (i, seg) in wire.iter().enumerate() {
            let Seg::Line { a, b } = seg else {
                return Err(missing());
            };
            if !matches!(&wire[(i+1)%wire.len()],Seg::Line{a,..} if a==b) {
                return Err(missing());
            }
            vertices.push(*a);
        }
        let w = vertices[1][0];
        let h = vertices.last().unwrap()[1];
        let t = vertices[2][1];
        let s = vertices[3][0];
        let candidates = if vertices == [[0., 0.], [w, 0.], [w, h], [0., h]] && w > 0. && h > 0. {
            vec![(0, h), (1, w), (2, h), (3, w)]
        } else if vertices == [[0., 0.], [w, 0.], [w, t], [s, t], [s, h], [0., h]]
            && w > s
            && s > 0.
            && h > t
            && t > 0.
        {
            // The original sketch also covers the full strip above the
            // lower shelf when the high wall is recessed flush with it.
            if s == t {
                vec![(3, t)]
            } else if f.size == t - h {
                vec![(4, h)]
            } else {
                return Err(missing());
            }
        } else {
            return Err(missing());
        };
        for (i, depth) in candidates {
            if -f.size >= depth {
                continue;
            }
            let a = vertices[i];
            let b = vertices[(i + 1) % vertices.len()];
            // Identify the segment only. Pass the unchanged selector to PartUp.
            if (0..3).all(|j| {
                let mid = frame.origin[j]
                    + (a[0] + b[0]) * 0.5 * frame.x[j]
                    + (a[1] + b[1]) * 0.5 * frame.y[j]
                    + height * 0.5 * frame.z[j];
                (point[j] - mid).abs()
                    <= 32. * f64::EPSILON * (1. + frame.origin[j].abs() + w + h + height)
            }) {
                // Use the supplied sketch frame as the document basis. The
                // worker places the result by STEP import for nonidentity frames.
                let local = Frame::at([0.; 3]);
                let base = self.direct(&Primitive::Extrude {
                    frame: local,
                    profile: profile.clone(),
                    height: *height,
                })?;
                let witness = if *frame == local {
                    vector(*point)
                } else if frame.origin == [0.; 3]
                    && frame.x == [1., 0., 0.]
                    && frame.y == [0., 0., 1.]
                    && frame.z == [0., -1., 0.]
                {
                    // Input XZ basis. Preserve the original components without
                    // writing out all nine terms of a signed permutation.
                    format!("[{}, {}, 0 - ({})]", point[0], point[2], point[1])
                } else {
                    let coordinates = [frame.x, frame.y, frame.z].map(|axis| {
                        [0, 1, 2]
                            .map(|j| {
                                format!("({} - ({})) * ({})", point[j], frame.origin[j], axis[j])
                            })
                            .join(" + ")
                    });
                    format!("[{}]", coordinates.join(", "))
                };
                return Ok(self.feature(format!(
                    "offset({base}.side(loop0_0_0.seg[{i}]).near({}), by: {}, within: plan0_0)",
                    witness, f.size
                )));
            }
        }
        Err(missing())
    }

    // Both boundary chains of an unedited cylinder are closed circles.
    // Springcraft api.md, fillet_variable: with equal radii there is no
    // starting end for "from" to pick. PartUp selects the edge itself.
    pub fn closed_rim(&mut self, p: &Primitive, f: &Feature) -> Result<String> {
        let (Primitive::Cylinder { .. }, Act::FilletVariable, [edge, _from], [end]) =
            (p, f.act, f.points.as_slice(), f.radii.as_slice())
        else {
            return Err("no direct fillet_variable mapping".into());
        };
        if !f.size.is_finite() || f.size <= 0. || f.size != *end {
            return Err("no direct fillet_variable mapping".into());
        }
        Ok(self.feature(format!(
            "fillet(edges(near: {}), {})",
            vector(*edge),
            f.size
        )))
    }

    // The public writer uses ordered radius stations. Springcraft's edge
    // witness can be anywhere on the chain, so never reflect it as a midpoint.
    pub fn variable(&mut self, p: &Primitive, f: &Feature) -> Result<String> {
        if !cfg!(feature = "inferred") || matches!(p, Primitive::Cylinder { .. }) {
            return self.closed_rim(p, f);
        }
        let ([edge, from], [end]) = (f.points.as_slice(), f.radii.as_slice()) else {
            return Err("variable fillet needs two stations".into());
        };
        let alt;
        let p = if matches!(p, Primitive::Box { .. }) {
            alt = p.stand_in().ok_or("missing box stand-in")?;
            &alt
        } else { p };
        let Primitive::Extrude { frame, profile, height } = p else {
            return Err("unknown variable fillet endpoints".into());
        };
        let world = |xy: [f64; 2], z: f64| [0, 1, 2].map(|i|
            frame.origin[i] + frame.x[i]*xy[0] + frame.y[i]*xy[1] + frame.z[i]*z);
        let near = |a: [f64; 3], b: [f64; 3]| (0..3).all(|i|
            (a[i]-b[i]).abs() <= 128. * f64::EPSILON * (1. + height.abs() + a[i].abs() + b[i].abs()));
        let pair = |a, b| if near(*from, a) { Some(b) } else if near(*from, b) { Some(a) } else { None };
        let mut far = None;
        for seg in profile.loops.iter().flatten() {
            match seg {
                Seg::Line { a, .. } => {
                    let z = (0..3).map(|i| (edge[i]-frame.origin[i])*frame.z[i]).sum::<f64>();
                    if z > 0. && z < *height && near(*edge, world(*a, z)) {
                        far = pair(world(*a, 0.), world(*a, *height));
                    }
                }
                Seg::Arc { center, radius, sweep, .. } if sweep.abs() == TAU / 2. => {
                    for z in [0., *height] {
                        let centre = world(*center, z);
                        let delta = [0, 1, 2].map(|i| edge[i]-centre[i]);
                        let axial = (0..3).map(|i| delta[i]*frame.z[i]).sum::<f64>();
                        let r = delta.iter().map(|v| v*v).sum::<f64>().sqrt();
                        if near([axial, r, z], [0., *radius, z]) {
                            far = pair(world(seg.eval(0.).0, z), world(seg.eval(1.).0, z));
                        }
                    }
                }
                _ => {}
            }
        }
        let to = far.ok_or("cannot establish both fillet stations")?;
        Ok(self.station_fillet(*edge, *from, to, f.size, *end))
    }

    pub fn crossed_variable(&mut self, stock: &Shape, f: &Feature) -> Result<String> {
        if cfg!(feature = "inferred") && self.combined && f.act == Act::FilletVariable
            && let ([edge, from], [end]) = (f.points.as_slice(), f.radii.as_slice())
            && let Some(to) = crossed::opposite(stock, *edge, *from)
        {
            return Ok(self.station_fillet(*edge, *from, to, f.size, *end));
        }
        Err("no direct fillet_variable mapping".into())
    }

    fn station_fillet(&mut self, edge: [f64; 3], from: [f64; 3], to: [f64; 3],
                      start: f64, end: f64) -> String {
        self.feature(format!("fillet(edges(near: {}), [{start}, {end}], at: [{}, {}])",
            vector(edge), vector(from), vector(to)))
    }

    // PROVENANCE.md, Partdown 2 adapter evidence. These are single edits.
    // '+' across offset picks is inferred from the other face operations.
    fn adapter_edit(&mut self, base: &str, f: &Feature) -> Result<Option<String>> {
        let face = |p| format!("{base}.near({})", vector(p));
        let faces = || f.points.iter().copied().map(face).collect::<Vec<_>>().join(" + ");
        let expr = match (f.act, f.points.as_slice(), f.radii.as_slice()) {
            (Act::DeleteFaces, [_, ..], []) => format!("delete({})", faces()),
            (Act::OffsetFaces, [_, ..], []) => format!("offset({}, by: {})", faces(), f.size),
            (Act::MoveFaces, [_, ..], []) => {
                let m = f.matrix.ok_or("missing face motion")?;
                // Rigid conjugation introduces rounding noise even for translations.
                if !m.iter().flatten().all(|x| x.is_finite()) || (0..3).any(|i|
                    (0..3).any(|j| (m[i][j] - if i == j { 1. } else { 0. }).abs() > 32. * f64::EPSILON))
                {
                    return Err("face move requires rotation".into());
                }
                format!("move({}, by: {})", faces(), vector(m.map(|row| row[3])))
            }
            (Act::FullRound, [a, middle, b], []) =>
                format!("fillet(between: [{}, {}], full: {})", face(*a), face(*b), face(*middle)),
            _ if !cfg!(feature = "adapter-v2") => return Ok(None),
            (Act::Shell, [], []) => format!("shell(wall: {})", f.size),
            (Act::ChamferTwo, [edge, along], [second]) =>
                format!("chamfer(edges(near: {}), [{}, {second}], along: {})",
                        vector(*edge), f.size, face(*along)),
            (Act::Draft, [_, ..], []) => {
                let (origin, pull) = f.pull.ok_or("missing draft plane")?;
                // atan(tan(a)) would silently wrap the invalid >90° probes.
                let angle = if f.size.abs() < TAU / 4. {
                    format!("atan({})", f.size.tan())
                } else {
                    format!("{} deg", f.size.to_degrees())
                };
                let x = Frame::along(origin, pull).x;
                let name = format!("neutral{}", self.count);
                writeln!(self.body, "  frame {name} = place(origin: {}, z: {}, x: {})",
                    vector(origin), vector(pull), vector(x)).unwrap();
                format!("draft({}, angle: {angle}, from: {name})", faces())
            }
            _ => return Ok(None),
        };
        Ok(Some(self.feature(expr)))
    }

    // Resolve the original witnesses in the extrusion frame. On a rim,
    // exactly one adjacent face is a cap. Springcraft names the d1 face,
    // whereas the preview accepts the cap as its reference face. When
    // the witness names the wall, d2 belongs to the cap and d1 to the wall.
    fn setbacks(&self, base: &str, edge: [f64; 3], face: [f64; 3], d1: f64, d2: f64)
        -> (String, f64, f64)
    {
        if let Some((name, frame, height)) = &self.extrusion
            && name == base
        {
            let axial = |point: [f64; 3]| -> f64 {
                (0..3).map(|i| (point[i] - frame.origin[i]) * frame.z[i]).sum()
            };
            let on = |point: [f64; 3], h: f64| {
                let z = axial(point);
                let scale = point.iter().chain(&frame.origin).fold(h.abs().max(1.), |a, b| a.max(b.abs()));
                (z - h).abs() <= 32. * f64::EPSILON * scale
            };
            for (cap, h) in [("start", 0.), ("end", *height)] {
                if on(edge, h) {
                    if on(face, h) {
                        return (format!("{base}.{cap}"), d1, d2);
                    }
                    if !on(face, 0.) && !on(face, *height) && axial(face) > 0. && axial(face) < *height {
                        return (format!("{base}.{cap}"), d2, d1);
                    }
                }
            }
        }
        (format!("{base}.near({})", vector(face)), d1, d2)
    }

    pub fn edit(&mut self, base: &str, f: &Feature) -> Result<String> {
        // Face selectors belong to a named feature. Once combined, the
        // current body must be imported as a single feature before picking.
        let imported;
        let base = if self.combined && !f.points.is_empty()
            && matches!(f.act, Act::Shell | Act::ChamferTwo | Act::Draft | Act::FullRound
                | Act::DeleteFaces | Act::MoveFaces | Act::OffsetFaces)
        {
            let previous = std::mem::take(self);
            let file = self.attach("stock", previous);
            imported = self.feature(format!(r#"import("{file}")"#));
            &imported
        } else { base };
        // Evidence and inference boundaries are in evidence/operations.csv.
        // A moved request has its own stock and witnesses, never a moved result.
        if cfg!(feature = "inferred") {
            if let Some(name) = self.adapter_edit(base, f)? {
                return Ok(name);
            }
            let expr = match (f.act, f.points.as_slice(), f.radii.as_slice()) {
                (Act::Shell, [], []) => format!("shell(wall: {} mm)", f.size),
                (Act::ChamferTwo, [edge, face], [d2]) => {
                    let (along, first, second) = self.setbacks(base, *edge, *face, f.size, *d2);
                    format!(
                        "chamfer(edges(near: {}), [{first} mm, {second} mm], along: {along})",
                        vector(*edge)
                    )
                }
                (Act::Draft, points, []) if !points.is_empty() => {
                    let (origin, pull) = f.pull.ok_or("missing draft plane")?;
                    let plane = if pull == [0., 0., 1.] {
                        format!("xy({} mm)", origin[2])
                    } else {
                        format!("place(origin: {}, z: {})", vector(origin), vector(pull))
                    };
                    let faces = points.iter().map(|p| format!("{base}.near({})", vector(*p)))
                        .collect::<Vec<_>>().join(" + ");
                    format!("draft({faces}, angle: {} deg, from: {plane})", f.size.to_degrees())
                }
                _ => return self.edit_v2(base, f),
            };
            self.v3 = true;
            return Ok(self.feature(expr));
        }
        self.edit_v2(base, f)
    }

    fn edit_v2(&mut self, base: &str, f: &Feature) -> Result<String> {
        // A single selected chain has one radius. Springcraft applies a
        // setback only where three named edges meet (generate/posts.rs).
        let single_radius = match (f.act, f.radii.as_slice()) {
            (Act::FilletRadii, [r]) => Some(*r),
            (Act::FilletSetback, [d]) if d.is_finite() && *d > f.size => Some(f.size),
            _ => None,
        };
        if let ([point], Some(radius)) = (f.points.as_slice(), single_radius)
            && radius.is_finite()
            && radius > 0.
        {
            return Ok(self.feature(format!("fillet(edges(near: {}), {radius})", vector(*point))));
        }
        if !matches!(f.act, Act::Fillet | Act::Chamfer | Act::Shell) {
            return Err(format!("no direct {} mapping", f.act.word()));
        }
        if f.points.is_empty() {
            return Err(format!("{} without a selector", f.act.word()));
        }
        let points = f.points.iter().map(|p| vector(*p));
        let cmd = match f.act {
            Act::Fillet | Act::Chamfer => {
                let edges = points
                    .map(|p| format!("edges(near: {p})"))
                    .collect::<Vec<_>>()
                    .join(" + ");
                format!("{}({edges}, {})", f.act.word(), f.size)
            }
            Act::Shell => {
                let open = points
                    .map(|p| format!("{base}.near({p})"))
                    .collect::<Vec<_>>()
                    .join(" + ");
                format!("shell(open: {open}, wall: {})", f.size)
            }
            _ => return Err(format!("no direct {} mapping", f.act.word())),
        };
        Ok(self.feature(cmd))
    }
}

#[cfg(test)]
mod tests {
    #[test]
    fn cubic_loop_uses_interpolation_sites_and_rejects_nonuniform_knots() {
        let mut s = brep_protocol::model::Spline::new(
            3,
            (0..11).map(f64::from).collect(),
            vec![[0.,0.],[3.,0.],[3.,3.],[0.,3.],[0.,0.],[3.,0.],[3.,3.]],
        );
        let closed = periodic_loop(&s).unwrap();
        assert!(closed.starts_with("spline(plot(i, from: 0, to: 3, count: 4,"));
        assert!(closed.contains("(i - 0) * (i - 0)) * (2.5)"));
        assert!(closed.contains("(i - 0) * (i - 0)) * (0.5)"));
        s.ctrl[3] = [-2., 3.];
        let path = periodic_loop(&s).unwrap();
        assert_eq!(path.matches("spline(").count(), 4);
        assert!(path.starts_with("path("));
        s.knots[4] = 4.1;
        assert!(periodic_loop(&s).is_none());
        s.degree = 5;
        assert!(periodic_loop(&s).is_none());
    }

    #[test]
    fn low_degree_translation_preserves_period_and_parabolic_spans() {
        use brep_protocol::model::Spline;
        let mut p = Spline::new(
            1,
            vec![0., 1., 3., 4., 6., 7., 9.],
            vec![[0., 0.], [4., 0.], [4., 4.], [0., 4.], [0., 0.]],
        );
        let poly = periodic_loop(&p).unwrap();
        assert_eq!(poly.lines().nth(1).unwrap().trim(), "[0, 0],");
        assert_eq!(poly.lines().nth(4).unwrap().trim(), "[0, 4]");
        p.knots[6] = 10.;
        assert!(periodic_loop(&p).is_none());
        p.degree = 2;
        p.ctrl.push([4., 0.]);
        p.knots = (0..9).map(f64::from).collect();
        let path = periodic_loop(&p).unwrap();
        assert_eq!(path.matches("spline(").count(), 4);
        assert!(path.contains("spline([[3.5, 0.5], [4, 2]])"));
        assert!(path.contains("spline([[0.5, 0.5], [2, 0]])"));
        p.ctrl[2][1] = 5.;
        assert!(periodic_loop(&p).is_none());
        p.ctrl[2][1] = 4.;
        p.ctrl.pop();
        assert!(periodic_loop(&p).is_none());
        p.ctrl.push([5., 0.]);
        assert!(periodic_loop(&p).is_none());
        p.ctrl[5] = [4., 0.];
        p.knots[4] = 3.;
        assert!(periodic_loop(&p).is_none());
        p.knots[4] = 4.5;
        assert!(periodic_loop(&p).is_none());
    }

    #[test]
    fn asymmetric_quadratic_has_centripetal_stations() {
        let [u, v] = QUARTER_STATIONS;
        let ratios = [0., u, v, 1.].windows(2).map(|ts| {
            (ts[1] - ts[0]).hypot(ts[1].powi(2) - ts[0].powi(2)).sqrt() / (ts[1] - ts[0])
        }).collect::<Vec<_>>();
        assert!(ratios.iter().all(|r| (r - ratios[0]).abs() < 2e-15));
        let a = [2., 3.];
        let b = [-4., 9.];
        let curve = |apex, w| Seg::Conic { a, apex, b, w };
        for apex in [[-1., 3.], [2., 6.]] {
            let s = curve(apex, 1.);
            assert!(quarter_parabola(&s));
            let path = wire(&[s, Seg::Line { a: b, b: a }]).unwrap();
            assert_eq!(path.matches("], [").count(), 2);
            assert!(!quarter_parabola(&curve(apex, 1f64.next_up())));
        }
        assert!(!quarter_parabola(&curve([-1., 3.1], 1.)));
    }

    #[test]
    fn symmetric_parabola_uses_the_curve_midpoint() {
        let profile = |apex, w| {
            let a = [-3., 2.];
            let b = [3., 2.];
            [Seg::Conic { a, apex, b, w }, Seg::Line { a: b, b: a }]
        };
        assert_eq!(
            wire(&profile([0., -2.], 1.)).unwrap(),
            "path([-3, 2], spline([[0, 0], [3, 2]]))"
        );
        assert!(wire(&profile([0., -2.], 1f64.next_up())).is_err());
        assert!(wire(&profile([0.1, -2.], 1.)).is_err());
        assert!(wire(&profile([0., 2.], 1.)).is_err());
    }

    use super::*;

    #[test]
    fn evidence_gate_checks_nested_calls_and_feature_methods() {
        for src in ["union(a,b)", "difference (a,b)", "intersection(a,b)",
                    "extrude(plan, invented(1))", "s.newSelector([0,0,0])",
                    "readStep(\"a.step\")", "directEdit()", "precisionSweep()"] {
            assert!(check_commands(src).is_err(), "{src}");
        }
        assert!(check_commands("ellipse(6,4)*rect(3,1)").is_err());
        assert!(check_commands("region = a * b").is_err());
        check_commands("ellipse(6,4) & rect(3,1)").unwrap();
        check_commands("rect(2 * 3, 4)").unwrap();
        check_commands("cut(import: \"b.part\", outside: true)").unwrap();
    }

    #[test]
    fn nested_tools_and_face_picks_import_only_their_own_stock() {
        let stock = || {
            let mut d = Document::default();
            d.input();
            d
        };
        let mut tool = stock();
        tool.boolean(Op::Intersection, stock());
        let mut d = stock();
        d.boolean(Op::Difference, tool);
        let combined = d.boolean(Op::Union, stock());
        d.edit(&combined, &Feature {
            act: Act::Shell, points: vec![[1., 2., 3.]], size: 0.5,
            radii: vec![], pull: None, matrix: None,
        }).unwrap();
        let files = d.bundle("edit.part", "edit-");
        assert_eq!(files.len(), 5);
        assert!(files["edit.part"].contains(r#"solid0 = import("edit-stock.part")"#));
        assert!(files["edit.part"].contains("shell(open: solid0.near([1, 2, 3])"));
        assert!(files["edit-stock.part"].contains(r#"cut(import: "edit-stock-b.part")"#));
        assert!(files["edit-stock.part"].contains(r#"import("edit-stock-b2.part")"#));
        assert!(files["edit-stock-b.part"].contains(r#"cut(import: "edit-stock-b-b.part", outside: true)"#));
        assert!(files["edit-stock-b-b.part"].contains(r#"import("input.step")"#));
    }

    #[cfg(feature = "inferred")]
    #[test]
    #[cfg(not(feature = "adapter-v2"))]
    fn closed_shell_keeps_the_moved_stock_and_open_shell_stays_v2() {
        let stock = Primitive::Cylinder {
            frame: Frame::along([4., 2., 1.], [1., 0., 0.]),
            radius: 3.,
            height: 7.,
        };
        let mut doc = Document::default();
        let base = doc.direct(&stock).unwrap();
        let mut open = doc.clone();
        let mut f = Feature {
            act: Act::Shell,
            size: 0.5,
            points: vec![],
            pull: None,
            radii: vec![],
            matrix: None,
        };
        doc.edit(&base, &f).unwrap();
        assert!(doc.finish().starts_with("partdown 3\n"));
        assert!(doc.body.starts_with(&open.body));
        assert!(doc.body.contains("[11, 2, 1]"));
        assert!(doc.body.ends_with("shell(wall: 0.5 mm)\n"));
        f.points.push([11., 2., 1.]);
        open.edit(&base, &f).unwrap();
        assert!(open.finish().starts_with("partdown 2\n"));
    }

    #[cfg(feature = "inferred")]
    #[test]
    #[cfg(not(feature = "adapter-v2"))]
    fn inferred_edits_preserve_face_order_and_pull() {
        let mut d = Document::default();
        d.extrusion = Some(("stock".into(), Frame::along([1., 0., 0.], [1., 0., 0.]), 5.));
        let mut f = Feature {
            act: Act::ChamferTwo,
            points: vec![[6., 1., 0.], [6., 0., 0.]],
            size: 1.,
            radii: vec![2.],
            matrix: None,
            pull: None,
        };
        d.edit("stock", &f).unwrap();
        assert!(d.body.contains("[1 mm, 2 mm], along: stock.end"));
        f.points[1] = [3., 1., 0.];
        d.edit("stock", &f).unwrap();
        assert!(d.body.contains("[2 mm, 1 mm], along: stock.end"));
        assert_eq!(d.setbacks("stock", [2., 1., 0.], f.points[1], 1., 2.),
                   ("stock.near([3, 1, 0])".into(), 1., 2.));
        f.act = Act::Draft;
        f.radii.clear();
        f.size = 15_f64.to_radians();
        f.pull = Some(([1., 2., 3.], [1., 0., 0.]));
        d.edit("stock", &f).unwrap();
        assert!(d.body.contains("draft(stock.near([6, 1, 0]) + stock.near([3, 1, 0])"));
        assert!(d.body.contains("from: place(origin: [1, 2, 3], z: [1, 0, 0])"));
    }
    #[cfg(feature = "inferred")]
    fn adapter_feature(act: Act, points: Vec<[f64; 3]>) -> Feature {
        Feature { act, points, size: 1., pull: None, radii: vec![], matrix: None }
    }

    #[cfg(feature = "inferred")]
    #[test]
    fn adapter_face_edits_keep_groups_and_reject_rotations() {
        let mut d = Document::default();
        let mut f = adapter_feature(Act::MoveFaces, vec![[0., 4., 2.], [3., 0., 6.]]);
        f.matrix = Some([[1., 0., 0., 3.], [0., 1., 0., -2.], [0., 0., 1., 0.]]);
        d.edit("stock", &f).unwrap();
        f.matrix = Some([[0., -1., 0., 3.], [1., 0., 0., -2.], [0., 0., 1., 0.]]);
        assert!(d.edit("stock", &f).is_err());
        f.matrix = None;
        f.act = Act::DeleteFaces;
        d.edit("stock", &f).unwrap();
        f.act = Act::OffsetFaces;
        f.size = -0.5;
        d.edit("stock", &f).unwrap();
        let group = "stock.near([0, 4, 2]) + stock.near([3, 0, 6])";
        assert!(d.body.contains(&format!("move({group}, by: [3, -2, 0])")));
        assert!(d.body.contains(&format!("delete({group})")));
        assert!(d.body.contains(&format!("offset({group}, by: -0.5)")));
        assert_eq!(d.count, 3);
        f.points.clear();
        assert!(d.edit("stock", &f).is_err());
    }

    #[cfg(feature = "inferred")]
    #[test]
    fn adapter_rounds_keep_middle_face_and_true_endpoints() {
        let mut d = Document::default();
        let f = adapter_feature(Act::FullRound, vec![[0., -4., 3.], [0., 0., 6.], [0., 4., 3.]]);
        d.edit("stock", &f).unwrap();
        assert!(d.body.contains("fillet(between: [stock.near([0, -4, 3]), stock.near([0, 4, 3])], full: stock.near([0, 0, 6]))"));
        let p = Primitive::Box { frame: Frame::at([0.; 3]), size: [12., 8., 6.] };
        let mut f = adapter_feature(Act::FilletVariable, vec![[12., 8., 2.], [12., 8., 6.]]);
        f.radii = vec![2.];
        d.variable(&p, &f).unwrap();
        assert!(d.body.contains("fillet(edges(near: [12, 8, 2]), [1, 2], at: [[12, 8, 6], [12, 8, 0]])"));
        f.points[1][2] = 3.;
        assert!(d.variable(&p, &f).is_err());
    }

    #[cfg(feature = "inferred")]
    #[test]
    fn scale_is_one_import_and_preserves_translation() {
        let mut d = Document::default();
        d.placed_input([[0., -2., 0., 8.], [2., 0., 0., 4.], [0., 0., 2., 6.]]).unwrap();
        assert_eq!(d.count, 1);
        assert!(d.body.contains("origin: [-2, 4, -3]"));
        assert!(d.body.contains("scale: [2, 2, 2]"));
        let mut d = Document::default();
        d.placed_input([[0., -2., 0., 2.], [3., 0., 0., -3.], [0., 0., 0.5, -0.5]]).unwrap();
        assert_eq!(d.count, 1);
        assert!(d.body.contains("origin: [1, 1, 1]"));
        assert!(d.body.contains("scale: [2, 3, 0.5]"));
        assert!(d.placed_input([[2., 1e-9, 0., 0.], [0., 2., 0., 0.], [0., 0., 2., 0.]]).is_err());
        assert!(d.placed_input([[-2., 0., 0., 0.], [0., 2., 0., 0.], [0., 0., 2., 0.]]).is_err());
    }

    #[cfg(feature = "adapter-v2")]
    #[test]
    fn adapter_v2_uses_original_face_and_neutral_frame() {
        let mut d = Document::default();
        let mut f = adapter_feature(Act::ChamferTwo, vec![[0., 4., 6.], [0., 4., 3.]]);
        f.radii = vec![2.];
        d.edit("stock", &f).unwrap();
        f.act = Act::Draft;
        f.points.remove(0);
        f.radii.clear();
        f.size = 0.25_f64.atan();
        f.pull = Some(([2., 3., 4.], [0., 0., 1.]));
        d.edit("stock", &f).unwrap();
        d.edit("stock", &adapter_feature(Act::Shell, vec![])).unwrap();
        assert!(d.finish().starts_with("partdown 2\n"));
        assert!(d.body.contains("[1, 2], along: stock.near([0, 4, 3])"));
        assert!(d.body.contains("frame neutral1 = place(origin: [2, 3, 4], z: [0, 0, 1], x: [1, 0, 0])"));
        assert!(d.body.contains("angle: atan(0.25), from: neutral1"));
        assert!(d.body.contains("shell(wall: 1)"));
        f.size = 91_f64.to_radians();
        d.edit("stock", &f).unwrap();
        assert!(d.body.contains("angle: 91 deg"));
    }

    use brep_conformance::profile::circle;

    #[test]
    fn region_mode_does_not_discard_outlying_hole_boundaries() {
        let square = [[0., 0.], [8., 0.], [8., 8.], [0., 8.]];
        let outline = (0..4)
            .map(|i| Seg::Line {
                a: square[i],
                b: square[(i + 1) % 4],
            })
            .collect::<Vec<_>>();
        let render = |centre, turn| {
            let profile = Profile {
                loops: vec![outline.clone(), circle(centre, 1., false)],
            };
            let frame = Frame::at([0.; 3]);
            let p = if turn {
                Primitive::Revolve {
                    frame,
                    profile,
                    angle: TAU,
                }
            } else {
                Primitive::Extrude {
                    frame,
                    profile,
                    height: 2.,
                }
            };
            let mut doc = Document::default();
            doc.direct(&p)?;
            Ok::<_, String>(doc.finish())
        };
        for turn in [false, true] {
            for centre in [[12., 12.], [8., 8.], [7.5, 4.]] {
                assert_eq!(
                    render(centre, turn).unwrap_err(),
                    "raw multi-loop constructor input"
                );
            }
            for centre in [[1., 4.], [4., 4.]] {
                assert!(
                    render(centre, turn)
                        .unwrap()
                        .contains("loop0_0_0 - loop0_0_1")
                );
            }
        }
    }

    #[test]
    fn check_conic_endpoints_before_formatting_but_ignore_external_poles() {
        let profile = |end, w| {
            let a = [-1., 1.];
            let b = [end, 1.];
            Profile {
                loops: vec![
                    circle([0., 0.], 4., true),
                    vec![
                        Seg::Conic {
                            a,
                            apex: [0., 5.],
                            b,
                            w,
                        },
                        Seg::Line { a: b, b: a },
                    ],
                ],
            }
        };
        // The weight-one curve reaches y=3 even though its pole is at y=5.
        assert_eq!(region_outer(&profile(1., 1.)).unwrap(), Some(0));
        let crossing = Primitive::Extrude {
            frame: Frame::at([0.; 3]),
            profile: profile(5., 0.75),
            height: 1.,
        };
        let mut doc = Document::default();
        assert_eq!(
            doc.direct(&crossing).unwrap_err(),
            "raw multi-loop constructor input"
        );
        assert!(doc.body.is_empty());
    }

    #[test]
    fn arc_must_preserve_the_number_of_turns() {
        let arc = |sweep| Seg::Arc {
            center: [0., 0.],
            radius: 3.,
            start: 0.,
            sweep,
        };
        let close = Seg::Line {
            a: [0., 3.],
            b: [3., 0.],
        };
        // All three arcs have identical endpoints. A through point at
        // 225 degrees selects the clockwise 270, losing the extra turn.
        let short = wire(&[arc(TAU / 4.), close.clone()]).unwrap();
        let long = wire(&[arc(-3. * TAU / 4.), close.clone()]).unwrap();
        assert_ne!(short, long);
        assert_eq!(
            wire(&[arc(5. * TAU / 4.), close]).unwrap_err(),
            "arc sweep cannot be preserved"
        );
        for sign in [-1., 1.] {
            assert!(wire(&[arc(sign * TAU)]).unwrap().starts_with("circle("));
            assert_eq!(
                wire(&[arc(sign * 2. * TAU)]).unwrap_err(),
                "arc sweep cannot be preserved"
            );
        }
    }

    #[test]
    fn raw_profiles_do_not_clip_outside_wires_by_region_subtraction() {
        let mut profile = Profile {
            loops: vec![circle([0., 0.], 4., true)],
        };
        let frame = Frame::at([0.; 3]);
        assert!(
            check_raw_profile(&Primitive::Extrude {
                frame: frame.clone(),
                profile: profile.clone(),
                height: 2.,
            })
            .is_ok()
        );
        profile.loops.push(circle([6., 0.], 1., false));
        for primitive in [
            Primitive::Extrude {
                frame: frame.clone(),
                profile: profile.clone(),
                height: 2.,
            },
            Primitive::Revolve {
                frame,
                profile,
                angle: TAU,
            },
        ] {
            assert_eq!(
                check_raw_profile(&primitive).unwrap_err(),
                "raw multi-loop constructor input"
            );
        }
    }

    #[test]
    fn loft_regions_preserve_hole_order_when_outer_wire_is_last() {
        let mut p = Profile {
            loops: vec![
                circle([0., 0.], 10., true),
                circle([-4., 0.], 1., false),
                circle([4., 0.], 1., false),
            ],
        };
        let mut d = Document::default();
        let mut reversed = p.clone();
        reversed.loops.reverse();
        d.loft(&Frame::at([0.; 3]), &[(&p, 0.), (&reversed, 1.), (&p, 2.)])
            .unwrap();
        assert!(
            d.body
                .contains("region0_0 = loop0_0_0 - loop0_0_1 - loop0_0_2")
        );
        assert!(
            d.body
                .contains("region0_1 = loop0_1_2 - loop0_1_0 - loop0_1_1")
        );
        assert!(d.body.contains("loop0_1_0 = circle(r: 1, center: [4, 0])"));
        p.loops.remove(0);
        assert!(
            Document::default()
                .loft(&Frame::at([0.; 3]), &[(&p, 0.), (&p, 1.)])
                .is_err()
        );
    }
    #[test]
    fn signed_turn_is_local_and_full_turn_stays_implicit() {
        for frame in [
            Frame::at([0.; 3]),
            Frame {
                origin: [1., 2., 3.],
                x: [0., 1., 0.],
                y: [-1., 0., 0.],
                z: [0., 0., 1.],
            },
        ] {
            for angle in [TAU / 4., -TAU / 4., TAU] {
                let mut d = Document::default();
                d.direct(&Primitive::Revolve {
                    frame,
                    angle,
                    profile: Profile {
                        loops: vec![circle([3., 1.], 1., true)],
                    },
                })
                .unwrap();
                if angle == TAU {
                    assert!(!d.finish().contains("angle:"));
                } else {
                    assert!(d.finish().contains(if angle > 0. {
                        "angle: -90 deg"
                    } else {
                        "angle: 90 deg"
                    }));
                }
            }
        }
    }

    #[test]
    fn translated_union_requires_identical_extrusions_at_distinct_offsets() {
        let block = |x: f64, width: f64, height: f64| {
            Primitive::Box {
                frame: Frame::at([x, 0., 0.]),
                size: [width, 3., height],
            }
            .stand_in()
            .unwrap()
        };
        let a = block(0., 4., 2.);
        let b = block(4., 4., 2.);
        let mut turned = b.clone();
        if let Primitive::Extrude { frame, .. } = &mut turned {
            frame.x = [0., 1., 0.];
            frame.y = [-1., 0., 0.];
        }
        for bad in [a.clone(), block(4., 4., 3.), block(4., 5., 2.), turned] {
            assert!(
                Document::default()
                    .translated_union(&[a.clone(), bad])
                    .is_err()
            );
        }
        assert!(
            Document::default()
                .translated_union(&[b.clone(), a.clone()])
                .is_err()
        );
        let mut doc = Document::default();
        doc.translated_union(&[a, b, block(-4., 4., 2.)]).unwrap();
        let text = doc.finish();
        assert!(text.contains("repeat(solid0, at: [[0, 0, 0], [4, 0, 0], [-4, 0, 0]])"));
        assert!(!text.contains("union("));
    }

    #[test]
    fn finite_batch_preserves_tool_order_depth_and_off_plate_origin() {
        let cylinder = |x, y, z, radius, height| Primitive::Cylinder {
            frame: Frame::at([x, y, z]),
            radius,
            height,
        };
        let first = cylinder(2., 3., -1., 1., 3.);
        let second = cylinder(8., 4., -1., 1., 3.);
        let mut doc = Document::default();
        assert!(doc.batch_drill(std::slice::from_ref(&first)).is_err());
        doc.feature("extrude(plan, 5)".into());
        let before = doc.finish();
        assert!(doc.batch_drill(&[]).is_err());
        for other in [
            cylinder(8., 4., 0., 1., 3.),
            cylinder(8., 4., -1., 1., 2.),
            cylinder(8., 4., -1., 2., 3.),
            Primitive::Box { frame: Frame::at([0.; 3]), size: [2.; 3] },
        ] {
            assert!(doc.batch_drill(&[first.clone(), other]).is_err());
        }
        assert_eq!(doc.finish(), before);
        doc.batch_drill(&[first, second]).unwrap();
        let text = doc.finish();
        assert!(text.contains("origin: [0, 0, -1], z: [0, 0, -1], x: [1, 0, 0]"));
        assert!(text.contains("[2, 0 - (3)],\n    [8, 0 - (4)]\n  ], d: 2, depth: 3)"));
        assert_eq!(text.matches("hole(").count(), 1);
    }

    #[test]
    fn translated_tubes_preserve_world_origins_and_require_equal_geometry() {
        let tube = |x, radius, height| Primitive::Cylinder {
            frame: Frame::at([x, -2., 1.]),
            radius,
            height,
        };
        let a = tube(4., 1., 3.);
        for bad in [a.clone(), tube(-2., 2., 3.), tube(-2., 1., 4.)] {
            assert!(
                Document::default()
                    .translated_union(&[a.clone(), bad])
                    .is_err()
            );
        }
        let mut doc = Document::default();
        doc.translated_union(&[a, tube(-2., 1., 3.)]).unwrap();
        let text = doc.finish();
        assert!(text.contains("tube(along: [[4, -2, 1], [4, -2, 4]], d: 2)"));
        assert!(text.contains("repeat(solid0, at: [[0, 0, 0], [-2 - (4), 0, 0]])"));
    }

    #[test]
    fn direct_cylinder_uses_axis_endpoints_and_preserves_invalid_sizes() {
        let mut frame = Frame::at([1., 2., 3.]);
        frame.z = [0., 1., 0.];
        frame.y = [0., 0., -1.];
        for (height, radius, expected) in [
            (4., 1.5, "[1, 6, 3]], d: 3"),
            (0., 1.5, "[1, 2, 3]], d: 3"),
            (4., -2., "[1, 6, 3]], d: -4"),
        ] {
            let mut d = Document::default();
            d.direct(&Primitive::Cylinder {
                frame,
                radius,
                height,
            })
            .unwrap();
            assert!(d.alternatives.is_empty());
            assert!(
                d.finish()
                    .contains(&format!("tube(along: [[1, 2, 3], {expected})"))
            );
        }
        assert!(
            Document::default()
                .direct(&Primitive::Cylinder {
                    frame,
                    radius: 1.,
                    height: -4.
                })
                .is_err()
        );
    }

    #[test]
    fn primitive_is_not_replaced_in_constructor_tests() {
        let frame = Frame::at([0.; 3]);
        for p in [
            Primitive::Box {
                frame,
                size: [3., 2., 1.],
            },
            Primitive::Sphere { frame, radius: 2. },
            Primitive::Torus {
                frame,
                major: 3.,
                minor: 1.,
            },
            Primitive::Cone {
                frame,
                bottom: 2.,
                top: 1.,
                height: 5.,
            },
        ] {
            let mut d = Document::default();
            assert!(d.primitive(&p, false).is_err());
            assert!(d.body.is_empty() && d.alternatives.is_empty());
            d.primitive(&p, true).unwrap();
            let mut direct = Document::default();
            direct.primitive(&p.stand_in().unwrap(), true).unwrap();
            assert!(direct.alternatives.is_empty());
            assert_eq!(d.finish(), direct.finish());
            assert_eq!(d.alternatives.len(), 1);
        }
    }

    #[test]
    fn closed_rim_requires_a_cylinder_two_points_and_exactly_equal_radii() {
        let p = Primitive::Cylinder {
            frame: Frame::at([0.; 3]),
            radius: 5.,
            height: 3.,
        };
        let mut f = Feature {
            act: Act::FilletVariable,
            points: vec![[3., 4., 3.], [-5., 0., 3.]],
            size: 1.,
            radii: vec![1.],
            pull: None,
            matrix: None,
        };
        let mut d = Document::default();
        d.direct(&p).unwrap();
        d.closed_rim(&p, &f).unwrap();
        assert!(d.body.ends_with("fillet(edges(near: [3, 4, 3]), 1)\n"));
        let before = d.finish();
        f.radii[0] = 1. + f64::EPSILON;
        assert!(d.closed_rim(&p, &f).is_err());
        f.radii[0] = 1.;
        f.points.pop();
        assert!(d.closed_rim(&p, &f).is_err());
        f.points.push([-5., 0., 3.]);
        assert!(
            d.closed_rim(
                &Primitive::Box {
                    frame: Frame::at([0.; 3]),
                    size: [3., 4., 3.]
                },
                &f
            )
            .is_err()
        );
        assert_eq!(before, d.finish());
    }

    #[test]
    fn singleton_fillet_uses_the_chain_radius_only() {
        let mut d = Document::default();
        let mut f = Feature {
            act: Act::FilletRadii,
            points: vec![[1., 2., 3.]],
            size: 17.,
            radii: vec![0.25],
            matrix: None,
            pull: None,
        };
        d.edit("stock", &f).unwrap();
        assert!(d.body.ends_with("fillet(edges(near: [1, 2, 3]), 0.25)\n"));
        let before = d.finish();
        for radii in [vec![], vec![-1.], vec![0.], vec![f64::NAN], vec![0.25, 0.5]] {
            f.radii = radii;
            assert!(d.edit("stock", &f).is_err());
        }
        f.points.push([3., 4., 5.]);
        assert!(d.edit("stock", &f).is_err());
        assert_eq!(before, d.finish());
    }

    #[test]
    fn setback_only_reduces_to_a_round_on_one_selected_chain() {
        let mut d = Document::default();
        let mut f = Feature {
            act: Act::FilletSetback,
            points: vec![[1., 2., 3.]],
            size: 0.25,
            radii: vec![0.6],
            pull: None,
            matrix: None,
        };
        d.edit("stock", &f).unwrap();
        assert!(d.body.ends_with("fillet(edges(near: [1, 2, 3]), 0.25)\n"));
        let before = d.finish();
        f.act = Act::FilletSetbackG2;
        assert!(d.edit("stock", &f).is_err());
        f.act = Act::FilletSetback;
        for r in [vec![], vec![f64::INFINITY], vec![-1.], vec![0.6, 0.7]] {
            f.radii = r;
            assert!(d.edit("stock", &f).is_err());
        }
        f.radii = vec![0.6];
        f.points.extend([[3., 2., 1.], [2., 1., 3.]]);
        assert!(d.edit("stock", &f).is_err());
        assert_eq!(before, d.finish());
    }

    #[test]
    fn input_dimensions_and_selector_order_are_preserved() {
        let mut d = Document::default();
        let p = Primitive::Extrude {
            frame: Frame::at([0.; 3]),
            profile: Profile {
                loops: vec![circle([1., 2.], -3., true)],
            },
            height: 0.,
        };
        let base = d.primitive(&p, true).unwrap();
        assert!(d.body.contains("circle(r: -3, center: [1, 2])"));
        assert!(d.body.contains("extrude(plan0_0, 0)"));
        let mut f = Feature {
            act: Act::Fillet,
            points: vec![[3., 2., 1.], [0., 1., 2.]],
            size: 2.,
            pull: None,
            radii: vec![],
            matrix: None,
        };
        d.edit(&base, &f).unwrap();
        assert!(
            d.body
                .ends_with("fillet(edges(near: [3, 2, 1]) + edges(near: [0, 1, 2]), 2)\n")
        );
        let before = d.finish();
        for op in [
            Act::FilletRadii,
            Act::FilletVariable,
            Act::ChamferTwo,
            Act::Offset,
            Act::OffsetFaces,
            Act::Draft,
            Act::MoveFaces,
            Act::DeleteFaces,
        ] {
            f.act = op;
            if cfg!(feature = "inferred") && matches!(op, Act::OffsetFaces | Act::DeleteFaces) {
                let mut updated = d.clone();
                updated.edit(&base, &f).unwrap();
                assert!(updated.body.contains("solid0.near([3, 2, 1]) + solid0.near([0, 1, 2])"));
            } else {
                assert!(d.edit(&base, &f).is_err());
            }
            assert_eq!(before, d.finish());
        }
    }

    #[test]
    fn cap_keeps_latitude_and_checks_the_tangent_intersection() {
        use brep_protocol::portable::Portable;
        use std::f64::consts::{FRAC_PI_2, FRAC_PI_6};
        let point = |t: f64| {
            let (s, c) = t.psin_cos();
            [3. * c, 2. * s]
        };
        let w = ((FRAC_PI_2 - FRAC_PI_6) / 2.).pcos();
        let mut cap = [
            Seg::Line {
                a: [0., 1.],
                b: point(FRAC_PI_6),
            },
            Seg::Conic {
                a: point(FRAC_PI_6),
                apex: point((FRAC_PI_6 + FRAC_PI_2) / 2.).map(|x| x / w),
                b: point(FRAC_PI_2),
                w,
            },
            Seg::Line {
                a: [0., 2.],
                b: [0., 1.],
            },
        ];
        assert_eq!(
            wire(&cap).unwrap(),
            "ellipse(6, 4) & rect(3, 1, center: [1.5, 1.5])"
        );
        if let Seg::Conic { apex, .. } = &mut cap[1] {
            apex[1] = apex[1].next_up();
        }
        assert!(wire(&cap).is_err());
    }

    #[test]
    fn meridian_requires_the_original_weights_and_axis() {
        let w = std::f64::consts::FRAC_1_SQRT_2;
        let mut profile = [
            Seg::Conic {
                a: [0., -3.],
                apex: [5., -3.],
                b: [5., 0.],
                w,
            },
            Seg::Conic {
                a: [5., 0.],
                apex: [5., 3.],
                b: [0., 3.],
                w,
            },
            Seg::Line {
                a: [0., 3.],
                b: [0., -3.],
            },
        ];
        assert_eq!(
            wire(&profile).unwrap(),
            "ellipse(10, 6) & rect(5, 6, center: [2.5, 0])"
        );
        if let Seg::Conic { w, .. } = &mut profile[1] {
            *w = w.next_down();
        }
        assert!(wire(&profile).is_err());
        if let Seg::Conic { w, .. } = &mut profile[1] {
            *w = w.next_up();
        }
        if let Seg::Line { b, .. } = &mut profile[2] {
            b[0] = 0.001;
        }
        assert!(wire(&profile).is_err());
    }

    #[test]
    fn exact_ellipse_never_fits_incomplete_or_changed_conics() {
        let ends = [[1., 1.], [4., -1.], [7., 1.], [4., 3.]];
        let corners = [[1., -1.], [7., -1.], [7., 3.], [1., 3.]];
        let mut segments: Vec<_> = (0..4)
            .map(|i| Seg::Conic {
                a: ends[i],
                b: ends[(i + 1) % 4],
                apex: corners[i],
                w: std::f64::consts::FRAC_1_SQRT_2,
            })
            .collect();
        assert_eq!(wire(&segments).unwrap(), "ellipse(6, 4, center: [4, 1])");
        assert!(wire(&segments[..3]).is_err());
        if let Seg::Conic { w, .. } = &mut segments[0] {
            *w = w.next_up();
        }
        assert!(wire(&segments).is_err());
    }
    #[test]
    fn transverse_twist_preserves_sketch_and_rejects_a_bowed_spine() {
        let mut p = Primitive::SweepPath {
            frame: Frame::at([0.; 3]),
            profile: Profile {
                loops: vec![circle([1.5, 0.], 0.5, true)],
            },
            path: brep_protocol::path::PathCurve::new(
                3,
                vec![0., 0., 0., 0., 1., 1., 1., 1.],
                vec![[0., 0., 0.], [0., 0., 2.], [0., 0., 6.], [0., 0., 12.]],
            ),
            twist: 4. * TAU,
        };
        let mut doc = Document::default();
        doc.direct(&p).unwrap();
        let source = doc.finish();
        assert!(source.contains("sketch plan0_0 on xy(0)"));
        assert!(source.contains("circle(r: 0.5, center: [1.5, 0])"));
        assert!(source.contains("helix(pitch: 3, turns: 4, about: spindle0)"));
        if let Primitive::SweepPath { twist, .. } = &mut p {
            *twist = -4. * TAU;
        }
        let mut left = Document::default();
        left.direct(&p).unwrap();
        assert_eq!(
            left.finish(),
            source.replace("about: spindle0)", "about: spindle0, hand: left)")
        );
        if let Primitive::SweepPath { path, .. } = &mut p {
            path.ctrl[2][0] = 1e-12;
        }
        assert!(doc.direct(&p).is_err());
        assert_eq!(doc.finish(), source);
    }

    #[test]
    fn sweep_corner_uses_world_tangents_and_one_radius() {
        use brep_protocol::model::PathSeg::{Arc, Line};
        let frame = Frame {
            origin: [1., 2., 3.],
            x: [0., 1., 0.],
            y: [0., 0., 1.],
            z: [1., 0., 0.],
        };
        let mut sweep = Primitive::Sweep {
            frame,
            profile: Profile {
                loops: vec![circle([0., 0.], 1., true)],
            },
            path: vec![
                Line { length: 10. },
                Arc {
                    radius: 5.,
                    angle: TAU / 4.,
                },
                Line { length: 10. },
            ],
        };
        let mut d = Document::default();
        d.direct(&sweep).unwrap();
        assert!(
            d.finish()
                .contains("sweep(plan0_0, along: [[1, 2, 3], [16, 2, 3], [16, 17, 3]], bend: 5)")
        );
        if let Primitive::Sweep { path, .. } = &mut sweep {
            path.push(Arc {
                radius: 3.,
                angle: TAU / 4.,
            });
            path.push(Line { length: 10. });
        }
        let before = d.finish();
        assert!(d.direct(&sweep).is_err());
        assert_eq!(before, d.finish());
    }

    #[test]
    fn screw_uses_pitch_per_turn_and_original_spindle() {
        let mut d = Document::default();
        d.direct(&Primitive::Screw {
            frame: Frame::at([2., 3., 4.]),
            profile: Profile {
                loops: vec![circle([4., 0.], 0.5, true)],
            },
            rise: 3. / TAU,
            angle: 1.5 * TAU,
        })
        .unwrap();
        let text = d.finish();
        assert!(
            text.contains("frame spindle0 = place(origin: [2, 3, 4], z: [0, 0, 1], x: [1, 0, 0])")
        );
        assert!(
            text.contains("sweep(plan0_0, along: helix(pitch: 3, turns: 1.5, about: spindle0))")
        );
    }
    #[test]
    fn step_is_opaque() {
        let mut d = Document::default();
        d.input();
        assert_eq!(
            d.finish(),
            "partdown 2\npart \"Springcraft\" {\n  solid0 = import(\"input.step\")\n}\n"
        );
    }
}
