> Historical V2 documentation. For the current V2.1 default bootstrap and invocation flow, see [README](../README.md) and [V2.1 validation](V2_1_TEST_REPORT.md).

# V2 local validation report

## Result: PASS (offline control-plane tests)

Executed with Python 3.13.5 and Git in the build environment. The 39-test suite passed. No real app, actual upstream checkout, or LLM runtime was used. All upstream Git object fixtures are synthetic and created during the tests, not supplied as approved production dependencies. The workflow configuration is included for future GitHub Actions execution; GitHub CI has not run.

| Area | Evidence |
|---|---|
| Team selection | Full-stack selects 12 roles and 27 scoped units; backend-only and native iOS cases select fewer units, excluding unrelated Expo/web/Founder guidance. |
| Conflict policy | Denied orchestrator, duplicate capability, conflicting shared paths, invalid scope and principal contract overlap are rejected or serialized. |
| Supply chain | Bare Git fixture repositories exercise candidate inspection, SHA and file-hash review, explicit approval, pinned blob resolution, symlink/ambiguous/missing source rejection, lock tampering and approval expansion. Network fetch argument construction is mocked. |
| Composition | All 12 native configs parse as TOML; all 27 materialized Markdown blobs match their manifest hashes; repeated preparation produces the same run ID; unrelated config overwrite is rejected. |
| Quality gate | Synthetic evidence passes only when all checks/reviews match the target revision and hashes. Missing, stale, failed, blocked, duplicate, tampered and path-escaping evidence is rejected; release is never authorized by the validator. |
| CLI | Successful planning and blocked preparation with a missing lock tested as subprocesses. |

## Open acceptance items

1. Discover and approve real upstream Git commits on a network-enabled host; verify all selected path selectors, licenses and supporting material, especially the BMad PM suffix selector. No actual upstream commit pins are preapproved in the shipped package.
2. Test native Codex agent discovery and creation in an installed, supported runtime. Run semantic-conflict reviews on the actual pinned sources; deterministic validation is not a natural-language conflict proof. 
3. Build a vertical slice with backend, web, iOS and Android clients; validate worktree isolation, real parallel execution, independent review, real browser and native tests, and release governance. Test runtime behavior against malicious skill content before use in sensitive repositories.
4. Push to the user's intended private GitHub repository and check GitHub Actions; new-repository creation and remote push were unavailable in the connected environment. Do not claim remote CI passed.

## Executed command and raw output

`python -m unittest discover -s tests -v`

```text
test_cli_blocked (test_factory.CLI.test_cli_blocked) ... ok
test_cli_plan (test_factory.CLI.test_cli_plan) ... ok
test_blocked_check (test_factory.Evidence.test_blocked_check) ... ok
test_blocker (test_factory.Evidence.test_blocker) ... ok
test_duplicate_check (test_factory.Evidence.test_duplicate_check) ... ok
test_failed_check (test_factory.Evidence.test_failed_check) ... ok
test_missing_native (test_factory.Evidence.test_missing_native) ... ok
test_pass_no_release_authority (test_factory.Evidence.test_pass_no_release_authority) ... ok
test_path_escape (test_factory.Evidence.test_path_escape) ... ok
test_reviewer_not_independent (test_factory.Evidence.test_reviewer_not_independent) ... ok
test_stale_review (test_factory.Evidence.test_stale_review) ... ok
test_symlink_escape (test_factory.Evidence.test_symlink_escape) ... ok
test_tampered_evidence (test_factory.Evidence.test_tampered_evidence) ... ok
test_backend_only (test_factory.Planner.test_backend_only) ... ok
test_bad_path (test_factory.Planner.test_bad_path) ... ok
test_conflicting_scopes_serialize (test_factory.Planner.test_conflicting_scopes_serialize) ... ok
test_contract_scope_rejected (test_factory.Planner.test_contract_scope_rejected) ... ok
test_duplicate_capability_owner (test_factory.Planner.test_duplicate_capability_owner) ... ok
test_full_stack (test_factory.Planner.test_full_stack) ... ok
test_invalid_inputs (test_factory.Planner.test_invalid_inputs) ... ok
test_lifecycle_ownership (test_factory.Planner.test_lifecycle_ownership) ... ok
test_native_does_not_load_expo (test_factory.Planner.test_native_does_not_load_expo) ... ok
test_parallel_limit (test_factory.Planner.test_parallel_limit) ... ok
test_registry_denied_unit (test_factory.Planner.test_registry_denied_unit) ... ok
test_registry_valid (test_factory.Planner.test_registry_valid) ... ok
test_scope_override (test_factory.Planner.test_scope_override) ... ok
test_scoped_skill_composition (test_factory.Planner.test_scoped_skill_composition) ... ok
test_untrusted_origin (test_factory.Planner.test_untrusted_origin) ... ok
test_ambiguous_source (test_factory.SupplyChain.test_ambiguous_source) ... ok
test_approval_requires_review (test_factory.SupplyChain.test_approval_requires_review) ... ok
test_candidate_modified (test_factory.SupplyChain.test_candidate_modified) ... ok
test_fetch_uses_only_approved_url_and_sha (test_factory.SupplyChain.test_fetch_uses_only_approved_url_and_sha) ... ok
test_full_lifecycle_and_native_config (test_factory.SupplyChain.test_full_lifecycle_and_native_config) ... ok
test_missing_path_after_expanding_project (test_factory.SupplyChain.test_missing_path_after_expanding_project) ... ok
test_missing_source (test_factory.SupplyChain.test_missing_source) ... ok
test_mutable_pin_rejected (test_factory.SupplyChain.test_mutable_pin_rejected) ... ok
test_symlink_source (test_factory.SupplyChain.test_symlink_source) ... ok
test_unapproved_dependencies_fail_closed (test_factory.SupplyChain.test_unapproved_dependencies_fail_closed) ... ok
test_wrong_confirmation (test_factory.SupplyChain.test_wrong_confirmation) ... ok

----------------------------------------------------------------------
Ran 39 tests in 2.959s

OK

```
