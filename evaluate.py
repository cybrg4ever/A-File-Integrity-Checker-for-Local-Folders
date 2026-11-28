"""Evaluate the public CLI and a filename-and-size comparator on the same inputs."""
import csv
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

CHECKER = Path(__file__).with_name("checker.py")


def invoke(action, folder, baseline, *options, check=True):
    command = [sys.executable, str(CHECKER), action, str(folder), str(baseline), *options]
    return subprocess.run(command, text=True, capture_output=True, check=check)


def size_index(folder):
    return {p.name: p.stat().st_size for p in folder.iterdir() if p.is_file()}


def size_report(before, after):
    changes = []
    for name in sorted(set(before) | set(after)):
        if name not in after:
            changes.append(("Deleted", name))
        elif name not in before:
            changes.append(("Added", name))
        elif before[name] != after[name]:
            changes.append(("Modified", name))
    return changes


def describe(changes):
    return ", ".join(f"{status} {name}" for status, name in changes) or "No changes"


base = {"a.txt": b"cat", "b.bin": bytes(range(256)) * 300}
cases = [
    ("Unchanged control", base, base, []),
    ("Equal-size text edit", base, {**base, "a.txt": b"cut"}, [("Modified", "a.txt")]),
    ("File grows", base, {**base, "a.txt": b"cats"}, [("Modified", "a.txt")]),
    ("Empty file added", base, {**base, "c.txt": b""}, [("Added", "c.txt")]),
    ("File deleted", base, {"a.txt": b"cat"}, [("Deleted", "b.bin")]),
    ("File renamed", base, {"a.txt": b"cat", "c.bin": base["b.bin"]},
     [("Deleted", "b.bin"), ("Added", "c.bin")]),
    ("Binary tail edit", base, {**base, "b.bin": base["b.bin"][:-1] + b"X"}, [("Modified", "b.bin")]),
    ("Mixed changes", base, {"a.txt": b"cut", "c.txt": b""},
     [("Modified", "a.txt"), ("Deleted", "b.bin"), ("Added", "c.txt")]),
    ("Empty folder control", {}, {}, []),
]


def evaluate():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["Scenario", "Expected", "SHA-256 observed", "Size observed", "SHA-256 match", "Size match"])
    for label, initial, final, expected in cases:
        with TemporaryDirectory() as temp:
            folder = Path(temp) / "sample"
            folder.mkdir()
            baseline = folder.parent / "baseline.json"
            for name, data in initial.items():
                (folder / name).write_bytes(data)
            invoke("save", folder, baseline)
            sizes = size_index(folder)
            for name in initial.keys() - final.keys():
                (folder / name).unlink()
            for name, data in final.items():
                if initial.get(name) != data:
                    (folder / name).write_bytes(data)
            report = json.loads(invoke("check", folder, baseline, "--json").stdout)
            actual = [(item["status"], item["name"]) for item in report["changes"]]
            other = size_report(sizes, size_index(folder))
            writer.writerow([label, describe(expected), describe(actual), describe(other),
                             actual == expected, other == expected])
            if actual != expected:
                raise AssertionError(label)


if __name__ == "__main__":
    evaluate()
