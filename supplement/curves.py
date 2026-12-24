"""Translate explicit control geometry to the experimental precision sweep syntax."""

from translate import Gap, vec, num, sweep


def array(items):
    return "[" + ",".join(items) + "]"


def spline(s):
    return f"bspline({s['degree']},{vec(s['knots'])},{array(map(vec, s['ctrl']))})"


def segment(edge):
    ((kind, s),) = edge.items()
    if kind == "line":
        return f"line({vec(s[0])},{vec(s[1])})"
    if kind == "arc":
        return f"arc({vec(s['center'])},{num(s['radius'])},{num(s['start'])},{num(s['sweep'])})"
    if kind in ("conic", "gn"):
        label = "smooth" if kind == "gn" else "conic"
        order = f",{s['order']}" if kind == "gn" else ""
        return f"{label}({vec(s['a'])},{vec(s['apex'])},{vec(s['b'])}{order},{num(s['w'])})"
    if kind == "spline":
        return spline(s)
    raise Gap("unknown curve " + kind)


def outline(profile):
    return array(array(map(segment, loop)) for loop in profile)


def leg(item):
    if "line" in item:
        return f"straight({num(item['line'])})"
    a = item["arc"]
    return f"bend({num(a['radius'])},{num(a['angle'])})"


def precision(p):
    k, f = p["kind"], p["frame"]
    frame = f"origin:{vec(f['origin'])},z:{vec(f['z'])},x:{vec(f['x'])}"
    if k == "sphere":
        args = [num(p["radius"])]
    elif k == "slab":
        args = [
            vec(p["size"]),
            vec(p["knots_u"]),
            vec(p["knots_v"]),
            array(map(vec, p["heights"])),
        ]
    elif k in ("loft", "through"):
        if k == "loft":
            sections = [(0, p["profile"]), (p["height"], p["top"])]
            k = "ruled"
        else:
            sections = zip(p["heights"], p["profiles"], strict=True)
            k = "loft"
        args = [array(f"section({num(h)},{outline(q)})" for h, q in sections)]
    elif k in ("extrude", "revolve", "screw", "sweep_path", "sweep"):
        args = [outline(p["profile"])]
        if k == "sweep":
            k = "path"
            args.append(array(map(leg, p["path"])))
        elif k == "sweep_path":
            k = "rail"
            args.extend([spline(p["path"]), num(p["twist"])])
        elif k == "extrude":
            args.append(num(p["height"]))
        else:
            if k == "screw":
                args.append(num(p["rise"]))
            else:
                k = "turn"
            args.append(num(p["angle"]))
    else:
        raise Gap("primitive " + k)
    return f"precisionSweep({k},{frame},{','.join(args)})"


def solids(shape):
    lines = ["partdown 2", 'part "Control geometry" {']

    def emit(p):
        if p.get("op") in ("union", "intersection", "difference"):
            left = emit(p["a"])
            right = emit(p["b"])
            call = f"{p['op']}({left},{right})"
        else:
            try:
                sketch, call = sweep(p, f"plan{len(lines)}", "join")
                lines.append("  " + sketch)
            except Gap:
                call = precision(p)
        name = f"piece{len(lines)}"
        lines.append(f"  {name} = {call}")
        return name

    emit(shape)
    return "\n".join(lines + ["}", ""])
