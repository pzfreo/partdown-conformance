"""Run PartUp on a named standalone input. Never assign a Springcraft verdict."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent


def build(case_id, filename, destination, compiler):
    if Path(case_id).name != case_id or case_id in ("", ".", ".."):
        raise ValueError("expected a single case ID")
    case = ROOT / "suite" / "cases" / case_id
    index = json.loads((case / "index.json").read_text())
    programs = index["programs_and_springcraft_alternatives"]
    if index["id"] != case_id or filename not in programs or Path(filename).name != filename:
        raise ValueError("program is not in the recorded case")
    destination.mkdir(parents=True, exist_ok=False)
    source = destination / filename
    shutil.copyfile(case / filename, source)
    # Each primary file owns a flat namespace of sibling Partdown inputs.
    for sibling in case.glob(source.stem + "-*.part"):
        if sibling.name not in programs:
            shutil.copyfile(sibling, destination / sibling.name)
    if index["external_input"]:
        shutil.copyfile(ROOT / index["external_input"], destination / "input.step")
    elif (case / "input.step").is_file():
        shutil.copyfile(case / "input.step", destination / "input.step")
    elif filename in index.get("round_trip", {}):
        before = index["round_trip"][filename]
        previous = build(case_id, before, destination / "previous", compiler)
        shutil.copyfile(previous, destination / "input.step")
    output = destination / "output.step"
    command = [compiler, "build", str(source), "-o", str(output)]
    subprocess.run(command, check=True, timeout=60)
    if not output.is_file() or not output.stat().st_size:
        raise RuntimeError("PartUp returned no STEP output")
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case_id")
    parser.add_argument("filename")
    parser.add_argument("new_directory", type=Path)
    args = parser.parse_args()
    if not os.getenv("PARTUP"):
        parser.error("set PARTUP to the supplied compiler executable")
    try:
        print(build(args.case_id, args.filename, args.new_directory, os.environ["PARTUP"]))
    except subprocess.CalledProcessError as exc:
        raise SystemExit(exc.returncode if exc.returncode > 0 else 1) from None
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f"{exc}\n")
