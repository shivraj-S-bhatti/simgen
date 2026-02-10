"""
Run one of the 3 tasks: reach, pick_place, push.

Usage:
  python scripts/run_task.py reach [--headless] [--steps 500]
  python scripts/run_task.py pick_place [--headless] [--steps 1000]
  python scripts/run_task.py push [--headless] [--steps 600]

Video datasets:
  python scripts/run_task.py reach --record [--record-dir data/videos] [--runs 10]
"""
import argparse
import os
import sys

if __name__ == "__main__":
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(repo_root)
    if repo_root not in sys.path:
        sys.path.insert(0, repo_root)

from scripts.tasks import config as task_config
from scripts.tasks.reach import run as run_reach
from scripts.tasks.pick_place import run as run_pick_place
from scripts.tasks.push import run as run_push


def main():
    parser = argparse.ArgumentParser(description="Run one of 3 tasks: reach, pick_place, push.")
    parser.add_argument("task", choices=["reach", "pick_place", "push"], help="Task to run")
    parser.add_argument("--headless", action="store_true", help="No viewer window")
    parser.add_argument("--steps", type=int, default=None, help="Simulation steps (task default if omitted)")
    parser.add_argument("--record", action="store_true", help="Record video to MP4 (video dataset)")
    parser.add_argument(
        "--record-dir",
        type=str,
        default=None,
        help=f"Directory for recorded videos (default: {task_config.RECORD_DEFAULT_DIR})",
    )
    parser.add_argument("--runs", type=int, default=1, help="Number of runs when recording (default: 1)")
    parser.add_argument(
        "--record-res",
        type=int,
        nargs=2,
        default=None,
        metavar=("W", "H"),
        help="Recording resolution (default: 1280 720)",
    )
    parser.add_argument(
        "--record-fps",
        type=int,
        default=None,
        help=f"Video FPS (default: {task_config.RECORD_DEFAULT_FPS})",
    )
    args = parser.parse_args()

    show_viewer = not args.headless
    steps = args.steps
    record_dir = args.record_dir if args.record_dir is not None else task_config.RECORD_DEFAULT_DIR
    record_res = tuple(args.record_res) if args.record_res is not None else task_config.RECORD_DEFAULT_RES
    record_fps = args.record_fps if args.record_fps is not None else task_config.RECORD_DEFAULT_FPS

    task_name = args.task
    common_kw = dict(
        show_viewer=show_viewer,
        record_video=args.record,
        record_dir=record_dir if args.record else None,
        task_name=task_name,
        record_res=record_res,
        record_fps=record_fps,
    )

    for run_id in range(args.runs):
        if args.record and args.runs > 1:
            print(f"--- Run {run_id + 1}/{args.runs} ---")
        run_kw = {**common_kw, "run_id": run_id}
        if args.task == "reach":
            if steps is None:
                steps = 700 if args.record else 500  # longer run when recording so video completes
            run_reach(steps=steps, **run_kw)
        elif args.task == "pick_place":
            if steps is None:
                steps = 1000
            run_pick_place(steps=steps, **run_kw)
        elif args.task == "push":
            if steps is None:
                steps = 600
            run_push(steps=steps, **run_kw)

    if args.headless:
        print("Headless run finished.")


if __name__ == "__main__":
    main()
