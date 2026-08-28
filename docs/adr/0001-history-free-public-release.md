# ADR 0001: History-free public release

## Status

Accepted.

## Decision

Create a new standalone repository from an explicit file allowlist instead of mirroring the installed skill directory or any parent repository history.

## Consequences

The public repository contains only reviewed skill assets. Local project memory, real transcripts, media, browser state, and prior Git objects cannot enter through history. Future releases must repeat the same privacy and remote-readback gates.
