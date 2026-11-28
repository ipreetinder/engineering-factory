# Engineering Factory V2

An Agent Skills package and Python control plane for assembling engineering specialists to deliver backend services, web applications and mobile apps. **One orchestrator. Real upstream roles. Explicit capability ownership. Verified dependency inputs. Evidence-based delivery.**

This is not a hosted service or independent LLM runtime. It prepares a team and instructions for a capable agent host (Codex recommended). It does not itself call an LLM, spawn agents, execute the product's tests, deploy software or authenticate reviewer statements.

## Quick start (Codex)

Prerequisites: Python 3.11+, Git, a Codex host with terminal and subagents enabled, network access for first-time dependency discovery. No Python packages to install.

1. Clone or unpack this repository. Copy the **entire** `engineering-factory/` folder into the target product's `.agents/skills/engineering-factory/`. Keep registry, assets, scripts and references together. For other hosts, copy to the host's Agent Skills directory; native agent registration differs by host.
2. From the target project, create a config based on `engineering-factory/assets/project.example.json` (select surfaces, native targets, stack and actual project path ownership). The state directory is private local storage: ignore it in Git or put it outside the product repo. For example, on macOS/Linux:

```bash
SKILL="$PWD/.agents/skills/engineering-factory"
STATE="$HOME/.local/share/engineering-factory/my-product"
cp "$SKILL/assets/project.example.json" "$PWD/factory-project.json"
# Edit factory-project.json to match your product before continuing.
python3 "$SKILL/scripts/factory.py" plan --project factory-project.json
```

3. For each repository required by the plan, discover and review a candidate. First-time source approval is deliberate; no mutable upstream HEAD is trusted automatically. `inspect --fetch` performs a shallow bare fetch from the registry's explicit GitHub URL, does not run upstream code or check out files, and emits candidate text and hashes. Review the candidate Markdown, source commit, license, and necessary references before approving.

```bash
python3 "$SKILL/scripts/factory.py" inspect --project factory-project.json \
  --state "$STATE" --repo agency --fetch
# Read $STATE/candidates/agency/<commit>/manifest.json and the selected *.md files.
# Replace the placeholder with the full 40-character reviewed commit from inspect.
PIN='<reviewed full commit SHA>'
python3 "$SKILL/scripts/factory.py" approve --project factory-project.json \
  --state "$STATE" --repo agency --commit "$PIN" --confirm-commit "$PIN"
```

Repeat for `superpowers`, `bmad`, `gstack` and applicable `impeccable`, `expo`, `founder` repositories. The `plan` command lists required units; `registry/registry.json` maps units to repos and source paths. The supplied `registry/dependencies.lock.json` is an empty template, not a verified upstream lock. Approvals are recorded in `$STATE/dependencies.lock.json`. Review once per commit and set of needed source paths; subsequent runs reuse the approved versions. If an upstream path changes, inspection fails closed. Review changes to the trusted registry rather than substituting unreviewed files. For reproducibility across machines, distribute the reviewed lock (not the candidate cache) through a private, trusted channel; use `prepare --fetch` to retrieve exact approved commits into the new state directory. The cache and state must be owned by the trusted local user, not a project or agent with untrusted write access.

4. Generate the exact specialist packets and (optionally) Codex-native configurations:

```bash
python3 "$SKILL/scripts/factory.py" prepare --project factory-project.json \
  --state "$STATE" --codex-project "$PWD"
```

Open the manifest and inspect each assigned source for semantic conflicts, then start Codex in the target repository and invoke `$engineering-factory` (or explicitly ask to use the skill). Generated agent configs contain absolute paths to pinned material; do not commit those project-local configs or move the state directory. Restart/reload the host if newly created native agent configs are not discovered. The manager uses only the roles listed in this run's manifest; old generated configs must be removed or archived before preparing changed configurations. `prepare` never overwrites differing configs. Other runtimes can use generated Markdown packets with their native agent creation mechanism. When no native subagents exist, the manager must report sequential operation rather than claim independent agents.

Example request:

> Use Engineering Factory to implement a family task manager with a backend, responsive web UI and Expo iOS/Android clients. Maintain the PRD, ERD, API contracts, design system and task ledger. Delegate only after the API contract is frozen. Run actual integration, browser and native tests. Require independent QA, security, Reality Checker and principal sign-off. Do not spend money, publish or deploy without my approval.

## Architecture

```text
                        Factory manager (sole orchestrator)
                                       |
                plan -> dependency review -> approved commit lock
                                       |
                         scope / conflict resolution
                                       |
                 Agency persona + bounded specialist references
                                       |
                  runtime-native agents and isolated worktrees
                                       |
                    integrated revision -> independent evidence
                                       |
                         principal sign-off / user release
```

| Framework | Owned responsibility | Activation |
|---|---|---|
| The Agency | All specialist base role definitions | Required for every role |
| BMad | Requirements/PRD and architecture | Required for planning roles |
| Superpowers | Implementation planning, TDD, debugging and verification | Required for engineering roles |
| Impeccable | Web UI design and critique | Web projects |
| Expo | SDK-specific mobile design, navigation and data handling | Expo projects only |
| GStack | QA procedure and evidence | Required for QA roles; report-only |
| Founder Skill | Product risk and hypotheses | New products only |

Upstream Markdown is used as scoped reference rather than globally registering or invoking independent workflows. This is intentional: many upstream skills require scripts and additional references when run natively. Factory does **not** run those full native workflows. Approve and add subordinate materials to the trusted registry if a selected technique requires them; otherwise stop affected work. No paid service, telemetry, deployment or external communication is implied by selecting a skill.

Known conflict rules: Factory excludes Agency's orchestrator, BMad build orchestrator, Superpowers dispatcher/subagent lifecycle, and GStack ship; one capability owner per active technique. BMad cannot schedule engineering tasks; Impeccable cannot override the approved design contract; GStack QA cannot edit implementation; Expo cannot mandate remote paid builds. Deterministic validation rejects declared collisions. Semantic conflicts require human/agent review of the pinned text before dispatch. This is not a security sandbox or proof of prompt-injection resistance.

See `engineering-factory/references/policy.md`, `engineering-factory/references/operating-model.md`, and `docs/ARCHITECTURE.md` for lifecycle, ownership and threat model. `docs/TEST_REPORT.md` explains exactly what was executed.

## Verify a delivery record

`verify` validates metadata, required check and reviewer coverage, revision consistency, zero exit status, passing verdicts, distinct reviewer identities, artifact hashes and unresolved blockers. Actual test execution and reviewer authentication are the responsibility of the runtime and product CI. It always returns `release_authorized: false`.

```bash
python3 "$SKILL/scripts/factory.py" verify --project factory-project.json \
  --revision '<full integrated commit SHA>' --evidence evidence.json \
  --evidence-root ./reports
```

Evidence shape (`engineering-factory/assets/evidence.example.json` is a deliberately incomplete illustrative record, not a passing report). Include a separate entry for every `required_checks` and `required_reviewers` ID from `plan`. All artifacts must exist under the evidence root and have matching SHA-256. Do not fabricate evidence or use the example to claim a real run.

## Local tests and CI

```bash
python3 -m unittest discover -s tests -v
python3 engineering-factory/scripts/factory.py plan --project examples/full-stack.json
```

CI runs the offline regression suite on Python 3.11–3.13. Tests use **synthetic local Git fixtures**, not the actual upstream agent repositories. No network or LLM account is required. Live upstream resolution, native runtime discovery, agent coordination, and end-to-end app delivery require a separate integration run in a connected environment.

## Attribution and license

See `docs/UPSTREAM.md`. No upstream agent text or code is bundled; only repository URLs, path selectors, Factory policies, original software and synthetic test fixtures are included. Upstream sources retain their own licenses and terms. No third-party framework is endorsed by or affiliated with Engineering Factory. The original Factory code is provided without warranty. No license for public redistribution has been selected by the repository owner; review licensing before publishing publicly.
