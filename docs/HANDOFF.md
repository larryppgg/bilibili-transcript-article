# 交接说明（2026-11-29 基线）

## 当前状态

- 分支：`main`（与远端 `larryppgg/bilibili-transcript-article` 同步，公开仓库）。
- 功能状态：支持优先读取 B 站字幕、无字幕时本机 `faster-whisper` 转录、`OpenCC t2s` 简体化和文章结构检查，并允许短稿只有一章。
- 隐私要求：仓库公开，不写入任何个人绝对路径、真实 B 站视频号、Cookie、原始转录或用户生成的文章。

## 常用运行与测试命令

在仓库根目录执行：

```bash
# 运行完整单测
uv run --with pytest \
  --with opencc-python-reimplemented \
  --with faster-whisper \
  pytest -q tests

# 语法与技能结构检查
python3 -m py_compile scripts/*.py tests/*.py
python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py .

# 公开发布白名单与隐私检查
python3 scripts/verify_public_release.py .
gitleaks dir . --config .gitleaks.toml --redact --no-banner
```

## 本机技能目录同步说明

- 本机 `~/.codex/skills/bilibili-transcript-article` 目前是独立副本，尚未软链到本仓库目录。
- 后续统一由基础设施维护流程把 `~/.codex/skills/bilibili-transcript-article` 切换为指向本仓库的软链接，避免两处副本漂移；本仓不直接改写宿主机技能目录。
