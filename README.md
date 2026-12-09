# Terminal-Bench 4.1

**66 public tasks · Harbor 0.26.0 · Vision Large · optional continual learning**

## Start

1. Install Python 3.9+, uv, and Docker. To run the GPU tasks, use a Linux host with a compatible NVIDIA GPU and container runtime.
2. Set `VISPARK_LAB_API` in this repository’s `.env`. If you cloned the repo, copy `.env.example` to `.env` or open the launcher once to create it.
3. Double-click `Start.command` or run `./start`. The launcher resolves the pinned Harbor version and official 4.1 dataset and starts all 66 tasks.

```sh
./start --plan                 # List the full set without API calls
./start --task music-harmony   # Run one task
./start --no-continual-learning --workers 4
```

Set `BENCH_WORKERS` in `.env` to change default concurrency when continual learning is off. Harbor's official verifier grades each sandbox.

## Continual learning

Set `CONTINUAL_LEARNING=on` or `CONTINUAL_LEARNING=off` in this repo’s `.env` for one-click runs. The default is on. You can override it for a single run:

```sh
./start --continual-learning
./start --no-continual-learning
./start --plan --no-continual-learning
```

With continual learning on, each benchmark run starts with empty weights. Each task starts with a fresh conversation and inherits the latest weights from the run. Tasks run sequentially with `--workers 1`. Repeat `--task` in the order you want, including any task you want to revisit. A revisit inherits the latest weights, including learning from intervening tasks. Weights are discarded when the run ends.

With continual learning off, tasks can run in parallel. `run.json` records the selected mode and task list.

## Results

With continual learning on, each attempt’s harness output is under `results/<run>/attempts/<number>/`, in execution order.

Open `results/<run>/run.json` to see the release, settings, and task IDs. The same directory contains Harbor’s job output. The agent logs contain the per-trial Vision usage and tool trace.

[Official Terminal-Bench instructions](https://www.tbench.ai/run)

## Task instrumentation

The benchmark's own question is kept verbatim in `tasks_pack/`, next to the restatement the harness derives from it
on every attempt, before any work starts. `task_spec.py` loads the pair and fails a run when a task has no
documented restatement; [INSTRUMENTATION.md](INSTRUMENTATION.md) explains the step and why it exists.

```sh
python3 -c "import json, task_spec; print(task_spec.verify([t['id'] for t in json.load(open('tasks_pack/index.json'))['tasks']]))"
```

Each run directory carries `task_pack.json`, and each trial record carries `task_checksum`, so a result can be
traced back to the exact question and restatement behind it.
