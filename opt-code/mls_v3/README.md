# MLS v3 experiments

Follow the [build instructions](../../README.md#6-reproducing-the-experiment) first. The driver runs in the foreground. Running `resume` starts a prepared study or continues an interrupted one.

```bash
python3 -B opt-code/mls_v3/study.py prepare
python3 -B opt-code/mls_v3/study.py resume
python3 -B opt-code/mls_v3/study.py status
python3 -B opt-code/mls_v3/study.py report
```

The default study runs the coverage control and full cold start on `bp_fe`, each with a budget of 12 new candidates. Each starts from the unmodified design. The driver records the input hashes, image ID, build hash, configuration and source revision.

## Files and options

- The default checkpoint directory is `.contest/mls_v3/course/`. For a separate study, pass the same new `--work PATH` to each command. Keep the checkout and checkpoint at their original paths when resuming.
- `study.json` records progress. The `cases/` directory contains the search states and proposal rankings. The report command writes `report.md` and `report.json` in the checkpoint directory. Final ODBs and guides go under `output/<case>/`. Official measurements go under `reports/<case>/`.
- Add `--transfer` to **prepare** to schedule the other seven designs with 12 candidates each. This requires the entire input bundle.
- Add `--warm` to **prepare** only with the original archived v2 experiments. This adds a 40-candidate run after the cold start. The three manifests listed in [study.py](study.py) under `ARCHIVES`, their referenced submissions, timing files and official reports must be available at their recorded paths. The published measurements alone cannot reconstruct those inputs.

## Implementation

| File | Role |
|---|---|
| [timing.py](timing.py) and [timing_feedback.tcl](timing_feedback.tcl) | Replay post-route timing in the original Liberty order |
| [proposals.py](proposals.py) | Rank nets, split branches and select HBT pairs |
| [engine.py](engine.py) | Schedule batches, select beam states and repeat final measurements |
| [oracle.py](oracle.py) | Run the fixed evaluator and verify cached measurements |
| [legacy.py](legacy.py) | Connect the earlier planners to v3 and define search settings |
| [study.py](study.py), [runtime.py](runtime.py) and [reporting.py](reporting.py) | Run experiments, recover checkpoints and summarize results |
