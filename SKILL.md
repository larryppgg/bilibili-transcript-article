---
name: bilibili-transcript-article
description: Use when a Bilibili video link or raw Chinese transcript must become a proofread, Simplified-Chinese article with a summary, semantic chapters, natural paragraphs, and explicit review status.
---

# B站视频文章化转录

把 B 站链接或原始 ASR 整理成可直接阅读的简体中文文章。核心原则：先保真，再润色；不把 AI 复核冒充真人校对。

## 工作流

1. 优先用 `bilibili-ai-subtitle` 检查登录态 AI 字幕；存在字幕时导出 TXT/JSON。
2. 没有字幕时，用本 skill 的 `scripts/transcribe_bilibili.py` 下载音轨并执行本地 `faster-whisper`。不得把音频上传到第三方，除非用户明确授权云端 ASR。
3. 对已有 SRT/VTT/ASR 文本运行 `scripts/normalize_transcript.py`：删除字幕序号和时间轴，使用 OpenCC `t2s` 转成简体中文。
4. 按 [校对与文章化协议](references/editorial-protocol.md)，由当前模型校对并对照原文检查事实、数字和专名。复杂稿件可按需要再复读。需要委托其他模型时沿用本次授权。向非本地模型发送敏感转录前须有明确授权。
5. 输出 Markdown 文章：标题后立即给摘要，再按主题分章节和自然段。不要保留逐句换行、原始行号或时间轴。
6. 对最终文章运行 `scripts/validate_article.py`。有未确定专名时，另附“待真人确认”；不得静默猜词。

## 常用命令

```bash
# 本地 ASR（也可用 --audio 复用已下载音频）
SKILL_DIR="<absolute-path-to-bilibili-transcript-article>"
uv run --offline --with faster-whisper --with opencc-python-reimplemented \
  "$SKILL_DIR/scripts/transcribe_bilibili.py" "<URL>"

# 预处理已有文本
uv run --offline --with opencc-python-reimplemented \
  "$SKILL_DIR/scripts/normalize_transcript.py" raw.txt normalized.txt

# 验收成稿
uv run --offline --with opencc-python-reimplemented \
  "$SKILL_DIR/scripts/validate_article.py" article.md
```

本机首次安装依赖时去掉 `--offline` 运行一次；后续保持离线运行，避免网络波动影响校验。

## 验收门槛

- 全文为简体中文；数字、专名和限定词与来源一致。
- 开头有摘要，正文按主题组织，短内容可以只有一章。
- 无独立字幕序号、时间轴或一行一句的 ASR 排版。
- 摘要和正文不新增来源中没有的事实。
- 校对状态准确：按实际工作写明校对状态，例如“已对照原字幕校对”。

## 常见错误

- `OpenClaw` 等专名仅凭相似读音强改：先查标题、上下文或时间戳片段。
- 为了“像文章”删掉关键例子和限定条件：保留信息，只压缩无意义重复。
- 把正文枚举“一、二、三”误当字幕行号：只删除独立序号和时间轴。
