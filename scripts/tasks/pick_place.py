"""
Task 2: Pick-place — pick box from zone A, place in zone B (gripper grasp, approach from above).
"""
import os

from . import config
from .base import build_scene


def run(
    show_viewer=True,
    steps=1000,
    record_video=False,
    record_dir=None,
    run_id=0,
    task_name="pick_place",
    record_res=None,
    record_fps=30,
):
    ctx = build_scene(
        show_viewer,
        include_box=True,
        include_zone_markers=True,
        box_pos=config.ZONE_A_CENTER,
        record_video=record_video,
        record_res=record_res,
        record_fps=record_fps,
    )
    if record_video:
        ctx.start_recording()
    ax, ay, az = config.ZONE_A_CENTER
    bx, by, bz = config.ZONE_B_CENTER
    box_top_z = az + config.BOX_SIZE[2] / 2
    # Safe floor: never command below box top; grasp just above box top to avoid overshoot to ground
    grasp_z = box_top_z + config.GRASP_Z_ABOVE_BOX_TOP

    if show_viewer:
        print("Viewer window opened (separate from terminal). Use Cmd+Tab if you don't see it.")
    print("Task: pick-place — zone A -> zone B (approach from above).")

    ctx.arm_to((ax, ay, config.SAFE_HEIGHT), gripper_open=True)
    ctx.run_steps(100, "safe home")
    ctx.arm_to((ax, ay, config.HIGH_PRE_GRASP_Z), gripper_open=True)
    ctx.run_steps(100, "above box")
    # Single lower to safe grasp height (above box top only); no lower waypoints, minimal dwell
    ctx.arm_to((ax, ay, grasp_z), gripper_open=True)
    ctx.run_steps(50, "at grasp")
    ctx.arm_to((ax, ay, grasp_z), gripper_open=False)
    ctx.run_steps(40, "close gripper")
    ctx.arm_to((ax, ay, config.LIFT_Z), gripper_open=False)
    ctx.run_steps(100, "lift")
    ctx.arm_to((bx, by, config.LIFT_Z), gripper_open=False)
    ctx.run_steps(100, "move to zone B")
    ctx.arm_to((bx, by, config.PLACE_HEIGHT), gripper_open=False)
    ctx.run_steps(80, "lower to place")
    ctx.arm_to((bx, by, config.PLACE_HEIGHT), gripper_open=True)
    ctx.run_steps(50, "release")
    n_used = 100 + 100 + 50 + 40 + 100 + 100 + 80 + 50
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
    p.add_argument("--steps", type=int, default=1000)
    args = p.parse_args()
    run(show_viewer=not args.headless, steps=args.steps)
