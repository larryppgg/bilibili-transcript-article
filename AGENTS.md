# 开发与维护说明

- 以 `SKILL.md` 为公开使用约定，改行为时同步更新测试和文档。
- 示例和测试只用合成数据，不提交真实视频转录、音视频、Cookie、浏览器配置、凭据、本机个人路径或用户生成的文章。
- 音视频默认留在本机处理；除非用户明确同意，不切到云端 ASR。
- 文章校对走另一段数据去向：把敏感转录发给非本地模型前，先取得用户同意。
- 2026-11-29 基线与本机技能同步说明见 `docs/HANDOFF.md`。
- 发布前按 `README.md` 运行单测、`quick_validate.py`、`py_compile`、`gitleaks` 和 `scripts/verify_public_release.py`。
