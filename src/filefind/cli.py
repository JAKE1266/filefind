"""filefind 命令行入口。

::

    filefind . --pattern "*.py" --min-size 100
    filefind . --pattern "*.log" --newer 2026-01-01
    filefind . --pattern "*.tmp" --no-recursive --json
"""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core.search import find_files


def _fmt_size(n: float) -> str:
    size = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{int(size)} B" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} GB"


def cmd_find(args) -> int:
    try:
        results = find_files(args.root, pattern=args.pattern,
                             min_size=args.min_size, max_size=args.max_size,
                             newer_than=args.newer, older_than=args.older,
                             recursive=args.recursive)
    except (ValueError, NotADirectoryError, OSError) as exc:
        print(f"错误:{exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps({
            "root": str(args.root),
            "count": len(results),
            "files": [{"path": str(p), "size": p.stat().st_size} for p in results],
        }, ensure_ascii=False, indent=2))
        return 0

    for path in results:
        try:
            size = path.stat().st_size
            print(f"  {_fmt_size(size):>10}  {path}")
        except OSError:
            print(f"  {'?':>10}  {path}")
    print(f"\n共 {len(results)} 个文件")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="filefind",
        description="filefind —— 零依赖的文件搜索:按通配符/大小/修改时间过滤,递归目录树",
    )
    parser.add_argument("--version", action="version", version=f"filefind {__version__}")
    parser.add_argument("root", nargs="?", default=".", help="搜索根目录(默认当前目录)")
    parser.add_argument("-p", "--pattern", default="*", help="fnmatch 通配符(默认 *)")
    parser.add_argument("--min-size", type=int, default=None, metavar="字节",
                        help="最小字节数(含)")
    parser.add_argument("--max-size", type=int, default=None, metavar="字节",
                        help="最大字节数(含)")
    parser.add_argument("--newer", default=None, metavar="日期",
                        help="修改时间晚于此日期(YYYY-MM-DD)")
    parser.add_argument("--older", default=None, metavar="日期",
                        help="修改时间早于此日期(YYYY-MM-DD)")
    parser.add_argument("--no-recursive", dest="recursive", action="store_false",
                        default=True, help="不递归子目录")
    parser.add_argument("--json", action="store_true", help="以 JSON 输出")
    return parser


def _configure_standard_streams() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8", errors="replace")


def main(argv=None) -> int:
    _configure_standard_streams()
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.min_size is not None and args.min_size < 0:
        print("错误:--min-size 不能为负", file=sys.stderr)
        return 1
    if args.max_size is not None and args.max_size < 0:
        print("错误:--max-size 不能为负", file=sys.stderr)
        return 1
    try:
        return cmd_find(args)
    except KeyboardInterrupt:
        print("\n已取消。")
        return 130
    except BrokenPipeError:
        return 0
    except (ValueError, TypeError, NotADirectoryError, OSError) as exc:
        print(f"错误:{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
