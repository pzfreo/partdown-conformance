"""Non-scoring rigid translation of one original 30 by 20 radius control."""

from pathlib import Path
import re

HERE = Path(__file__).resolve().parents[2]
OUT = HERE / "target" / "oval-pair"
PATTERN = re.compile(r"CARTESIAN_POINT\('',\(([^()]+)\)\)")
EXPECTED = [
    (0, 0, 0),
    (30, 0, 0), (30, 0, 20), (0, 0, 20),
    (0, 0, -20), (30, 0, -20), (30, 0, 0),
    (0, 0, 0), (0, 0, -20),
]


def control(text, offset):
    seen = []

    def replace(match):
        xyz = tuple(map(float, match[1].split(",")))
        if len(xyz) == 2:
            return match[0]  # parametric coordinates
        point = EXPECTED[len(seen)]
        assert len(xyz) == 3 and all(abs(x-y) < 1e-12 for x, y in zip(xyz, point))
        seen.append(point)
        values = ",".join(f"{x+d}.0" for x, d in zip(point, offset))
        return f"CARTESIAN_POINT('',({values}))"

    result = PATTERN.sub(replace, text)
    assert seen == EXPECTED
    return result


if __name__ == "__main__":
    source = (OUT / "large.step").read_text()
    (OUT / "origin.step").write_text(control(source, (0, 0, 0)))
    (OUT / "moved.step").write_text(control(source, (10, 15, 5)))
