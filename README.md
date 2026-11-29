# filefind

零依赖的文件搜索命令行工具:递归目录树,按通配符 / 大小 / 修改时间过滤,支持 JSON 输出。只依赖 Python 标准库,开箱即用。

## 特性

- **通配符过滤** — fnmatch 模式(`*.py`、`report*.md`),大小写不敏感
- **大小范围** — `--min-size` / `--max-size` 按字节数筛(含边界)
- **时间过滤** — `--newer` / `--older` 按修改日期(YYYY-MM-DD)筛
- **递归开关** — 默认递归子目录,`--no-recursive` 只看单层
- **JSON 输出** — `--json` 供脚本消费(路径 + 字节数)
- **健壮遍历** — 符号链接不跟随(防环路),无权限子目录跳过不中断
- **零依赖** — 仅标准库(os / fnmatch / pathlib / argparse / json)

## 安装

```bash
python -m pip install .
filefind --version
# 源码开发时可直接运行
PYTHONPATH=src python -m filefind --help
```

## 使用

```bash
# 当前目录下找所有 Python 文件
filefind . --pattern "*.py"

# 找大于 1MB 的日志(按字节数)
filefind /var/log --pattern "*.log" --min-size 1048576

# 找 2026 年之后修改过的 markdown
filefind docs --pattern "*.md" --newer 2026-01-01

# 只看当前一层,排除子目录
filefind . --pattern "*.tmp" --no-recursive

# 交给脚本消费
filefind . --pattern "*.csv" --json
```

### 输出示例

```text
       200 B  root/main.py
     5.0 KB  root/data/big.dat

共 2 个文件
```

JSON 模式:

```json
{
  "root": ".",
  "count": 2,
  "files": [
    {"path": "root/data/big.dat", "size": 5000},
    {"path": "root/main.py", "size": 200}
  ]
}
```

### API

```python
from filefind import find_files

results = find_files(".", pattern="*.py", min_size=100)
for path in results:
    print(path, path.stat().st_size)
```

`find_files(root, *, pattern, min_size, max_size, newer_than, older_than, recursive)` 返回按路径排序的 `Path` 列表;根目录不存在时抛 `NotADirectoryError`。

## 测试

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

15 个单元测试:核心过滤(通配符 / 大小 / 时间 / 递归 / 排序)+ CLI 端到端(人类可读 / JSON / 错误处理 / 非 UTF-8 终端),全部在临时目录真实构造文件验证。

## CI

GitHub Actions 构建 wheel/sdist 后,在 ubuntu-24.04 / windows / macos × Python 3.9 / 3.11 / 3.13 的九个组合中离线安装真实 wheel,并于仓库外运行已安装冒烟与全部测试。

## License

MIT

---

*同系列项目:[PyToolBox](https://github.com/JAKE1266/py-toolbox) 多功能工具箱 · [CashBook](https://github.com/JAKE1266/cashbook) 命令行记账本 · [gitdash](https://github.com/JAKE1266/gitdash) Git 终端仪表盘 · [DevBox](https://github.com/JAKE1266/devbox) 前端开发工具箱 · [csvq](https://github.com/JAKE1266/csvq) SQL 查 CSV · [cjktable](https://github.com/JAKE1266/cjktable) CJK 排版微库 · [duviz](https://github.com/JAKE1266/duviz) 磁盘占用可视化 · [httpoke](https://github.com/JAKE1266/httpoke) HTTP 调试工具 · [mdown](https://github.com/JAKE1266/mdown) Markdown→HTML · [msite](https://github.com/JAKE1266/msite) 静态文档站 · [crony](https://github.com/JAKE1266/crony) cron 表达式解析 · [pomo](https://github.com/JAKE1266/pomo) 番茄钟 · [termplot](https://github.com/JAKE1266/termplot) 终端数据图表 · [filewatch](https://github.com/JAKE1266/filewatch) 目录变更监控 · [packpeek](https://github.com/JAKE1266/packpeek) 压缩包检查与安全解压 · [statline](https://github.com/JAKE1266/statline) 统计摘要 · [difftool](https://github.com/JAKE1266/difftool) 文本差异 · [wordfreq](https://github.com/JAKE1266/wordfreq) 词频统计 · [hexview](https://github.com/JAKE1266/hexview) 十六进制查看器 · [quicktodo](https://github.com/JAKE1266/quicktodo) 待办清单 · [envcheck](https://github.com/JAKE1266/envcheck) .env 校验 · [ipcalc](https://github.com/JAKE1266/ipcalc) 子网计算器 · [quickjournal](https://github.com/JAKE1266/quickjournal) 速记日志 · [csv2md](https://github.com/JAKE1266/csv2md) CSV→Markdown · [namecase](https://github.com/JAKE1266/namecase) 命名风格转换 · [dirsinc](https://github.com/JAKE1266/dirsinc) 目录增量同步 · [stopwatch](https://github.com/JAKE1266/stopwatch) 正计时秒表 · [wordwrap](https://github.com/JAKE1266/wordwrap) 按显示宽度换行 · [mdtoc](https://github.com/JAKE1266/mdtoc) Markdown 目录生成 · [checksum](https://github.com/JAKE1266/checksum) 批量校验和 · [gitignore-gen](https://github.com/JAKE1266/gitignore-gen) .gitignore 模板 · [filedupe](https://github.com/JAKE1266/filedupe) 重复文件查找 · [passgen](https://github.com/JAKE1266/passgen) 密码/口令生成 · [logparse](https://github.com/JAKE1266/logparse) 访问日志分析 · [batchrename](https://github.com/JAKE1266/batchrename) 批量重命名 · [srttool](https://github.com/JAKE1266/srttool) SRT 字幕工具 · [unitconv](https://github.com/JAKE1266/unitconv) 单位换算 · [csvlint](https://github.com/JAKE1266/csvlint) CSV 数据校验 · [datecalc](https://github.com/JAKE1266/datecalc) 日期计算 · [jsonfmt](https://github.com/JAKE1266/jsonfmt) JSON 格式化 · [colortool](https://github.com/JAKE1266/colortool) 颜色换算与对比度 · [codec](https://github.com/JAKE1266/codec) 编解码工具 · [emoji](https://github.com/JAKE1266/emoji) emoji 处理*
