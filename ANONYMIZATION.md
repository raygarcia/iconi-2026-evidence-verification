# Hardware metadata anonymization

This private review release replaces all 13 original GPU UUIDs with consistent `GPU-ANON-01` through `GPU-ANON-13` aliases, including dictionary keys and telemetry CSV strings. The UUID-to-alias correspondence is not distributed. Recorded process IDs and per-run temporary log paths are removed from worker configuration records. Generic temporary-directory examples and executable process-management code remain for reproducibility; they contain no observed process IDs or original temporary locations.

All other values in changed scientific JSON/JSONL files were compared structurally with the prior snapshot and matched exactly after applying only these metadata transformations. Dataset bytes, labels, protocol, tasks, archived scientific runner, decisions, response text, token counts, timings, power measurements, numerical metrics, tables and figures are unchanged. No scientific experiment was rerun.

`COPY_MANIFEST.json` retains original archival hashes as provenance and adds sanitized hashes where repository bytes differ. `MANIFEST.json` verifies the current sanitized snapshot. Historical archive hash manifests describe the original archive, not a requirement that anonymized files retain their original hashes.

For a separate replication, configure the untracked host configuration and map each anonymous GPU ID to an actual local GPU UUID in its `gpu_uuids` object (see `hosts.example.json`). The transport adapter resolves that mapping only when starting a worker. Scientific prompts and aggregation remain unchanged.

Commit author and committer email fields are empty. The repository-local Git email setting is also empty to prevent accidental reuse of a personal address.

Git history was replaced with a clean root commit, and local old references/reflogs were removed. Use a fresh clone after this rewrite; merging an old clone can restore identifying history. GitHub may retain unreachable commits or cached views; force-pushing is not a guarantee of server-side erasure.
