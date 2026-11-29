import importlib.metadata as metadata
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from filefind import __version__, find_files


dist = metadata.distribution("filefind")
assert dist.version == "1.0.1" == __version__
assert dist.metadata["Requires-Python"] == ">=3.9"
assert dist.metadata.get_all("Requires-Dist") is None
files = {str(item) for item in dist.files or []}
top_levels = {
    name.split("/", 1)[0] for name in files
    if not name.split("/", 1)[0].endswith(".dist-info")
    and not name.startswith("../")
}
assert top_levels == {"filefind"}, top_levels
entry_name = next(name for name in files if name.endswith("entry_points.txt"))
entry_points = dist.locate_file(entry_name).read_text(encoding="utf-8")
assert "filefind = filefind.cli:main" in entry_points

executable_name = "filefind.exe" if os.name == "nt" else "filefind"
root = Path(sys.executable).parent
candidates = [root / executable_name, root / "Scripts" / executable_name]
executable = next((path for path in candidates if path.is_file()), None)
assert executable is not None, candidates

env = os.environ.copy()
env["PYTHONIOENCODING"] = "cp1252:strict"
env["PYTHONUTF8"] = "0"
env["PYTHONPATH"] = ""


def run(*args):
    result = subprocess.run(
        args, env=env, capture_output=True, text=True, encoding="utf-8",
    )
    assert result.returncode == 0, result.stderr
    return result.stdout


assert run(sys.executable, "-m", "filefind", "--version").strip() == "filefind 1.0.1"
assert run(str(executable), "--version").strip() == "filefind 1.0.1"
assert "filefind" in run(sys.executable, "-m", "filefind", "--help")

with tempfile.TemporaryDirectory() as tmp:
    directory = Path(tmp)
    (directory / "a.txt").write_text("aaa", encoding="utf-8")
    (directory / "b.py").write_text("print('x')", encoding="utf-8")
    matches = find_files(directory, pattern="*.py")
    assert [path.name for path in matches] == ["b.py"]
    payload = json.loads(run(
        sys.executable, "-m", "filefind", str(directory),
        "--pattern", "*.py", "--json",
    ))
    assert payload["count"] == 1
    assert payload["files"][0]["path"].replace("\\", "/").endswith("b.py")
    assert payload["files"][0]["size"] == 10

print("filefind installed smoke: OK")
