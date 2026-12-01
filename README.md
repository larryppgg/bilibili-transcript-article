# Bilibili Transcript Article

把 B 站视频链接变成经过校对、适合阅读和发布的简体中文文章。

它不是单纯“把音频吐成一千行文字”的脚本，而是一套 Codex skill 工作流：优先提取字幕；没有字幕时使用本地 Whisper；统一转成简体中文；对照来源校对；最后输出带摘要、主题章节和自然段的 Markdown 文章。

> 下载、字幕提取和 ASR 默认在本机完成。后续 ChatGPT/Codex 校对会把转录文本交给当前配置的模型运行时；如果它是远程模型，文本可能离开本机。处理敏感内容前，请先确认授权、模型提供方、数据保留和隐私设置。

## 适合什么场景

- 把 B 站访谈、课程、演讲或知识视频整理为文章。
- 清理 ASR 的繁体字、同音错字、一行一句和字幕序号。
- 在正文开头生成摘要，并按语义重新划分章节和段落。
- 对专有名词、数字、日期和关键结论做第二轮复核。
- 明确区分“AI 编辑复核”和真正的真人逐字听校。

## 工作流程

```text
Bilibili URL
  -> 登录态字幕检查
  -> 无字幕时下载本地音轨
  -> faster-whisper 本地 ASR + 时间戳 JSON
  -> OpenCC t2s 简体化与字幕序号清理
  -> ChatGPT/Codex 全文初校
  -> 独立 AI 编辑复核
  -> 摘要 + 主题章节 + 自然段文章
  -> 结构、简体字、行号和校对声明验证
```

字幕是快速路径；没有字幕时改用本地 ASR。两者都只是原始文稿，还需要校对后再发布。

## 输出示意

```markdown
# 视频标题

## 摘要

两到四个自然段，先概括核心结论、主要经历和重要限制。

## 一、为什么要做这件事

按意思组织的完整段落，不保留字幕行号或逐句换行。

## 二、实际工作流

继续展开原视频内容，不补造原文没有的事实。

## 待真人确认

仅在存在无法从上下文确定的专有名词时出现。
```

## 安装

### 方式一：使用 Codex skill-installer

```bash
python3 ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo larryppgg/bilibili-transcript-article \
  --path . \
  --name bilibili-transcript-article
```

### 方式二：直接克隆

```bash
git clone https://github.com/larryppgg/bilibili-transcript-article.git \
  ~/.codex/skills/bilibili-transcript-article
```

安装后新建一个 Codex 任务，直接发送 B 站链接并说：

```text
把这个视频整理成简体中文文章。先校对，再分章节和自然段，开头写摘要。
```

## 环境要求

- macOS 或 Linux；
- Python 3.10+；
- [`uv`](https://docs.astral.sh/uv/)；
- [`yt-dlp`](https://github.com/yt-dlp/yt-dlp)；
- [`ffmpeg`](https://ffmpeg.org/)；
- Chrome 中已有可用的 Bilibili 登录状态，用于读取公开或已获授权访问的视频。

macOS 可使用 Homebrew 安装基础工具：

```bash
brew install uv yt-dlp ffmpeg
```

首次运行本地 ASR 时，`uv` 会下载 Python 依赖，`faster-whisper` 会从 Hugging Face 下载所选模型。模型下载需要网络，但待转录的音频仍保存在本机。

## 快速使用

### 1. 优先检查 B 站 AI 字幕

如果安装了 [`bilibili-ai-subtitle`](https://github.com/ccBilly-aipm/bilibili-ai-subtitle)：

```bash
bilibili-ai-subtitle "<BILIBILI_URL>" --browser chrome --list
```

存在字幕时，导出 TXT/JSON 供后续校对；没有字幕时再运行本地 ASR。

### 2. 本地转录

在仓库根目录执行：

```bash
uv run --with faster-whisper --with opencc-python-reimplemented \
  scripts/transcribe_bilibili.py "<BILIBILI_URL>"
```

默认使用 Chrome 登录态、`faster-whisper` 的 `small` 模型、CPU `int8` 推理、中文语言提示和 OpenCC `t2s` 简体转换。

也可以复用已经下载的本地音频：

```bash
uv run --with faster-whisper --with opencc-python-reimplemented \
  scripts/transcribe_bilibili.py "<BILIBILI_URL>" \
  --audio /absolute/path/to/audio.mp3 \
  --model medium
```

脚本生成：

- `<BV_ID>.asr.json`：带起止时间的分段文本；
- `<BV_ID>.simplified.txt`：简体中文原始 ASR。

### 3. 清理已有字幕或转录

```bash
uv run --with opencc-python-reimplemented \
  scripts/normalize_transcript.py raw.txt normalized.txt
```

该脚本会删除 SRT/VTT 的独立序号和时间轴、保留正文数字和观点枚举、执行词组级繁转简，并合并逐句碎片但保留原有段落边界。

### 4. 校对和文章化

具体规则见 [`references/editorial-protocol.md`](references/editorial-protocol.md)。核心要求：

1. 由当前模型 修正明显 ASR 错字、标点、病句和术语不一致。
2. 按内容对照原始文本或时间戳 JSON，检查遗漏、数字、专名、转折和错误扩写。
3. 不得补造原视频没有的事实、因果、数据或结论。
4. 无法确认的词单独列入“待真人确认”，不要静默猜定。
5. 短稿可以只有一章。校对状态按实际工作记录。

### 5. 验证最终文章

```bash
uv run --with opencc-python-reimplemented \
  scripts/validate_article.py /absolute/path/to/article.md
```

验证器会检查繁体中文、摘要和章节、字幕序号和时间轴、碎片化排版，以及没有真人参与时的虚假人工校对声明。

## 隐私设计

### 浏览器 Cookie

本地 ASR 脚本使用 `yt-dlp --cookies-from-browser chrome`，让 Bilibili 在本机完成授权判断。Python 包装器不会直接检查或保存 Cookie 值，并会抑制 `yt-dlp` 的原始诊断输出；底层 Cookie 读取仍由本机 `yt-dlp` 完成，也不会生成 `cookies.txt`。

如果你不希望任何工具读取浏览器登录态，请不要运行 URL 下载路径；可以先自行准备有权处理的本地音频，再使用 `--audio`。

### 本地文件

仓库默认忽略媒体、字幕、转录稿、文章、Cookie 文件、缓存和 `.env`。未指定 `--output-dir` 时，脚本会创建随机命名、权限为 `0700` 的私有临时目录；输出文件使用 `0600` 且拒绝覆盖。也可以显式提供一个尚不存在的目录路径，脚本会在安全的父目录下创建它；为避免复用或链接攻击，已经存在的目录会被拒绝。

### 云端 ASR

本项目不默认调用云端 ASR。若自行改用 OpenAI、Deepgram、火山引擎或其他 ASR 服务，请先确认内容授权、隐私政策、数据保留和费用，并获得相关用户的明确许可。

文章校对是另一段数据去向：ChatGPT/Codex 和独立 AI 复核可能运行在远程模型上。向非本地模型发送完整转录、时间戳或私人内容前，请先确认授权；不接受远程模型时，请使用本地模型或真人离线校对。

## 测试

```bash
uv run --with pytest \
  --with opencc-python-reimplemented \
  --with faster-whisper \
  pytest -q tests
```

GitHub Actions（`.github/workflows/ci.yml`）在每次推送和 PR 时跑语法检查、全量测试、公开发布检查和 gitleaks 密钥扫描（工作区和 Git 历史都扫）。

验证 Codex skill 结构：

```bash
python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py .
```

Python 语法检查：

```bash
python3 -m py_compile scripts/*.py tests/*.py
```

公开发布前的 secrets 扫描：

```bash
gitleaks dir . --config .gitleaks.toml --redact --no-banner
```

验证精确发布文件 allowlist 和非 secret 隐私模式：

```bash
python3 scripts/verify_public_release.py .
```

## 常见问题

### Bilibili 返回 HTTP 412

先确认 Chrome 已登录 Bilibili，再重试。不要把浏览器 Cookie 复制到聊天、Issue、日志或仓库里。

### 视频没有字幕

这是正常情况。skill 会转入本地 `faster-whisper` 路径。视频越长、模型越大，CPU 转录越慢。

### 首次运行很慢

第一次需要下载 Python 依赖和 Whisper 模型。后续依赖已缓存时，可以按 `SKILL.md` 使用 `uv run --offline`，减少网络波动。

### 专有名词仍然不确定

不要只凭相似读音强改。优先查看视频标题、章节、画面文字和上下文；仍不确定时保留候选词及时间戳，等待真人回听。

### 为什么不直接输出“人工校对完成”

第二个模型或独立 Agent 仍然是 AI。只有真人实际回听并确认后，才能标注人工校对完成。

## 项目结构

```text
.
├── SKILL.md
├── agents/openai.yaml
├── references/editorial-protocol.md
├── scripts/
│   ├── normalize_transcript.py
│   ├── transcribe_bilibili.py
│   ├── validate_article.py
│   └── verify_public_release.py
├── tests/
├── SECURITY.md
└── README.md
```

## 限制

- ASR 不能保证专有名词、数字和口音内容完全正确。
- 本项目不会自动完成真正的真人逐字听校。
- 医疗、法律、保险和财务内容只能作为整理材料，不能替代专业意见。
- 请只处理你有权访问、下载和转换的视频或音频。

## 贡献

欢迎提交 Issue 和 Pull Request。所有测试和示例必须使用合成内容，不要上传真实转录、媒体、Cookie、账号信息或个人路径。

提交前请运行测试、skill validator、`py_compile` 和 `gitleaks`。

## 交接与基线

当前基线和日常维护说明见 [`docs/HANDOFF.md`](docs/HANDOFF.md)（2026-11-29 基线，涵盖测试、发布前检查和本机技能目录同步说明）。

## License

[MIT](LICENSE)
