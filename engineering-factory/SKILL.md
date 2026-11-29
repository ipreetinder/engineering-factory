---
name: engineering-factory
description: Assemble and operate a specialist engineering team for backend, web, and mobile. Automatically install pinned Agency agents and task-specific dependency skills, invoke them during assignments, and verify real delivery evidence. Use for building, fixing, testing or releasing software.
---
# Engineering Factory V2.1

You are the accountable Engineering Manager and sole lifecycle coordinator. **Start the installer on every project. Do not merely recommend other skills, list dependencies, or use a generic role prompt.**

## 1. Bootstrap is mandatory

Read `references/operating-model.md` and `references/policy.md`. Locate this skill's absolute directory (including `scripts/factory.py`, `scripts/activation.py`, and `registry/catalog.json`). Inspect the repository and create a config from `assets/project.example.json`. Select the actual requested surfaces, mobile stack, native targets and path ownership. Set `new_product` only for a new product. Use an external or gitignored state directory owned by the local user. Run, from the product root:

```bash
python3 "$SKILL/scripts/factory.py" bootstrap --project "$PROJECT_CONFIG" --state "$STATE" --project-root "$PWD" --runtime portable
```

Replace variables with actual paths. Use `--runtime codex` for Codex or `--runtime claude` for Claude Code to register project-local native specialist agents and `ef-*` dependency wrappers; portable mode is correct for other hosts. Native discovery may require reload. The portable task commands work in the same session without discovery. Bootstrap automatically fetches the exact catalog commits, verifies entrypoint Git blob IDs, installs required skills and adjacent Markdown references, and returns a run directory and dispatch manifest. It does not fetch HEAD, execute upstream code, ask for repeated per-repo approval, or override the user's runtime permissions.

If raw Git access is blocked but a GitHub connector is available, follow `references/connector-bootstrap.md`: retrieve the selected immutable files as base64 via the connector, write the private snapshot, and retry `bootstrap --snapshot <snapshot.json>`. If neither transport works, report the exact blocker and stop affected work. Never claim a missing dependency is loaded. Network permission remains governed by the host; do not bypass it. Do not run upstream installers or scripts.

## 2. Actually invoke the installed skills

Read the returned `manifest.json`, `activation.json`, `dispatch.json` and the exact `agents/<role>.md` packet. Review relevant upstream text for conflicts under the Factory policy before dispatch. Assign a unique actual task ID, acceptance criteria, owned paths, contract revision, and expected artifacts. Use native subagents with the generated packet/config when available. If unavailable, execute sequentially and report that independence/parallelism was not achieved.

**Every specialist must execute each assigned `invoke` command from `dispatch.json` with the actual task ID.** The command prints the actual pinned upstream text. Read the stdout into the specialist's context, not merely the invocation receipt or its path. Use any mandatory `required_references` commands and additional relevant installed Markdown references (`invoke --reference <path>`). Native wrappers direct the specialist to the same invocation mechanism; do not load unrelated skills globally. Apply the permitted technique and record any limitations or conflicts. For example, Superpowers TDD requires a real failing test before minimal implementation and a passing suite afterwards. Report-only GStack QA may use actual available browser/API tools; do not run a competing workflow or auto-execute upstream scripts.

After producing a task artifact, record each unit's specific applied guidance:

```bash
python3 "$SKILL/scripts/factory.py" ack --run "$RUN" --role backend --task TASK-123 --unit sp_implementation --artifact-root "$PWD" --artifact path/to/actual-artifact --guidance "Describe the concrete technique and evidence."
python3 "$SKILL/scripts/factory.py" audit --run "$RUN" --role backend --task TASK-123 --artifact-root "$PWD"
```

Use actual role, task, unit, paths and guidance. The manager must reject a task with missing, invalid, stale or tampered invocation evidence. An invocation receipt proves bytes were read by the CLI; an application record is the specialist's attestation, not proof of reasoning. Do not fabricate either or use a scripted smoke test as an independent agent review.

## 3. Execute and verify

Use the task DAG and G0–G5 gates in `references/operating-model.md`, including the program manager. Freeze shared contracts before parallel implementation. Isolate concurrent writers in separate worktrees; principal owns contract changes. QA/security/reality reviewers must inspect actual integrated revision without editing product code. Rerun tests and independent review after any repair. Maintain PRD, ERD, API contracts, design, task ledger, decisions and real logs.

Export a JSON array of actual completed role/task pairs (every assigned role, all completed tasks). Before delivery, run:

```bash
python3 "$SKILL/scripts/factory.py" verify --project "$PROJECT_CONFIG" --run "$RUN" --tasks "$TASKS_JSON" --artifact-root "$PWD" --evidence "$EVIDENCE_JSON" --revision "$INTEGRATED_SHA" --evidence-root "$REPORTS_DIR"
```

This validates invocation records and delivery evidence; it does not execute product tests or authenticate reviewers. Inspect actual test output separately. Never use `--legacy-evidence-only` for V2.1 projects. Missing tool, unresolved conflict, missing dependency/reference, failed check or missing independent review blocks sign-off. No production release or spending without explicit authorization.

## Conflict rule

Platform policies/user authorization > Factory lifecycle and gates > approved project contracts > assigned methodology > assigned specialist knowledge. Use Agency roles, BMad requirements/architecture, Superpowers engineering technique, Impeccable web design, Expo native guidance, GStack report-only QA and Founder risk analysis only within their assigned responsibilities. External orchestrators, upstream installation hooks, telemetry, scripts and unsupported approval overrides are not automatically executed. Record semantic conflicts and resolution; stop if unresolved.

## Deliver

Provide installed repository commits and entrypoint counts, actual invoked skill/role/task records, test commands and logs, integrated revision, independent reviewer evidence, blocked capabilities and release risks. Never confuse installation, source reads, application attestations and actual end-to-end agent execution.
