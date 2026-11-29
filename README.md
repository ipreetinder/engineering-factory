# Engineering Factory V2.1

An Agent Skills package and Python control plane for building software with specialist engineering teams. **Automatic pinned dependency installation, actual scoped skill invocation, and evidence-based delivery.**

V2 required manual approval of every external repository and only pointed agents at Markdown files. V2.1 fixes the default path: `bootstrap` installs the selected pinned dependencies and generates executable `invoke` commands. Every specialist must invoke assigned sources and record how they applied them. The final verification command checks invocation evidence as well as delivery evidence.

## Quick start

Prerequisites: Python 3.11+, Git (or an authorized GitHub connector and a byte-exact snapshot), a capable agent host, and network permission for first-time retrieval. No Python packages required. Copy the entire `engineering-factory/` directory into the host's skills directory, such as `.agents/skills/engineering-factory/` for Codex or `.claude/skills/engineering-factory/` for Claude Code. Include scripts, registry, assets and references, not just SKILL.md.

In the product repository:

```bash
SKILL="$PWD/.agents/skills/engineering-factory"
STATE="$HOME/.local/share/engineering-factory/my-product"
cp "$SKILL/assets/project.example.json" factory-project.json
# Edit config to reflect actual project surfaces, targets and owned paths.
python3 "$SKILL/scripts/factory.py" bootstrap --project factory-project.json \
  --state "$STATE" --project-root "$PWD" --runtime codex
```

Use `--runtime claude` for Claude Code or `--runtime portable` for ChatGPT Work and other agent hosts. Invoke Engineering Factory by name or `$engineering-factory` in a supporting host. The master skill runs bootstrap automatically. No individual dependency approval loop is needed for the built-in catalog. The command does not bypass host network or tool permissions. `--offline` uses an already cached exact Git commit. For connector-only environments follow [connector bootstrap](engineering-factory/references/connector-bootstrap.md) and use `--snapshot`.

Bootstrap returns `run_directory`, `installed_repositories`, `installed_units`, `native_wrappers`, `native_agents`, and the dispatch manifest. It selects only applicable roles and techniques. Project-local native registrations are run-scoped; restart/reload the host if necessary, or dispatch the generated packets to generic runtime-native subagents with the exact instructions. The portable invoke path works immediately. Keep generated `.agents/skills/ef-*`, `.claude/skills/ef-*`, `.codex/agents/ef2_*.toml`, `.claude/agents/ef2-*` and dependency state out of product Git; archive old generated files when changing runs. No unrelated files are overwritten.

## How it works

```text
User goal → plan → bootstrap (verify pinned entrypoints + references)
                    → Agency personas + scoped native wrappers / role packets
                    → manager assigns actual task IDs and invokes specialists
                    → invoke → raw upstream skill text in agent context
                    → actual work / tests → ack → audit task
                    → independent reviews → verify run + delivery evidence
```

| Framework | Responsibility | Activation |
|---|---|---|
| The Agency | Real specialist personas | Every role |
| BMad | Requirements and architecture | Planning roles |
| Superpowers | Planning, TDD, debugging, verification | Engineering/review roles |
| Impeccable | Web UI quality | Web projects |
| Expo Skills | Applicable SDK and native UI | Expo projects |
| GStack | Report-only QA method | QA roles |
| Founder Skill | Product risk hypotheses | New products |

The shipped catalog pins seven repositories and 27 actual entrypoint blob IDs, checked at immutable GitHub commits. Bootstrap retrieves only selected sources (16 entrypoints across four repositories for the backend example). Original upstream text is installed in a private run directory. Git mode retains adjacent Markdown supporting documentation, including the TDD reference. Upstream scripts, installers, telemetry and independent orchestration are not executed; those require separate explicit authorization and review. Native wrappers provide scoped invocation of real text rather than unrestricted execution of competing frameworks. Not every full upstream workflow can run without its own tool setup; report missing required capabilities as blocked.

## Invocation evidence

For each assignment use the role packet and the commands in `dispatch.json` (replace `TASK_ID` with the real task ID). For example, after bootstrap set RUN to the returned run directory:

```bash
python3 "$SKILL/scripts/factory.py" invoke --run "$RUN" --role backend \
  --task API-1 --unit sp_implementation
python3 "$SKILL/scripts/factory.py" invoke --run "$RUN" --role backend \
  --task API-1 --unit sp_implementation --reference writing-good-tests.md
```

The CLI emits original verified upstream instructions; the agent must read stdout and apply the permitted technique. For each assigned unit, after producing real artifacts, run:

```bash
python3 "$SKILL/scripts/factory.py" ack --run "$RUN" --role backend --task API-1 \
  --unit sp_implementation --artifact-root "$PWD" --artifact reports/api-1.log \
  --guidance 'Recorded actual expected RED test failure and GREEN suite after implementation.'
python3 "$SKILL/scripts/factory.py" audit --run "$RUN" --role backend --task API-1 --artifact-root "$PWD"
```

Audit fails unless all required entrypoints and required supporting references were read and acknowledged against existing unchanged task artifacts. Receipts prove CLI source reads, not that an LLM internalized them. Application acknowledgments are attestations. Keep actual logs, code diffs, test traces and reviewer identity separately.

Final sign-off requires every assigned role and completed task in `tasks.json` (array of `{"role":"backend","task":"API-1"}` entries), actual test/review evidence and the integrated revision:

```bash
python3 "$SKILL/scripts/factory.py" verify --project factory-project.json \
  --run "$RUN" --tasks tasks.json --artifact-root "$PWD" \
  --revision '<full integrated commit SHA>' --evidence evidence.json --evidence-root ./reports
```

`verify` checks required checks/reviewers, revision consistency, artifact hashes and invocation coverage. It does not run tests, authenticate reviewers or authorize release. `--legacy-evidence-only` is for V2 historical records, not normal V2.1 execution. Inspect/approve/prepare remain available for custom legacy dependency review.

## Tests and integration smoke

```bash
python3 -m unittest discover -s tests -v
python3 tests/smoke/run_demo.py --fixture --output /tmp/factory-fixture-demo
python3 tests/smoke/run_demo.py --output /tmp/factory-live-demo
```

The fixture run uses synthetic local Git sources, actual CLI invocation/ack/audit and a real loopback HTTP task API with RED→GREEN tests and a QA rerun. The live run uses the same driver and actual pinned upstream Git commits. The smoke driver is scripted, **not a real LLM agent runtime**; it intentionally rejects full-team sign-off when only backend and QA are exercised. CI runs offline regressions and the live-upstream smoke job. Check [the V2.1 report](docs/V2_1_TEST_REPORT.md) for observed results, not just planned checks.

## Security and provenance

Read [policy](engineering-factory/references/policy.md), [operating model](engineering-factory/references/operating-model.md) and [upstream attribution](docs/UPSTREAM.md). No upstream source is bundled or published, only immutable repository/path/blob metadata and original Factory code. Updating the catalog requires explicit review and regression testing. Native wrapper generation and role dispatch do not provide an OS sandbox or guarantee semantic adherence. The host must enforce permissions, workspace isolation and independent verification. The original code is provided without warranty; no license for redistribution has been selected by the repository owner.
