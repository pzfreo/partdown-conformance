"""Remove the two shoulder rolls on both tools for an exact integral check."""
from pathlib import Path
from math import pi
import sys


def write_control(dest):
    src = Path(__file__).resolve().parent
    dest.mkdir()
    main = (src/"cube.part").read_text()
    for i,file in enumerate(sorted(src.glob("tool-*.part"))):
        text = file.read_text().splitlines(True)
        assert sum(" = fillet(" in s for s in text)==2
        child = f"plain{i}.part"
        (dest/child).write_text("".join(s for s in text if " = fillet(" not in s))
        main = main.replace(file.name,child)
    assert "tool-" not in main and main.count(" = cut(import:")==2
    (dest/"plain.part").write_text(main)
    # From depth 1 to 3.5 the radius is one, then linear to 5.5.
    def integral(t):
        return 2.5+2*(1+t+t*t)/3+4.5*t*t
    loss = (1-pi/6)+(1-pi/4)*(9+integral(1.5)+integral(2))
    print("predicted volume without rolls",1000-loss)


if __name__=="__main__":
    write_control(Path(sys.argv[1]))
