# Odysseus – German Language Support

[Deutsch](README-DE.md) · [Changelog](CHANGELOG-DE.md) · [Roadmap](ROADMAP-DE.md) · [Contributing](CONTRIBUTING-DE.md) · [Privacy](PRIVACY-DE.md)

An experimental community extension of [Odysseus](https://github.com/odysseus-dev/odysseus), focused on German read-only agent requests. It is not an official upstream release or a complete UI translation.

## Compatibility and status

- Extension tag: `technikbuddy-de-v1.2`.
- Upstream base: `e3d13f40dadc60c6f717389b26ab9a6de9914919` (`dev`).
- Extension commit: `dc34dcb1207ff1aa78d7dab9044c8a1426c82c09`.
- License: [GNU AGPL-3.0](LICENSE). Upstream copyright and license notices are retained.

V1.2 recognizes selected full German inventory requests, including inbox listing, unread mail, an inbox-only text search, and several other inventory domains. Exact request authority and policy restrictions remain in place. The patch handles equivalent omitted inbox defaults and supplies an exact search schema. Searching for a sender name is currently free-text search, not a strict sender filter. Calendar-relative requests, web search, workspace listing, write operations, and UI localization remain incomplete. Some domains have contract-level tests only. No comprehensive security audit has been performed.

## Install in a clean checkout

Requires Git and Docker with Compose v2. See the [German guide](README-DE.md) for PowerShell commands and [upstream setup](website/setup.md) for deployment requirements.

```bash
git clone --branch technikbuddy-de-v1.2 --single-branch https://github.com/Technik-Buddy/odysseus.git odysseus-german
cd odysseus-german
export ODYSSEUS_IMAGE=odysseus-german:v1.2
docker compose build odysseus
cp .env.example .env
docker compose pull chromadb searxng ntfy
docker compose up -d --no-build --pull never
```

Build before adding any private configuration. Use the same local image name for subsequent Compose commands; do not pull it from a registry. Keep this deployment separate from existing installations and adjust ports/data paths if running both. The default UI is `http://localhost:7011`. Never publish startup logs: they may contain the initial administrator password.

Configure a test account containing synthetic messages and a tool-capable model. Select Agent mode and enable native tools while keeping approval prompts enabled. A cloud model provider may receive prompt content and tool results; local hosting alone does not ensure local processing.

## Reproduce the regression tests

```bash
docker run --rm --network none --cap-drop ALL --security-opt no-new-privileges \
  --entrypoint python -w /app \
  --mount "type=bind,source=$PWD/tests/test_german_read_routing.py,target=/tmp/test_german_read_routing.py,readonly" \
  odysseus-german:v1.2 -c "import runpy; runpy.run_path('/tmp/test_german_read_routing.py', run_name='__main__')"
```

Tests exercise German parsing, exact authorization, denied mutations and parameter variants, search schema constraints, and selected English behavior. No mailbox, API key, or running application is required. Live runtime checks are separate and must use synthetic data. Full test guidance is in [CONTRIBUTING.md](CONTRIBUTING.md).

## Contributions and security

Open focused issues or PRs for the extension, targeting its development branch. Upstream submissions must follow the upstream contribution policy (including an issue first for coding-agent work and target `dev`). Never submit real mail, account identifiers, credentials, logs, screenshots or databases. See [PRIVACY-DE.md](PRIVACY-DE.md) and [SECURITY.md](SECURITY.md). Report vulnerabilities privately, not in public issues.
