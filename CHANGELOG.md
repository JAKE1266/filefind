# 更新日志

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 格式,
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [1.0.1] - 2026-11-29

### 修复
- CI 改为构建 wheel/sdist 后,在三系统 × Python 3.9/3.11/3.13 的真实发行包上离线安装并测试
- Ubuntu 固定为 `ubuntu-24.04`,避免 `ubuntu-latest` 升级到不提供 Python 3.9 的 runner
- Windows 冒烟统一使用 Bash;CLI 标准流统一 UTF-8,修复 cp1252 严格编码下的中文输出崩溃
- 补充 sdist 清单与已安装发行包冒烟,校验版本、入口点、零依赖和 JSON 端到端输出

## [1.0.0] - 2026-11-28

### 新增
- `find_files()` 核心:递归遍历,按 fnmatch 通配符(大小写不敏感)/ 字节大小范围 / 修改日期过滤
- `--no-recursive` 单层模式;符号链接不跟随,无权限子目录跳过不中断
- `--json` 结构化输出(路径 + 字节数);人类可读输出带自适应大小单位
- `--newer` / `--older` 日期过滤(YYYY-MM-DD,含边界)
- 14 个单元测试(临时目录真实构造);GitHub Actions 三系统 × 三 Python 版本 CI
