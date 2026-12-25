"""Build a separate reader diagnostic. Never replace the locked scoring binary."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tarfile
import tomllib

ROOT = Path(__file__).resolve().parents[2]
CACHE = Path(os.environ.get("CARGO_HOME", Path.home()/".cargo"))/"registry/cache"
OUT = ROOT/"target/outer-sheet"
SOURCE = ROOT/"original"
VERSION = "0.7.3"


def main():
    lock = tomllib.loads((SOURCE/"Cargo.lock").read_text())
    dep, = (p for p in lock["package"] if p["name"] == "haecceity")
    assert dep["version"] == VERSION
    crate = next(CACHE.glob(f"*/haecceity-{VERSION}.crate"))
    if hashlib.sha256(crate.read_bytes()).hexdigest() != dep["checksum"]:
        raise ValueError("reader crate checksum mismatch")
    OUT.mkdir(parents=True, exist_ok=True)
    with tarfile.open(crate) as archive:
        archive.extractall(OUT, filter="data")
    reader = OUT/f"haecceity-{VERSION}"
    geom = reader/"src/geom.rs"
    text = geom.read_text()
    marker = "for root in poly::roots(&c, 0.0, t1 - t0) {"
    if text.count(marker) != 1:
        raise ValueError("unexpected torus intersection loop")
    geom.write_text(text.replace(marker, marker+"""
                            // Partdown diagnostic change to Haecceity 0.7.3.
                            // STEP analytic spindle faces select the outer sheet.
                            if minor > major {
                                let p = add(e, scale(d, root.x));
                                let rho = p[0].hypot(p[1]);
                                let outer = ((rho - major).hypot(p[2]) - minor).abs();
                                let inner = ((rho + major).hypot(p[2]) - minor).abs();
                                if inner < outer {
                                    continue;
                                }
                            }"""))
    adapter = OUT/"original"
    adapter.mkdir(exist_ok=True)
    for path in ("upstream", "suite", "src", "original/src", "original/examples"):
        if not (OUT/path).exists():
            (OUT/path).symlink_to(ROOT/path, target_is_directory=True)
    shutil.copy(ROOT/"Cargo.toml", OUT)
    shutil.copy(SOURCE/"Cargo.lock", adapter)
    manifest = (SOURCE/"Cargo.toml").read_text()
    (adapter/"Cargo.toml").write_text(manifest+f'''
[patch.crates-io]
haecceity = {{ path = "../{reader.name}" }}
''')
    subprocess.run(["cargo","build","--offline","--release","--features","observed",
                    "--bins","--example","rim","--target-dir",str(OUT/"build")],
                   cwd=adapter,check=True)


if __name__ == "__main__":
    main()
