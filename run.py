import argparse
import json
import os
import subprocess
import sys

from bootstrap import REPO, ensure_env, require_tools, result_directory
from cl_adapter import (
    WEIGHTS_PATH_ENV, add_continual_learning_argument, load_key, read_env,
    resolve_continual_learning, run_weights, validate_workers,
)


def main():
    settings = read_env(REPO)
    parser = argparse.ArgumentParser(description="Terminal-Bench 4.1 with Vision")
    parser.add_argument("--workers", type=int, default=settings.get("BENCH_WORKERS") or "1")
    parser.add_argument("--task", action="append", help="Exact task ID. Repeat to select several tasks.")
    parser.add_argument("--plan", action="store_true", help="Show the selected task list without inference")
    add_continual_learning_argument(parser)
    args = parser.parse_args()
    try:
        continual_learning = resolve_continual_learning(args.continual_learning, settings)
    except ValueError as error:
        parser.error(str(error))
    validate_workers(parser, args.workers, continual_learning)
    known = set((REPO / "tasks.txt").read_text().splitlines())
    if args.task and not set(args.task) <= known:
        parser.error("Unknown Terminal-Bench task")
    if not continual_learning and args.task and len(set(args.task)) != len(args.task):
        parser.error("Revisiting a task requires --continual-learning")
    if len(known) != 66:
        raise RuntimeError("Expected the 66-task Terminal-Bench release")
    selected = args.task or sorted(known)
    if args.plan:
        print(json.dumps({
            "dataset": "terminal-bench/terminal-bench@4.1.0", "harness": "Harbor + Vision",
            "workers": args.workers, "continual_learning": continual_learning, "task_count": len(selected), "tasks": selected,
        }, indent=2))
        return 0
    ensure_env()
    load_key(REPO)
    require_tools("uvx", "docker")
    if subprocess.run(["docker", "info"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
        raise RuntimeError("Start the Docker engine and check that docker info succeeds")
    output = result_directory(
        benchmark="Terminal-Bench", harness="Harbor + Vision",
        release="terminal-bench/terminal-bench@4.1.0", tasks=selected, workers=args.workers, continual_learning=continual_learning,
        harbor_version="0.26.0",
    )
    command = [
        "uvx", "--from", "harbor==0.26.0", "harbor", "run",
        "--dataset", "terminal-bench/terminal-bench@4.1.0", "--agent", "agent:VisionAgent",
        "--model", "vision-large", "--n-concurrent", str(args.workers),
    ]
    env = os.environ | {
        "PYTHONPATH": str(REPO),
        "VISION_CONTINUAL_LEARNING": "on" if continual_learning else "off",
    }
    env.pop(WEIGHTS_PATH_ENV, None)

    def run_job(task_ids, jobs_dir):
        flags = ["--jobs-dir", str(jobs_dir)]
        for task in task_ids:
            flags.extend(["--include-task-name", task])
        return subprocess.run([*command, *flags], cwd=REPO, env=env).returncode

    if not continual_learning:
        return run_job(args.task or [], output)
    with run_weights(continual_learning) as weights_path:
        env[WEIGHTS_PATH_ENV] = str(weights_path)
        for index, task in enumerate(selected, 1):
            status = run_job([task], output / "attempts" / f"{index:03d}")
            if status:
                return status
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        print(f"Benchmark startup or run failed: {error}", file=sys.stderr)
        raise SystemExit(1)
