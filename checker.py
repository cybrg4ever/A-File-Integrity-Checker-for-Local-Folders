"""Compare a local folder with a saved snapshot of its files."""
import argparse
import hashlib
import json
import re
import stat
import sys
from pathlib import Path


def snapshot(folder):
    files = {}
    for path in sorted(folder.iterdir()):
        mode = path.lstat().st_mode
        if stat.S_ISREG(mode):
            digest = hashlib.sha256()
            with path.open("rb") as stream:
                for block in iter(lambda: stream.read(65536), b""):
                    digest.update(block)
            files[path.name] = digest.hexdigest()
    return files


def compare(before, after):
    changes = []
    for name in sorted(before.keys() | after.keys()):
        if name not in before:
            changes.append(("Added", name))
        elif name not in after:
            changes.append(("Deleted", name))
        elif before[name] != after[name]:
            changes.append(("Modified", name))
    return changes


def read_baseline(path, folder):
    saved = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(saved, dict) or not isinstance(saved.get("files"), dict):
        raise ValueError("Invalid baseline structure.")
    if saved.get("folder") != str(folder):
        raise ValueError("This baseline belongs to a different folder.")
    files = saved["files"]
    for name, digest in files.items():
        if (not name or name in {".", ".."} or Path(name).name != name
                or not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest)):
            raise ValueError("Invalid filename or SHA-256 digest in baseline.")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["save", "check"])
    parser.add_argument("folder", type=Path)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("--json", action="store_true", help="print the check report as JSON")
    args = parser.parse_args()
    if args.json and args.action != "check":
        parser.error("--json is available for the check command.")
    folder = args.folder.resolve()
    baseline = args.baseline.resolve()
    if folder in baseline.parents or folder == baseline:
        parser.error("Choose a baseline location outside the folder.")
    if args.action == "save":
        current = snapshot(folder)
        with baseline.open("x", encoding="utf-8") as stream:
            json.dump({"folder": str(folder), "files": current}, stream, indent=2)
        print(f"Saved a baseline for {len(current)} files.")
    else:
        before = read_baseline(baseline, folder)
        current = snapshot(folder)
        changes = compare(before, current)
        if args.json:
            report = {"files_before": len(before), "files_now": len(current),
                      "changes": [{"status": status, "name": name} for status, name in changes]}
            print(json.dumps(report, indent=2))
            return
        for status, name in changes:
            print(f"{status}: {name}")
        if not changes:
            print("No changes.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        sys.exit(f"Could not complete the operation: {error}")
