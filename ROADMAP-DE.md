# Roadmap / Entwicklungsplanung

| Scope | Status | Acceptance criteria |
| --- | --- | --- |
| V1.2 exact German reads | Tagged | Focused contract and policy tests pass; live mail paths tested with appropriate approval |
| Repository readiness | Unreleased | Documentation, privacy guard and CI reviewed; no credentials or private artifacts |
| V1.3 relative calendar dates | Planned | Time-zone and date-boundary tests; no create/delete grant |
| V1.3 web search | Planned | Read-only search selection; no unintended browser or shell authority |
| V1.3 workspace listing | Planned | Explicit workspace-scoped read; no write, shell or path escape |
| Account-list results and sender filtering | Planned | Empty result distinguished from missing evidence; sender-only queries correctly scoped |
| Natural-language variants | Planned | Negation, quotes, compound prompts, history and German variants tested |
| Multilingual retrieval/embeddings | Exploratory | Measure quality and privacy before choosing a model |
| UI localization and write operations | Exploratory | Separate review; no blanket authorization; explicit confirmation where required |
| Upstream contribution | Planned | Coordinate with maintainers; focused issue and PR, reproducible tests, no private artifacts |

Milestones are proposals, not release dates or guarantees. Prefer small PRs and retain the upstream security model.
