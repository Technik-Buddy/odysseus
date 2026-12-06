# Datenschutz / Privacy and publication safety

This guide applies to the community extension. It is not a legal compliance certificate or a promise that data cannot leak. See the original [SECURITY.md](SECURITY.md) for deployment security.

## Never publish

- Real email, attachments, chat history, memory, contacts, calendar entries, customer data or screenshots from production.
- `.env`, backup copies, tokens, passwords, SSH/private keys, session files, database files, runtime directories, Docker volumes, image layers from a live checkout, or unredacted logs (including startup logs).
- Private Git author/committer emails or identifying paths, hostnames, IDs or account names in fixtures. Use a public GitHub noreply identity where appropriate.

Git ignore rules do not protect already tracked files or prior commits. Docker ignore rules are separate from Git rules. A Dockerfile with `COPY . .` can copy untracked files unless explicitly excluded. Build distributable images from a clean Git checkout or a reviewed `git archive` of the exact source commit, never from a running installation. Do not upload existing locally built images without verifying their full layer history. Do not share production data with CI.

## Before publishing

Review `git status --short`, `git diff --cached --stat`, `git diff --cached`, `git log --format=fuller BASE..HEAD` and `git diff BASE HEAD` locally. Replace `BASE` with the reviewed upstream base. Inspect the complete reachable commit history and any tags to be pushed. Verify public author/committer metadata. Run the privacy guard after committing; it checks changed file versions in commits after the reviewed base, but is a limited heuristic, not a general scanner. Use a dedicated secret scanner with redacted output where possible. Never paste the scanner's raw findings into public issues.

Push only intended branches and tags. Do not use `git add .`, `git push --all` or `git push --mirror` in a live installation. Enable GitHub secret scanning, push protection, private vulnerability reporting and 2FA where available. Review Actions permissions, require appropriate checks on the development branch where supported, and use hosted ephemeral runners without repository secrets for public PRs. Do not run untrusted PRs on a machine that has access to private mail or local files.

## AI providers

Self-hosting the application does not guarantee local inference. Agent prompts, retrieved mail contents, documents, memory and tool results may be sent to a configured cloud model provider. Check provider terms, retention, data location, access controls and contractual requirements before using real or confidential information. Use synthetic fixtures for testing and an appropriate local model or approved provider for sensitive workloads. Keep request authority, tool policy and approval prompts active. A read-only tool can still disclose private data to a provider.

## Suspected disclosure

Stop sharing the affected material, revoke/rotate exposed credentials, assess which data and recipients were involved, and review relevant notification obligations. Removing a public commit or deleting an image does not guarantee removal from caches, clones or previously published layers. Do not open a public issue containing the secret or exploit details. Use private GitHub vulnerability reporting if enabled on the fork; otherwise use a verified private maintainer channel. For upstream vulnerabilities, follow [upstream SECURITY.md](https://github.com/odysseus-dev/odysseus/blob/dev/SECURITY.md).
