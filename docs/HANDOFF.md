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

- 本机 `~/.codex/skills/bilibili-transcript-article` 已是软链，经 `~/.agents/skills/bilibili-transcript-article` 指向本仓库目录（2026-11-30 用 `readlink` 核对），本机技能和本仓是同一份，不存在两处副本。
- 每次推送由 `.github/workflows/ci.yml` 跑单测、公开发布白名单检查和 gitleaks（工作区加全部历史）。
