//! Locate the two stations of an exposed edge between perpendicular cylinders.
//! Only input operands are inspected. No exported geometry or case metadata.
use super::{Frame, Op, Primitive, Seg, Shape};

type Point = [f64; 3];

fn block(shape: &Shape) -> Option<(Point, Point)> {
    let Shape::Prim(p) = shape else { return None };
    let (frame, size) = match p {
        Primitive::Box { frame, size } => (frame, *size),
        Primitive::Extrude {
            frame,
            profile,
            height,
        } => {
            // Accept exactly the upstream rectangular stand-in, including winding.
            let [wire] = profile.loops.as_slice() else {
                return None;
            };
            let [Seg::Line { .. }, Seg::Line { b, .. }, _, _] = wire.as_slice() else {
                return None;
            };
            let size = [b[0], b[1], *height];
            let original = Primitive::Box {
                frame: *frame,
                size,
            };
            if original.stand_in().as_ref() != Some(p) {
                return None;
            }
            (frame, size)
        }
        _ => return None,
    };
    let lo = frame.origin;
    if *frame != Frame::at(lo) || !size.iter().all(|v| v.is_finite() && *v > 0.) {
        return None;
    }
    Some((lo, [0, 1, 2].map(|i| lo[i] + size[i])))
}

fn half(shape: &Shape, axis: Point) -> Option<(Point, f64, f64, Point, Point)> {
    let Shape::Bool(Op::Union, rod, cover) = shape else {
        return None;
    };
    let Shape::Prim(Primitive::Cylinder {
        frame,
        height,
        radius,
    }) = rod.as_ref()
    else {
        return None;
    };
    if frame.z != axis
        || !radius.is_finite()
        || !height.is_finite()
        || *radius <= 0.
        || *height <= 0.
    {
        return None;
    }
    let (lo, hi) = block(cover)?;
    Some((frame.origin, *radius, *height, lo, hi))
}

pub(super) fn opposite(stock: &Shape, edge: Point, from: Point) -> Option<Point> {
    let Shape::Bool(Op::Difference | Op::Intersection, blank, tools) = stock else {
        return None;
    };
    let Shape::Bool(Op::Union, w, t) = tools.as_ref() else {
        return None;
    };
    let (lo, hi) = block(blank)?;
    let ([x, y, z0], r, dz, a, b) = half(w, [0., 0., 1.])?;
    let ([x2, y0, z], r2, dy, c, d) = half(t, [0., 1., 0.])?;
    // The covers hide the +Y and -Z branches. Their outer limits and
    // the axial ends must clear the exposed arc throughout the blank.
    let left = x - r;
    let right = x + r;
    if !(left.is_finite()
        && right.is_finite()
        && left < x
        && x < right
        && x2 == x
        && r == r2
        && a == [left, y, z0]
        && b[0] == right
        && c[0] == left
        && c[1] == y0
        && d == [right, y0 + dy, z]
        && b[2] == z0 + dz
        && b[1] >= hi[1]
        && c[2] <= lo[2]
        && z0 <= lo[2]
        && b[2] >= hi[2]
        && y0 <= lo[1]
        && d[1] >= hi[1]
        && lo[1] < y - r
        && hi[1] > y
        && lo[2] < z
        && hi[2] > z + r
        && lo[0] <= left
        && (hi[0] == x || hi[0] >= right))
    {
        return None;
    }
    // Along this branch, y-Y = Z-z = sqrt(r²-(X-x)²). The blank
    // either ends at the equator or includes the second tangency.
    let [u, v, h] = edge;
    let on_circle = |q: f64| ((u - x).hypot(q) - r).abs() <= 128. * f64::EPSILON * r;
    if !(left < u && u < right.min(hi[0]) && v < y && h > z && on_circle(v - y) && on_circle(h - z))
    {
        return None;
    }
    let start = [left, y, z];
    let end = if hi[0] == x {
        [x, y - r, z + r]
    } else {
        [right, y, z]
    };
    if from == start {
        Some(end)
    } else if from == end {
        Some(start)
    } else {
        None
    }
}
