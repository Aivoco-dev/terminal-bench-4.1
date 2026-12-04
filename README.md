# Terminal-Bench 4.1
 
**66 public tasks · Harbor 0.26.0 · Vision CLv1 (550B) · optional continual learning**
 
## What we're testing
 
This repo runs Terminal-Bench 4.1 against **Vision CLv1**, AIVOCO's 550-billion-parameter continual learning model.
 
Most models are static: their weights are fixed once training ends, and anything they pick up during a task disappears when the context window closes. Vision CLv1 is built to keep learning after deployment. It updates its weights at inference time, from the live environment it is working in, so what it learns on one step carries into the next.
 
The question this benchmark answers: does a model that learns while it works do better on real terminal tasks than the same model with learning switched off? The runner supports both modes so you can compare them directly.
 
More on the model: [aivoco.com/visionclv1](https://aivoco.com/visionclv1)
 
**Try the continual learning model API:** [lab.vispark.in](https://lab.vispark.in/#vision)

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
