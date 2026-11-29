# Engineering Factory V2.1 — validation report

## Root cause

V2's default skill flow required manual per-repository review/approval and its bundled lock was empty. `prepare` materialized files but did not invoke them. A runtime could silently use generic instructions without an invocation record. V2.1 introduces a mandatory bootstrap, exact upstream catalog, actual source-read commands, role/task-scoped receipts, mandatory references, application records, and final verification of invocation coverage.

## Observed results (2026-11-28 Pacific)

| Check | Observed result |
|---|---|
| Original V2 regression tests + new V2.1 tests | 55/55 passed, Python 3.13 |
| Catalog identity | 7 immutable commits, all 27 exact entrypoint blob IDs verified through connected GitHub file reads; TDD supporting reference also verified |
| Fixture full-stack bootstrap | 27 entrypoints, 7 repositories; no manual approvals |
| Fixture backend demo bootstrap | 16 entrypoints, 4 repositories; 16 native wrappers, 9 native agent configurations |
| Backend and QA invocation | 8 actual CLI reads (7 entrypoints across two role/tasks, 1 mandatory reference); invocation/ack/audit passed |
| HTTP API RED | Exit 1; expected missing /tasks route (404) |
| HTTP API GREEN | Exit 0; 2 tests passed (JSON response and unknown-route error) |
| QA repeat | Exit 0; same 2 actual HTTP tests passed |
| Full-team audit | Blocked as expected because other required roles were not invoked |
| Live upstream Git bootstrap in local container | Blocked: GitHub DNS/network unavailable |
| Actual Codex or Claude agent execution | Not run; native executables unavailable |

The demo used actual Python HTTP requests and subprocess test commands. It exercised the CLI invocation and audit path with synthetic local Git fixture repositories, not the real external skill text. The scripted adapter recorded that limitation in each acknowledgment. This verifies the plumbing and evidence contract, **not** the semantic performance of an autonomous team. The connected GitHub API independently verified catalog pins and retrieved actual upstream entrypoints; it did not run a native skill host. No upstream source text has been published with this repository.

## Reproduce

```bash
python3 -m unittest discover -s tests -v
python3 tests/smoke/run_demo.py --fixture --output /tmp/factory-fixture-demo
python3 tests/smoke/run_demo.py --output /tmp/factory-live-demo
```

The last command is the real-upstream retrieval/invocation smoke; it requires Git network access. The live CI job runs it and uploads only report metadata and product logs, never external sources. The live job is still a scripted harness, not a live LLM. Check GitHub Actions for the result. A real native host run must separately demonstrate agent dispatch, actual reads in context, implementation, reviewer independence, and all required role/tasks.

Regression coverage includes automatic installation with no approval loop, exact catalog validation, native wrappers, connector snapshot transport, tampered bytes rejection, reference reads, wrong role rejection, missing receipts, changed artifacts, final verify guard, and full-stack dependency selection. All prior scope, conflict and evidence regressions remain.
