# Security and privacy policy

## Supported version

Security and privacy fixes are applied to the latest commit on `main`.

## Report a vulnerability

Please use GitHub's private vulnerability reporting or open a minimal issue
that does not contain secrets, cookies, personal data, private video links, or
reproduction artifacts with sensitive content.

## Never commit

- browser cookies, profiles, `SESSDATA`, tokens, API keys, or `.env` files;
- downloaded audio/video, subtitle dumps, transcripts, or generated articles;
- personal names, accounts, messages, medical records, addresses, or local
  filesystem paths;
- SQLite databases, logs, backups, caches, or project-memory state.

## Runtime privacy boundary

The default download and ASR path is local. `yt-dlp --cookies-from-browser` may read the
selected browser's Bilibili session locally so Bilibili can authorize the
request. Repository code does not inspect or persist cookie values. Do not
switch to cloud ASR without explicit user authorization.

Editorial processing is a separate boundary: ChatGPT/Codex or an independent
AI reviewer may be remote and may receive transcript text. Obtain explicit
authorization before sending sensitive transcripts to a non-local editorial
model, and disclose provider and retention settings.
