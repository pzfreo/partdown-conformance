"""Audit pilot selections and keep exact source links for successful edits."""

from collections import Counter
import csv
import gzip
import io
import json
from pathlib import Path
import shutil
import sys
import tarfile

from trial import HERE, ROOT
from holdout import selection

sys.path.insert(0, str(ROOT / "observed"))
from report import checked  # noqa: E402
from examples import models  # noqa: E402
from worker import source  # noqa: E402
from families.models import reduce_request  # noqa: E402


def archive(sample, holdout, requests, out):
    out.mkdir()
    with (HERE / "inventory.csv").open() as f:
        rows = list(csv.DictReader(f))
    with (sample / "results.csv").open() as f:
        trials = {r["id"]: r["trial"] for r in csv.DictReader(f)}
    extra = selection(sample / "results.csv")
    sources = {}
    passed = {}
    for folder in [sample, holdout]:
        for path in (folder / "inputs").glob("*.part"):
            data = path.read_bytes()
            if path.stem != checked(data):
                raise ValueError(path)
            sources[path.name] = data
    with (out / "holdout.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["family", "id", "outcome", "result", "detail"])
        for name, folder in [
            ("models", sample),
            ("exchange", sample),
            ("holdout", holdout),
        ]:
            ids = (
                list(extra)
                if name == "holdout"
                else [
                    r["id"]
                    for r in rows
                    if r["sample"]
                    and (
                        r["category"] == "step"
                        if name == "exchange"
                        else r["baseline"] == "unsupported"
                    )
                ]
            )
            data = (folder / (name + ".json")).read_bytes()
            raw = json.loads(data)
            if (
                raw["suite"],
                raw["contract"],
                raw["tolerance"],
                raw["kernel"]["name"],
                raw["kernel"]["tolerance"],
            ) != ("3.1.1", "3.1.1", 1e-7, "partdown-observed", 1e-7):
                raise ValueError("unexpected judge settings")
            if sorted(c["id"] for c in raw["cases"]) != sorted(ids):
                raise ValueError("selection mismatch")
            (out / (name + ".json.gz")).write_bytes(gzip.compress(data, mtime=0))
            for c in raw["cases"]:
                i = c["id"]
                if name == "holdout":
                    w.writerow(
                        [extra[i], i, c["outcome"], c["result"], c.get("why", "")]
                    )
                elif trials[i] != c["outcome"]:
                    raise ValueError(i)
                if c["outcome"] == "pass":
                    passed[i] = folder
    for name in ("results.csv", "rejections.log", "rejections.ids"):
        shutil.copyfile(sample / name, out / name)
    with requests.open() as f, (out / "matches.csv").open("w") as dest:
        writer = csv.writer(dest, lineterminator="\n")
        writer.writerow(["id", "role", "source"])
        for c in map(json.loads, f):
            if c["id"] not in passed:
                continue
            folder = passed.pop(c["id"])
            matches = []
            for role, request in models(c):
                data = source(reduce_request(request)).encode()
                key = checked(data) + ".part"
                if (folder / "inputs" / key).read_bytes() != data:
                    raise ValueError(c["id"])
                writer.writerow([c["id"], role, key])
                matches.append(role)
            if matches != ["a", "edit-1"]:
                raise ValueError("unexpected edit history")
        if passed:
            raise ValueError("missing requests")
    with (
        gzip.GzipFile(out / "inputs.tar.gz", "wb", mtime=0) as dst,
        tarfile.open(fileobj=dst, mode="w") as archive,
    ):
        for name, data in sorted(sources.items()):
            entry = tarfile.TarInfo(name)
            entry.size = len(data)
            archive.addfile(entry, io.BytesIO(data))
    print(len(sources), "distinct pilot inputs", Counter(trials.values()))


if __name__ == "__main__":
    archive(*map(Path, sys.argv[1:]))
