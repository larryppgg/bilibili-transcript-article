# Public Release Design

## Shape

Use a history-free standalone repository whose root is the skill root. Copy files through an explicit allowlist from the installed skill, then add public documentation and release policy files.

## Privacy boundary

Publish source, synthetic tests, and generic instructions only. Exclude `.project-memory`, caches, media, transcripts, generated articles, browser state, environment files, and local filesystem paths. Browser cookies may be read locally by `yt-dlp` at runtime but are never persisted by this repository.

## Verification

Run syntax and unit tests, Codex skill validation, gitleaks, privacy-pattern searches, full tracked-file review, independent security/release review, then create the public remote. After push, read back repository visibility, default branch, remote tree, and commit identity.
