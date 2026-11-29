> Historical V2 documentation. For the current V2.1 default bootstrap and invocation flow, see [README](../README.md) and [V2.1 validation](V2_1_TEST_REPORT.md).

# Engineering Factory V2 — technical design

## Goals and scope

Create reproducible, specialized team manifests for greenfield and existing backend/web/mobile products. Separate identity, methodology, domain expertise, orchestration and permission boundaries. Detect named and declared conflicts before execution; preserve independent QA and technical sign-off. Fail closed on unapproved or missing dependencies. Support Codex as the reference runtime; use a portable Agent Skill for other hosts.

Non-goals: autonomous service hosting, tool/sandbox enforcement, paid or production deployment, native execution of every upstream framework, cryptographic attestations of test results, semantic conflict detection with guarantees, and runtime-specific mobile infrastructure provisioning.

## Components and state

- Trusted registry (`registry/registry.json`): repositories, immutable file selectors, roles, allowed capability descriptions, exclusive owners, denied units, and default scopes. Maintained as code; changes require review.
- Project config: name, surfaces, mobile stack, native targets, new-product flag, write scopes, concurrency cap. Validated before planning.
- Plan: selected role -> required unit IDs; exclusive capability checks; required verification gates; ordered role waves. Principal contract ownership cannot overlap with implementers; overlapping implementers serialize. Manager handles task dependencies within a wave; the code does not dispatch tasks.
- Candidate store: a bare Git cache and per-repo/per-commit directory of selected Markdown and SHA-256 hashes. Exact blob selection from a commit; ambiguous/missing paths or symlinks rejected. No checkout, upstream script, or submodule execution.
- Lock: approved repo URL, full Git SHA, selected path and SHA-256 per unit. Approval requires prior inspection and explicit exact-commit confirmation. New unit paths and new commits need renewed review. No lock provided as preapproved by default.
- Manifest and packet generation: content-addressed run ID, pinned source text, scoped role instructions, native Codex TOML configs. Actual text is loaded by assigned agent only. Each packet identifies allowed scope, capability and immutable provenance.
- Verification: a structural evidence gate compares expected checks and reviewers with submitted records for one revision. It validates artifact presence, integrity and path safety; runtime/CI must prove commands were really run and reviewers really independent.

## Logical data relationships

```mermaid
erDiagram
  PROJECT ||--o{ ROLE_ASSIGNMENT : selects
  ROLE_ASSIGNMENT ||--o{ ASSIGNED_UNIT : references
  UNIT ||--o{ ASSIGNED_UNIT : describes
  REPOSITORY ||--o{ UNIT : contains
  REPOSITORY ||--o{ APPROVED_COMMIT : pins
  APPROVED_COMMIT ||--o{ APPROVED_BLOB : contains
  UNIT ||--o{ APPROVED_BLOB : resolved_as
  PROJECT ||--o{ RUN_MANIFEST : produces
  RUN_MANIFEST ||--o{ ROLE_PACKET : emits
  RUN_MANIFEST ||--o{ CHECK_RECORD : requires
  RUN_MANIFEST ||--o{ REVIEW_RECORD : requires
```

## Decisions

ADR-001: Use a stdlib Python CLI rather than an agent framework, so planning, pinning and validation can be deterministic and tested without inference.

ADR-002: Use upstream Agency Markdown as the role's mandatory source instead of reimplementing the persona. Keep Factory-authored guardrails above third-party text. Use narrowly scoped technique adapters (registry rules), not whole upstream orchestrators. Full semantic review is manual/agent-assisted because prompt composition cannot safely resolve all natural-language conflicts.

ADR-003: First-run explicit source approval rather than automatic install and trust of mutable branches. Approved pins can be fetched automatically only with network permission. This trades onboarding effort for supply-chain control. No dynamic plugin execution during dependency resolution.

ADR-004: Use generated native configs plus portable packets instead of implementing agent spawning in the CLI. Runtime is responsible for real subagents and parallelism. Generated configs are project-local and refer to state on the same machine. Re-evaluate native config syntax against installed host before production use.

ADR-005: Fail verification on missing, failed, stale or malformed records. Evidence validation is not attestation. Require CI on the product repo for execution enforcement; the packaged GitHub workflow tests the Factory itself.

## Security and remaining risks

Treat all upstream source text as untrusted instructions. Pin/hash validation limits silent drift but cannot prove safety or authenticity beyond reviewed Git objects. Local state and registry must be trusted and writable only by authorized actors. A malicious local user who can edit lock/cache/config may forge approvals. The CLI is not a hardened multi-tenant service; filesystem race prevention and repository policy enforcement belong to the host. External references/commands need separate review. Never put secrets into prompts or logs. Reject traversal and escaping symlinks in selected artifact paths, non-regular upstream blobs, ambiguous selectors and non-GitHub source URLs. Do not configure a project to write product secrets or upstream cache. Git fetch requires explicitly enabled network. Agent write scopes are advisory until enforced by worktree/sandbox and verified by diff. Release remains separately authorized.
