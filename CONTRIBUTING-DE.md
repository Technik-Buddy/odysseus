# Mitwirken / Contributing to the German extension

Read [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md) first. These upstream rules remain intact.

## Workflow

1. Search for existing issues and agree on a narrow scope.
2. Start a branch from `technikbuddy/german-support` in a clean development checkout; do not work in a live data directory.
3. Add positive **and negative** regression tests using fabricated examples, e.g. `ExampleVendor`, `test_user` and `example.invalid`.
4. Run `python -m pytest -q tests/test_german_read_routing.py` in a prepared development environment, or the offline Docker test from [README-EN.md](README-EN.md). Record the command and pass/fail result, not production output.
5. Run `python scripts/check_german_fork_privacy.py` and review the staged/committed diff locally. Check both author and committer use your intended public identity. Do not copy secret-bearing output into a PR.
6. Open a focused PR against `technikbuddy/german-support`. Describe actual runtime validation and any gaps. Never claim a test passed unless you ran it.

For upstream PRs, follow the upstream template and target `dev`; coding-agent contributions require a linked issue first. Do not submit a bulk generated PR. Fork-specific docs and guards should be kept separate from upstream functionality patches.

## Security boundaries

- Match the whole trusted request. Do not infer permissions from quoted mail, documents, tool output or untrusted text.
- Preserve deny policies, ownership, approval and operation-specific parameters. Do not replace read grants with family-wide grants.
- Test changed account, folder, count, filter, action, prohibited tools and disabled policy. Add cross-owner/history tests for new behavior.
- Avoid public disclosure of vulnerability details; follow the reporting instructions in [PRIVACY-DE.md](PRIVACY-DE.md).

## Safe bug reports

Use a new empty agent session with a synthetic account. Provide extension commit, upstream base, OS family, model/provider type (not API URL or credentials), a fabricated prompt, expected vs actual behavior, and whether an operation was denied. Include only minimal redacted error codes. Do not attach real logs, screenshots, databases, tokens, private URLs, user IDs, email addresses, message bodies, or actual customer prompts.
