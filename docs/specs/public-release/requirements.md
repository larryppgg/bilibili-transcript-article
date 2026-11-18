# Public Release Requirements

## Goal

Publish `bilibili-transcript-article` as a reusable public Codex skill without exposing user data or local runtime state.

## Requirements

- R1: The repository MUST contain the skill entrypoint, deterministic scripts, editorial protocol, tests, installation metadata, README, license, and security policy.
- R2: The repository MUST NOT contain real transcripts, downloaded audio/video, browser data, credentials, personal names, user-specific absolute paths, real query parameters, project memory, or Git history from the source environment.
- R3: The README MUST document installation, dependencies, workflow, privacy boundaries, usage, outputs, validation, troubleshooting, limitations, and contribution steps.
- R4: The release MUST pass unit tests, skill validation, secret scanning, privacy-pattern scanning, Python syntax checks, and an independent review before push.
- R5: The remote MUST be public, use `main`, and match the verified local commit and tree after push.

- R6: Article validation accepts one substantive body section for a short source. Section count follows content. The current model checks the draft against the source. A separate reviewer is optional and follows the user’s delegation instructions. Review status reflects work actually performed.

## Acceptance

Given a clean clone of the repository, a reviewer can inspect only publishable files, install the skill, run its tests, and verify that no real user artifact or credential is present.
