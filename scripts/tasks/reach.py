"""
Task 1: Reach — move end-effector to a target 3D position (sphere on high box).
Uses OMPL motion planning in Cartesian space when available; otherwise a safe waypoint sequence.
"""
import os

from . import config
from .base import build_scene, reach_box_aabb, point_in_aabb

# Optional: OMPL for collision-free path
try:
    from ompl import base as ob
    from ompl import geometric as og
    _OMPL_AVAILABLE = True
except ImportError:
    _OMPL_AVAILABLE = False

# Nominal home position for start (used when OMPL runs or as first waypoint in fallback)
REACH_HOME = (0.35, 0.0, 0.28)

# Workspace bounds for OMPL (conservative Franka reach)
WORKSPACE_BOUNDS = {
    "x": (0.25, 0.65),
    "y": (-0.35, 0.45),
    "z": (0.05, 0.55),
}


def _is_state_valid(aabb_min, aabb_max, state):
    """OMPL state validity: (x,y,z) not inside reach box AABB and above table."""
    x, y, z = state[0], state[1], state[2]
    if z < 0.05:
        return False
    if point_in_aabb((x, y, z), aabb_min, aabb_max):
        return False
    return True


def _plan_reach_ompl(start_xyz, goal_xyz, aabb_min, aabb_max, timeout=2.0):
    """Plan a collision-free path from start_xyz to goal_xyz. Returns list of (x,y,z) or None."""
    space = ob.RealVectorStateSpace(3)
    bounds = ob.RealVectorBounds(3)
    bounds.setLow(0, WORKSPACE_BOUNDS["x"][0])
    bounds.setHigh(0, WORKSPACE_BOUNDS["x"][1])
    bounds.setLow(1, WORKSPACE_BOUNDS["y"][0])
    bounds.setHigh(1, WORKSPACE_BOUNDS["y"][1])
    bounds.setLow(2, WORKSPACE_BOUNDS["z"][0])
    bounds.setHigh(2, WORKSPACE_BOUNDS["z"][1])
    space.setBounds(bounds)

    def is_valid(state):
        return _is_state_valid(aabb_min, aabb_max, state)

    ss = og.SimpleSetup(space)
    ss.setStateValidityChecker(ob.StateValidityCheckerFn(is_valid))

    start = ob.State(space)
    start()[0], start()[1], start()[2] = start_xyz[0], start_xyz[1], start_xyz[2]
    goal = ob.State(space)
    goal()[0], goal()[1], goal()[2] = goal_xyz[0], goal_xyz[1], goal_xyz[2]
    ss.setStartAndGoalStates(start, goal)

    planner = og.RRTConnect(ss.getSpaceInformation())
    ss.setPlanner(planner)

    if not ss.solve(timeout):
        return None
    path = ss.getSolutionPath()
    waypoints = []
    for i in range(path.getStateCount()):
        s = path.getState(i)
        # Python bindings: use () to get internal state reference for indexing
        r = s() if callable(s) else s
        waypoints.append((float(r[0]), float(r[1]), float(r[2])))
    return waypoints


def _run_reach_with_ompl(ctx, target, show_viewer):
    """Run OMPL path or fallback. Returns number of steps used."""
    aabb_min, aabb_max = reach_box_aabb()
    start_xyz = REACH_HOME
    ctx.arm_to(start_xyz, gripper_open=True)
    ctx.run_steps(50, "home")

    waypoints = _plan_reach_ompl(start_xyz, target, aabb_min, aabb_max)
    if waypoints:
        ctx.arm_to_waypoints(waypoints, steps_between=35, gripper_open=True)
        ctx.run_steps(80, "at target")
        return 50 + (len(waypoints) - 1) * 35 + 80
    # Planner failed: use fallback waypoint sequence
    return _run_reach_fallback(ctx, target, show_viewer)


FALLBACK_STEPS = 60 + 80 + 100  # 240


def _run_reach_fallback(ctx, target, show_viewer):
    """Safe waypoint sequence: above box then down to target (avoids driving through box). Returns steps used."""
    tx, ty, tz = target
    above = (tx, ty, tz + 0.08)
    ctx.arm_to(REACH_HOME, gripper_open=True)
    ctx.run_steps(60, "home")
    ctx.arm_to(above, gripper_open=True)
    ctx.run_steps(80, "above target")
    ctx.arm_to(target, gripper_open=True)
    ctx.run_steps(100, "reach")
    return FALLBACK_STEPS


def run(
    show_viewer=True,
    steps=500,
    record_video=False,
    record_dir=None,
    run_id=0,
    task_name="reach",
    record_res=None,
    record_fps=30,
):
    target = config.REACH_TARGET_POS
    ctx = build_scene(
        show_viewer,
        include_box=False,
        include_zone_markers=False,
        reach_target_pos=target,
        include_reach_box=True,
        record_video=record_video,
        record_res=record_res,
        record_fps=record_fps,
    )
    if record_video:
        ctx.start_recording()
    if show_viewer:
        print("Viewer window opened (separate from terminal). Use Cmd+Tab if you don't see it.")
    print("Task: reach — move EE to target (the sphere).")

    if _OMPL_AVAILABLE:
        print("Using OMPL motion planning.")
        steps_used = _run_reach_with_ompl(ctx, target, show_viewer)
    else:
        print("OMPL not installed; using waypoint sequence (pip install ompl for motion planning).")
        steps_used = _run_reach_fallback(ctx, target, show_viewer)

    remaining = max(0, steps - steps_used)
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
    p.add_argument("--steps", type=int, default=500)
    args = p.parse_args()
    run(show_viewer=not args.headless, steps=args.steps)
