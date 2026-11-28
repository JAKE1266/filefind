"""文件搜索:递归遍历目录,按 glob 模式 / 大小范围 / 修改时间过滤。

纯函数:接受根目录与过滤条件,返回匹配的 ``Path`` 列表(按路径排序)。
符号链接不跟随(防环路);无权限的子目录跳过不中断。
"""

from __future__ import annotations

import fnmatch
import os
from datetime import datetime
from pathlib import Path


def find_files(root, *, pattern: str = "*", min_size: int | None = None,
               max_size: int | None = None, newer_than: str | None = None,
               older_than: str | None = None, recursive: bool = True) -> list:
    """搜索 ``root`` 下匹配条件的文件,按路径排序返回 ``Path`` 列表。

    :param pattern: fnmatch 通配符模式(默认 ``*`` 匹配全部)
    :param min_size: 最小字节数(含)
    :param max_size: 最大字节数(含)
    :param newer_than: 修改时间晚于此日期(ISO 格式 YYYY-MM-DD)
    :param older_than: 修改时间早于此日期(ISO 格式 YYYY-MM-DD)
    :param recursive: 是否递归子目录(默认 True)
    """
    directory = Path(root)
    if not directory.is_dir():
        raise NotADirectoryError(f"目录不存在或不是文件夹:{directory}")

    results: list = []
    walker = os.walk(directory) if recursive else _flat_walk(directory)
    for dirpath, _dirnames, filenames in walker:
        for name in filenames:
            full = Path(dirpath) / name
            if _file_matches(full, name, pattern, min_size, max_size,
                             newer_than, older_than):
                results.append(full)
    return sorted(results, key=lambda p: str(p))


def _flat_walk(directory: Path):
    """单层遍历(不递归)。"""
    try:
        for entry in directory.iterdir():
            if entry.is_file():
                yield str(directory), [], [entry.name]
    except OSError:
        pass


def _file_matches(path: Path, name: str, pattern: str,
                  min_size, max_size, newer_than, older_than) -> bool:
    if not fnmatch.fnmatch(name.lower(), pattern.lower()):
        return False
    try:
        stat = path.stat()
    except OSError:
        return False
    if min_size is not None and stat.st_size < min_size:
        return False
    if max_size is not None and stat.st_size > max_size:
        return False
    mtime_date = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d")
    if newer_than and mtime_date < newer_than:
        return False
    if older_than and mtime_date > older_than:
        return False
    return True


def _fmt_size(n: float) -> str:
    size = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{int(size)} B" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def _now() -> datetime:
    return datetime.now()
