# Änderungsprotokoll der deutschen Erweiterung / Extension changelog

Die Versionsnummern beziehen sich ausschließlich auf die Erweiterung, nicht auf Odysseus selbst. Historische V1.0/V1.1 waren lokale Entwicklungsstände, keine eigenständigen öffentlichen Releases.

## Unreleased

- Bilingual extension documentation, reproducible clean-checkout installation and contribution guidance.
- Additional Git and Docker build-context exclusions; privacy guard for changes relative to the upstream base.
- Focused, isolated regression workflow; no image publication, no live accounts, no provider credentials.

## V1.2 – 2026-12-06

Tag: `technikbuddy-de-v1.2`.

- V1.0: bounded German read grammar, exact read contracts, negative cases for ambiguous requests and prohibitions.
- V1.1: equivalent optional inbox defaults for newest mail, preserving result limits.
- V1.2: equivalent unread defaults, exact inbox search schema, regression tests with synthetic values.
- Known limitations: free-text rather than strict sender-only matching; account-list presentation, relative calendar dates, web and workspace routing unresolved. No complete translation or full security audit.
