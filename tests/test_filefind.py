"""文件搜索核心与 CLI 端到端测试(临时目录真实构造)。"""

import contextlib
import io
import json
from datetime import datetime
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from filefind.core.search import find_files
from filefind.cli import main


class TempTree(unittest.TestCase):
    """搭建一棵确定大小的目录树:

    root/
      main.py (200)
      utils.py (100)
      data/  big.dat (5000) small.dat (10)
      notes.md (50)
    """

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "root"
        (self.root / "data").mkdir(parents=True)
        (self.root / "main.py").write_bytes(b"x" * 200)
        (self.root / "utils.py").write_bytes(b"x" * 100)
        (self.root / "data" / "big.dat").write_bytes(b"x" * 5000)
        (self.root / "data" / "small.dat").write_bytes(b"x" * 10)
        (self.root / "notes.md").write_bytes(b"x" * 50)

    def run_cli(self, *args):
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), \
                contextlib.redirect_stderr(stderr):
            code = main(list(args))
        return code, stdout.getvalue(), stderr.getvalue()


class SearchTest(TempTree):
    def test_pattern_glob(self):
        results = find_files(self.root, pattern="*.py")
        self.assertEqual(len(results), 2)
        self.assertTrue(all(p.suffix == ".py" for p in results))

    def test_case_insensitive(self):
        results = find_files(self.root, pattern="*.PY")
        self.assertEqual(len(results), 2)

    def test_min_size(self):
        results = find_files(self.root, min_size=100)
        names = {p.name for p in results}
        self.assertIn("big.dat", names)
        self.assertIn("main.py", names)
        self.assertNotIn("small.dat", names)

    def test_max_size(self):
        results = find_files(self.root, max_size=100)
        self.assertTrue(all(p.stat().st_size <= 100 for p in results))

    def test_size_range(self):
        results = find_files(self.root, min_size=50, max_size=300)
        names = {p.name for p in results}
        self.assertEqual(names, {"main.py", "utils.py", "notes.md"})

    def test_no_recursive(self):
        results = find_files(self.root, recursive=False)
        names = {p.name for p in results}
        self.assertIn("main.py", names)
        self.assertNotIn("big.dat", names)  # 子目录里的不算

    def test_sorted_by_path(self):
        results = find_files(self.root)
        paths = [str(p) for p in results]
        self.assertEqual(paths, sorted(paths))

    def test_missing_root(self):
        with self.assertRaises(NotADirectoryError):
            find_files(self.root / "ghost")


class CliTest(TempTree):
    def test_human_output(self):
        code, out, err = self.run_cli(str(self.root))
        self.assertEqual(code, 0, err)
        self.assertIn("main.py", out)
        self.assertIn("共 5 个文件", out)

    def test_json_output(self):
        code, out, _ = self.run_cli(str(self.root), "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["count"], 5)
        entry = next(f for f in data["files"]
                     if f["path"].replace("\\", "/").endswith("main.py"))
        self.assertEqual(entry["size"], 200)

    def test_pattern_filter(self):
        code, out, _ = self.run_cli(str(self.root), "--pattern", "*.py")
        self.assertEqual(code, 0)
        self.assertIn("main.py", out)
        self.assertNotIn("big.dat", out)

    def test_min_size_filter(self):
        code, out, _ = self.run_cli(str(self.root), "--min-size", "500")
        self.assertEqual(code, 0)
        self.assertIn("big.dat", out)
        self.assertNotIn("small.dat", out)

    def test_size_guard(self):
        code, _, err = self.run_cli(str(self.root), "--min-size", "-1")
        self.assertEqual(code, 1)
        self.assertIn("不能为负", err)

    def test_help_under_cp1252_strict(self):
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "cp1252:strict"
        env["PYTHONUTF8"] = "0"
        result = subprocess.run(
            [sys.executable, "-m", "filefind", "--help"],
            env=env, capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("filefind", result.stdout)

    def test_missing_root(self):
        code, _, err = self.run_cli(str(self.root / "ghost"))
        self.assertEqual(code, 1)
        self.assertIn("错误", err)


if __name__ == "__main__":
    unittest.main()
