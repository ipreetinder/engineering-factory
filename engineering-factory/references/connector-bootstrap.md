# Connector-backed bootstrap (when direct Git is unavailable)

Use the normal `bootstrap` first. If raw Git cannot reach GitHub but the host has an authorized GitHub connector, use the connector for immutable file retrieval. Do not invent text or use mutable branches. The same catalog verifies both transports.

1. Run `factory.py plan --project <config>` and read `registry/catalog.json` and `registry/registry.json`. For every `required_units` ID, locate its repository URL, exact commit, path, expected Git blob and `required_refs`.
2. Fetch the entrypoint using the GitHub connector's file-read action with the exact owner/repository, path, immutable commit as ref and `encoding=base64`. Verify the returned blob SHA matches the catalog. For each `required_refs` entry, fetch its path relative to the entrypoint's directory at the same commit and verify its blob SHA. Do not execute any fetched script.
3. Write a **private** snapshot JSON file in the workspace's ignored/private state, using the connector's complete base64 content unchanged (whitespace is permitted). If necessary batch calls; do not summarize, truncate or re-encode from partial text. Do not publish this snapshot or third-party source. Shape:

```json
{"version":1,"units":{"sp_implementation":{"path":"skills/test-driven-development/SKILL.md","commit":"<catalog commit>","base64":"<exact connector base64>","refs":{"writing-good-tests.md":"<exact connector base64>"}}}}
```

Include every selected unit, not just this example. The CLI verifies the Git object SHA1 and UTF-8/size constraints before installation; any mismatch or absent required file blocks. In connector mode only explicitly catalog-pinned supporting references are imported; other docs require a reviewed catalog addition or the Git provider. If a mandatory technique cannot be safely applied due to missing tools/references, report it blocked. Do not claim a full native upstream workflow ran.

4. Retry:

```bash
python3 "$SKILL/scripts/factory.py" bootstrap --project "$PROJECT_CONFIG" --state "$STATE" --project-root "$PWD" --runtime portable --snapshot "$STATE/connector-snapshot.json"
```

The returned provider is `connector_snapshot`. The installation, scoped invocations, audit and verification are identical to Git mode. If the host cannot transfer exact connector bytes to its file workspace, report the blocker. Do not fabricate a substitute snapshot.
