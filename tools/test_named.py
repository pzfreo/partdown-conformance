"""Check explicit operands, including two noncommutative subtractions."""

import argparse
import subprocess
import tempfile
from pathlib import Path

from live_build import Gap, program


def box(x, width):
    return {
        "kind": "box",
        "frame": {"origin": [x, 0, 0], "x": [1, 0, 0], "y": [0, 1, 0], "z": [0, 0, 1]},
        "size": [width, 10, 10],
    }


def verify(source, volume, compiler):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / "nested.part"
        step = path.with_suffix(".step")
        path.write_text(source)
        subprocess.run([compiler, "build", path, "-o", step], check=True)
        output = subprocess.check_output(["target/release/partdown-measure", step])
        data = float(output.split()[0])
        assert abs(data - volume) < 1e-6, data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler")
    args = parser.parse_args()
    a, b, c = box(0, 10), box(2, 6), box(4, 2)
    tool = {"op": "difference", "a": b, "b": c}
    for operation, volume in [
        ("difference", 600),
        ("intersection", 400),
        ("union", 1000),
    ]:
        shape = {"op": operation, "a": a, "b": tool}
        # Subtraction is noncommutative. The nested tool must remain on the right.
        source = program(shape)
        assert (
            f"{operation}(solid2,solid3)" in source
            and "difference(solid4,solid5)" in source
        )
        assert "edges(at:" not in source
        verify(source, volume, args.compiler)
    feature = {
        "op": "chamfer",
        "a": {"op": "difference", "a": a, "b": b},
        "feature": {"act": "chamfer", "size": 1, "points": [[2, 5, 10]]},
    }
    try:
        program(feature)
    except Gap:
        pass
    else:
        raise AssertionError("point selector leaked into shared mode")
    source = program(feature, True)
    assert "edges(at:" in source
    verify(source, 395, args.compiler)


if __name__ == "__main__":
    main()
