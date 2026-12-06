# Phase 2 reproduction

The scientific protocol, all 2,800 task messages, schedule, aggregation, encoding handling and analysis plan were frozen before execution. The original Phase 1 release is an immutable input. Reproduction is a new scientific run and requires author authorization; these commands do not run automatically.

The runner reuses the approved Phase 2A SSH/Ollama process manager and approved GPU layer placements. It never reads ground truth. No driver, dependency, model weight, production service configuration or backend version was changed. Existing Qwen weights, thirteen GPU workers and dynamic queue infrastructure were reused. The only new monitoring is read-only GPU power/CPU/RAM sampling.

```bash
python3 output/phase2/scripts/freeze_protocol.py
python3 output/phase2/scripts/run_experiment.py
```

`freeze_protocol.py` refuses changed protocol contents and verifies the original Phase 1 hashes. It freezes the actual scientific prompts and task list. The runner checkpoints each unique logical request once and never retries it automatically. Existing completed or failed request IDs are not resubmitted. Model initialization uses empty model-loading API calls, with no verification prompt and no generated verification tokens; these controls are logged separately from the 2,800 scientific invocations.

For a fresh independent replication, copy the protocol/scripts into a new approved output directory and deliberately start with an empty checkpoint. Do not delete or overwrite this run's results. `execution_manifest.json` records invocation timing and runner hashes; `worker_configuration.json` records actual backend versions and placements.

The following commands analyze already-saved observations without model calls. The existing Python 3.10 NumPy/SciPy/Matplotlib packages on this Mac are x86_64, so use the installed Rosetta-compatible interpreter mode. No package installation or infrastructure modification is needed.

```bash
arch -x86_64 /Library/Frameworks/Python.framework/Versions/3.10/bin/python3 output/phase2/scripts/analyze_experiment.py --watch
arch -x86_64 /Library/Frameworks/Python.framework/Versions/3.10/bin/python3 output/phase2/scripts/analyze_experiment.py --final
MPLCONFIGDIR=/private/tmp/iconi-phase2-mpl arch -x86_64 /Library/Frameworks/Python.framework/Versions/3.10/bin/python3 output/phase2/scripts/make_figures.py
python3 output/phase2/scripts/write_experimental_handoff.py
```

The observer reports only completed source-balanced blocks and does not alter execution. Interim reports are descriptive; all final paired tests use the complete fixed 200-item set. Primary statistics use original labels and effective parsed responses; strict-only statistics and ambiguity-exclusion sensitivity remain separate. Binary abstentions count as errors rather than being silently assigned to a class.

The independent reviewer committed a blinded per-claim review before inspecting ground truth and never contacted the evaluated Qwen model. This is independent assistant adjudication, not human validation. Original labels remain unchanged, including the 25 scope cases flagged for author review. Review provenance and hashes are in `review/`.

Sampled energy is gross GPU-only power integration, not whole-system electricity or monetary cost. CPU execution and PCIe overhead contribute to measured latency, but CPU energy and isolated PCIe counters were not measured. Raw response and resource logs allow reanalysis. Model-load/daemon setup time is separate from scientific makespan. No post-hoc model or prompt tuning occurred.
