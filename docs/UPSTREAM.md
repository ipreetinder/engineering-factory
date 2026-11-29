> V2.1 exact commits and entrypoint blob IDs are pinned in `engineering-factory/registry/catalog.json`. The BMad PM selector is now `skills/method/bmad-agent-pm/SKILL.md`; see the current README for automatic bootstrap.

# Upstream sources and adapters

These links identify the source repositories and upstream documents consulted during design. The CLI fetches an exact commit only after explicit approval (or fetches a candidate for review). It does not vendor upstream code, execute upstream installers, or claim that each project's full native workflow is installed. Actual upstream checkout/commit integrity and all path selectors require live first-run verification.

| Source | Role or technique | Repository |
|---|---|---|
| Agency Agents | Real specialist personas | https://github.com/msitarzewski/agency-agents |
| Superpowers | TDD, debugging, planning, verification | https://github.com/obra/superpowers |
| BMad | PRD/architecture | https://github.com/bmad-code-org/BMAD-METHOD |
| Impeccable | Web design | https://github.com/pbakaus/impeccable |
| Expo | Expo/React Native design and engineering | https://github.com/expo/skills |
| GStack | QA | https://github.com/garrytan/gstack |
| Founder | Bounded hypothetical product review | https://github.com/Jakeschincariol/founder-skill |

Confirmed examples of source paths from public repository documentation:
- Agency `engineering/engineering-{frontend-developer,backend-architect,mobile-app-builder,software-architect,devops-automator}.md`, `security/security-appsec-engineer.md`, `testing/testing-{api-tester,evidence-collector,reality-checker}.md`, `design/design-ui-designer.md`, `project-management/project-manager-senior.md`, `project-management/project-management-project-shepherd.md`.
- Superpowers `skills/test-driven-development/SKILL.md`, `skills/systematic-debugging/SKILL.md`, `skills/writing-plans/SKILL.md`, `skills/verification-before-completion/SKILL.md`.
- BMad `skills/method/bmad-architecture/SKILL.md`; PM selector uses a unique suffix `bmad-agent-pm/SKILL.md` based on documented skill ID, not a live checkout verification. Missing/ambiguous selector requires a reviewed registry change.
- Impeccable `plugin/skills/impeccable/SKILL.md`.
- Expo `plugins/expo/skills/expo-native-ui/SKILL.md`, `expo-overview/SKILL.md` and the documented sibling skills.
- GStack `qa/SKILL.md`.
- Founder `skills/founder-board/SKILL.md`.

For every source, honor upstream licensing and required attribution, especially if redistributing approved content. Do not auto-run upstream workflows, code examples, feedback tools, paid service commands or unreviewed references. The Factory owns the lifecycle and release authorization remains with the user.
