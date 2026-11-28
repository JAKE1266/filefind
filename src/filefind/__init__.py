"""filefind —— 零依赖的文件搜索命令行工具。

::

    from filefind import find_files

    results = find_files(".", pattern="*.py", min_size=100)
"""

from filefind.core.search import find_files

__version__ = "1.0.0"

__all__ = ["find_files", "__version__"]
