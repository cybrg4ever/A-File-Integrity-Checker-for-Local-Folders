"""Run the checker on invented files inside a disposable folder."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys


def run(action):
    command = [sys.executable, str(Path(__file__).with_name("checker.py")),
               action, str(folder), str(baseline)]
    result = subprocess.run(command, check=True, capture_output=True, text=True)
    print(result.stdout.strip())
    return result.stdout.splitlines()


with TemporaryDirectory() as temporary:
    root = Path(temporary)
    folder = root / "sample"
    folder.mkdir()
    baseline = root / "snapshot.json"
    for name in ("keep.txt", "edit.txt", "remove.txt"):
        (folder / name).write_text("sample", encoding="utf-8")
    run("save")
    assert run("check") == ["No changes."]
    (folder / "edit.txt").write_text("samplE", encoding="utf-8")
    (folder / "remove.txt").unlink()
    (folder / "new.txt").touch()
    assert run("check") == ["Modified: edit.txt", "Added: new.txt", "Deleted: remove.txt"]
    print("All expected results matched.")
