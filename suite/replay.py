"""Replay indexed documents. This process has no translation fallback."""

from hashlib import sha256
import json
import os
import re
from pathlib import Path
import signal
import subprocess
import sys

from protocol import digest, serve


def invoke(command, source, output, timeout):
    with subprocess.Popen(
        [*command, source, output],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        start_new_session=True,
        cwd=os.environ.get("PARTDOWN_CWD"),
    ) as proc:
        try:
            stdout, stderr = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.communicate()
            return {"timeout": f"driver exceeded {timeout}s"}
    if proc.returncode:
        return {
            "crash": f"driver exit {proc.returncode}: {stderr[:400].decode(errors='replace')}"
        }
    if len(stdout.splitlines()) != 1:
        raise ValueError("expected one driver response")
    reply = json.loads(stdout)
    if reply == {"step": True} and reply["step"] is True and output.is_file():
        return {"path": str(output)}
    if not output.exists():
        if reply == {"empty": True} and reply["empty"] is True:
            return reply
        for status in ("refused", "crash"):
            if (
                isinstance(reply, dict)
                and len(reply) == 1
                and isinstance(reply.get(status), str)
            ):
                return {"failed" if status == "refused" else status: reply[status]}
    raise ValueError("invalid driver response or inconsistent STEP output")


def check_children(folder, parent, checked):
    """Follow content-addressed Partdown imports inside an indexed cutter."""
    for name in re.findall(r'part\("([^"]*)"\)', parent.read_text()):
        if name in checked:
            continue
        path = folder / name
        if (not re.fullmatch(r"tool-[0-9a-f]{64}\.part", name) or
                path.is_symlink() or not path.is_file() or
                name != "tool-" + sha256(path.read_bytes()).hexdigest() + ".part"):
            raise ValueError("invalid nested cutter")
        checked.add(name)
        check_children(folder, path, checked)


def lookup(folder):
    path = folder / "index.json"
    if not path.exists():
        return {}
    index = json.loads(path.read_text())
    if index["case"] != folder.name:
        raise ValueError("wrong case index")
    records = {}
    checked = set()
    for row in index["steps"]:
        key = row["request"]
        if row != records.setdefault(key, row):
            raise ValueError("conflicting records")
        if ("file" in row) == ("unsupported" in row):
            raise ValueError("expected file or unsupported reason")
        if "file" in row:
            name = row["file"]
            if (
                Path(name).name != name
                or not name.endswith(".part")
                or (folder / name).is_symlink()
            ):
                raise ValueError("invalid case path")
            if row.get("op")=="read" and 'import("mesh-' in (folder/name).read_text() and "mesh" not in row:
                raise ValueError("missing STL sibling record")
            if "mesh" in row:
                mesh = row["mesh"]
                if not re.fullmatch(r"mesh-[a-f0-9]{64}\.stl\.txt",mesh):
                    raise ValueError("invalid STL sibling name")
                asset = folder/mesh
                binary = asset.with_suffix("")
                if (asset.is_symlink() or not asset.is_file() or binary.exists()
                        or binary.is_symlink() or "tool" in row or row["op"]!="read"
                        or mesh!="mesh-"+sha256(asset.read_bytes()).hexdigest()+".stl.txt"
                        or (folder/name).read_text().count(f'import("{binary.name}")')!=1):
                    raise ValueError("invalid STL sibling")
            extra = row.get("additional_tools", [])
            if not isinstance(extra,list) or (extra and "tool" not in row):
                raise ValueError("invalid additional cutters")
            tools = [row["tool"], *extra] if "tool" in row else []
            if len(set(tools))!=len(tools):
                raise ValueError("duplicate cutter")
            for tool in tools:
                path = folder / tool
                if (Path(tool).name != tool or path.is_symlink() or not path.is_file()
                        or tool != "tool-" + sha256(path.read_bytes()).hexdigest() + ".part"
                        or (folder / name).read_text().count('part("' + tool + '")') != 1):
                    raise ValueError("invalid case cutter")
                check_children(folder, path, checked)
    return records


class Replay:
    def __init__(self, folder):
        self.folder = folder
        self.records = None

    def build(self, request, root, i):
        try:
            if self.records is None:
                self.records = lookup(self.folder)
            row = self.records.get(digest(request))
            if row is None:
                return {"unsupported": "no program recorded"}
            if "unsupported" in row:
                return {"unsupported": row["unsupported"]}
            path = self.folder / row["file"]
            if not path.is_file():
                raise FileNotFoundError(path)
            return invoke(
                json.loads(sys.argv[1]),
                path,
                root / f"{i}.step",
                float(os.environ["PARTDOWN_TIMEOUT"]),
            )
        except Exception as exc:
            return {"crash": str(exc)}

    def finish(self):
        pass


if __name__ == "__main__":
    serve(Replay)
