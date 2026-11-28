# 更新日志

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 格式,
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [1.0.0] - 2026-11-28

### 新增
- `find_files()` 核心:递归遍历,按 fnmatch 通配符(大小写不敏感)/ 字节大小范围 / 修改日期过滤
- `--no-recursive` 单层模式;符号链接不跟随,无权限子目录跳过不中断
- `--json` 结构化输出(路径 + 字节数);人类可读输出带自适应大小单位
- `--newer` / `--older` 日期过滤(YYYY-MM-DD,含边界)
- 14 个单元测试(临时目录真实构造);GitHub Actions 三系统 × 三 Python 版本 CI
