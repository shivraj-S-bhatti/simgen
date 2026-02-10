"""
Task 3: Push — push a block from start toward target zone (closed gripper, straight line).
Uses a trajectory of waypoints along the push direction so the arm actually moves
instead of holding a single distant target; optional closed-loop can use get_ee_pos().
"""
import os

from . import config
from .base import build_scene


# Trajectory: number of waypoints along the push (more = smoother motion)
PUSH_NUM_WAYPOINTS = 24
PUSH_STEPS_PER_SEGMENT = 18


def run(
    show_viewer=True,
    steps=800,
    record_video=False,
    record_dir=None,
    run_id=0,
    task_name="push",
    record_res=None,
    record_fps=30,
):
    ctx = build_scene(
        show_viewer,
        include_box=True,
        include_zone_markers=True,
        box_pos=config.PUSH_BLOCK_START,
        record_video=record_video,
        record_res=record_res,
        record_fps=record_fps,
    )
    if record_video:
        ctx.start_recording()
    sx, sy, sz = config.PUSH_BLOCK_START
    tx, ty, tz = config.PUSH_TARGET_CENTER
    # Push from behind block toward target: unit direction (dx, dy)
    dx = tx - sx
    dy = ty - sy
    dist = (dx * dx + dy * dy) ** 0.5
    if dist < 1e-6:
        dx, dy = 0.1, 0.0
    else:
        dx, dy = dx / dist, dy / dist
    # Start: behind block; end: PUSH_DISTANCE along direction (closed gripper)
    behind = 0.05
    push_start = (sx - behind * dx, sy - behind * dy, config.PUSH_HEIGHT)
    push_end = (sx + config.PUSH_DISTANCE * dx, sy + config.PUSH_DISTANCE * dy, config.PUSH_HEIGHT)

    # Trajectory: interpolate waypoints so the arm follows the line instead of holding one target
    waypoints = []
    for i in range(PUSH_NUM_WAYPOINTS + 1):
        t = i / PUSH_NUM_WAYPOINTS
        waypoints.append((
            push_start[0] + t * (push_end[0] - push_start[0]),
            push_start[1] + t * (push_end[1] - push_start[1]),
            config.PUSH_HEIGHT,
        ))

    if show_viewer:
        print("Viewer window opened (separate from terminal). Use Cmd+Tab if you don't see it.")
    print("Task: push — move block toward target zone (closed gripper, trajectory along line).")

    ctx.arm_to(push_start, gripper_open=False)
    ctx.run_steps(100, "reach behind block")
    # Command each waypoint in sequence so the arm actually moves along the push path
    for i in range(1, len(waypoints)):
        ctx.arm_to(waypoints[i], gripper_open=False)
        ctx.run_steps(PUSH_STEPS_PER_SEGMENT, "push" if i == len(waypoints) - 1 else None)
    n_used = 100 + (len(waypoints) - 1) * PUSH_STEPS_PER_SEGMENT
    remaining = max(0, steps - n_used)
    if remaining > 0:
        ctx.run_steps(remaining, f"hold ({remaining} steps)")
    if record_video and record_dir and task_name:
        os.makedirs(os.path.join(record_dir, task_name), exist_ok=True)
        save_path = os.path.join(record_dir, task_name, f"{task_name}_{run_id:03d}.mp4")
        ctx.stop_recording(save_path)
        print(f"  Saved video: {save_path}")
    print("Done.")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--headless", action="store_true")
    p.add_argument("--steps", type=int, default=600)
    args = p.parse_args()
    run(show_viewer=not args.headless, steps=args.steps)
