# Contributor Instructions

- Treat `SKILL.md` as the public behavior contract.
- Keep examples synthetic. Never commit real video transcripts, media, cookies,
  browser profiles, credentials, personal paths, or generated user articles.
- Preserve the local-first privacy boundary: media stays local unless the user
  explicitly authorizes a cloud ASR provider.
- Treat editorial models as a separate boundary. Obtain authorization before
  sending sensitive transcripts to a non-local model runtime.
- Add or update tests for behavioral changes.
- Before publishing, run the unit tests, skill validator, Python syntax checks,
  `gitleaks`, and the privacy-pattern scan documented in `README.md`.
