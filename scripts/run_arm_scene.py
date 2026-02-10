"""
Run a Genesis scene with a Franka arm + plane + one box.

Pick-place is zone-based: box starts in the RED zone (pick), robot grasps it with
the gripper (finger closure + contact/friction, no weld), and places it in the
GREEN zone. Coordinates come from zone definitions, not hardcoded trial-and-error.

Usage:
  python scripts/run_arm_scene.py              # with viewer (default 1000 steps)
  python scripts/run_arm_scene.py --headless --steps 500
"""
import argparse
import os
import sys

import numpy as np

# Run from project root so paths and imports work
if __name__ == "__main__":
    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(repo_root)
    if repo_root not in sys.path:
        sys.path.insert(0, repo_root)

import genesis as gs

# Zone definitions: pick (red) and place (green). No trial-and-error — change these to move regions.
# Format: (x, y, z_table) for center of zone; box sits on table so box_center_z = z_table + half_height.
ZONE_A_CENTER = (0.5, 0.0, 0.08)   # red zone (pick)
ZONE_B_CENTER = (0.35, 0.22, 0.08) # green zone (place)
BOX_SIZE = (0.06, 0.06, 0.06)
# Approach strategy: avoid knocking the box by staying above it and lowering straight down.
SAFE_HEIGHT = 0.28         # move here first (well above box)
HIGH_PRE_GRASP_Z = 0.20    # then above box, no lateral motion at low z
LIFT_Z = 0.26
PLACE_HEIGHT = 0.20
# Grasp at this z (hand center): slightly above box center so fingers close around middle
GRASP_Z_OFFSET_ABOVE_BOX_CENTER = 0.02   # box_center_z + this


def main():
    parser = argparse.ArgumentParser(description="Run Genesis arm + objects scene.")
    parser.add_argument("--headless", action="store_true", help="No viewer window")
    parser.add_argument("--steps", type=int, default=None, help="Simulation steps (default: 500 headless, 1000 with viewer)")
    args = parser.parse_args()

    steps = args.steps if args.steps is not None else (500 if args.headless else 1000)
    show_viewer = not args.headless

    gs.init(backend=gs.cpu, logging_level="warning")

    scene = gs.Scene(
        show_viewer=show_viewer,
        viewer_options=gs.options.ViewerOptions(
            camera_pos=(0, -2.5, 2.0),
            camera_lookat=(0.0, 0.0, 0.4),
        ),
        vis_options=gs.options.VisOptions(show_world_frame=True),
    )

    # Floor
    scene.add_entity(gs.morphs.Plane())

    # Zone markers: thin floor patches for zone A (pick) and zone B (place)
    zone_half = 0.08
    zone_thick = 0.002
    scene.add_entity(gs.morphs.Box(
        pos=(ZONE_A_CENTER[0], ZONE_A_CENTER[1], zone_thick / 2),
        size=(zone_half * 2, zone_half * 2, zone_thick),
    ))
    scene.add_entity(gs.morphs.Box(
        pos=(ZONE_B_CENTER[0], ZONE_B_CENTER[1], zone_thick / 2),
        size=(zone_half * 2, zone_half * 2, zone_thick),
    ))

    # Franka
    mjcf_path = "xml/franka_emika_panda/panda.xml"
    if not os.path.isabs(mjcf_path):
        pkg = os.path.dirname(gs.__file__)
        fallback = os.path.join(pkg, "assets", "xml", "franka_emika_panda", "panda.xml")
        if os.path.isfile(fallback):
            mjcf_path = fallback
    franka = scene.add_entity(gs.morphs.MJCF(file=mjcf_path))

    # Box starts in zone A (red zone)
    box = scene.add_entity(gs.morphs.Box(pos=ZONE_A_CENTER, size=BOX_SIZE))

    scene.build()

    # PD control so the arm doesn't collapse
    jnt_names = [
        "joint1", "joint2", "joint3", "joint4", "joint5", "joint6", "joint7",
        "finger_joint1", "finger_joint2",
    ]
    dofs_idx = [franka.get_joint(n).dof_idx_local for n in jnt_names]
    dofs_idx_arm = dofs_idx[:7]
    kp = np.array([4500, 4500, 3500, 3500, 2000, 2000, 2000, 100, 100], dtype=gs.np_float)
    kv = np.array([450, 450, 350, 350, 200, 200, 200, 10, 10], dtype=gs.np_float)
    franka.set_dofs_kp(kp, dofs_idx_local=dofs_idx)
    franka.set_dofs_kv(kv, dofs_idx_local=dofs_idx)
    q_gripper_open = np.array([0.04, 0.04], dtype=gs.np_float)
    q_gripper_closed = np.array([0.0, 0.0], dtype=gs.np_float)  # grasp via contact/friction
    quat_down = np.array([0.0, 1.0, 0.0, 0.0])
    end_effector = franka.get_link("hand")
    ax, ay, az = ZONE_A_CENTER
    bx, by, bz = ZONE_B_CENTER
    box_center_z = az
    grasp_z = box_center_z + GRASP_Z_OFFSET_ABOVE_BOX_CENTER  # hand just above box center for wrap

    def run_steps(n, msg=""):
        for _ in range(n):
            scene.step()
            if scene.visualizer is not None:
                scene.visualizer.update()
        if msg:
            print(f"  {msg}")

    def arm_to(pos_xyz, gripper_open=True):
        q = franka.inverse_kinematics(link=end_effector, pos=pos_xyz, quat=quat_down)
        franka.control_dofs_position(q[:7], dofs_idx_local=dofs_idx_arm)
        g = q_gripper_open if gripper_open else q_gripper_closed
        franka.control_dofs_position(g, dofs_idx_local=dofs_idx[7:9])

    if show_viewer:
        print("Viewer window opened (separate from terminal). Use Cmd+Tab if you don't see it.")
    print("Running pick-place: zone A -> zone B (approach from above to avoid knocking box).")

    # 1) Safe home: high above zone A so we never sweep through the box
    arm_to(np.array([ax, ay, SAFE_HEIGHT]), gripper_open=True)
    run_steps(100, "safe home (high)")
    # 2) High pre-grasp: directly above box center, no lateral motion at low z
    arm_to(np.array([ax, ay, HIGH_PRE_GRASP_Z]), gripper_open=True)
    run_steps(100, "above box")
    # 3) Lower straight down in stages (only z changes — never swing into box)
    arm_to(np.array([ax, ay, 0.14]), gripper_open=True)
    run_steps(80, "lower stage 1")
    arm_to(np.array([ax, ay, 0.11]), gripper_open=True)
    run_steps(80, "lower stage 2")
    arm_to(np.array([ax, ay, grasp_z]), gripper_open=True)
    run_steps(100, "lower to grasp height")
    # 4) Close gripper (friction grasp)
    arm_to(np.array([ax, ay, grasp_z]), gripper_open=False)
    run_steps(80, "close gripper")
    # 5) Lift
    arm_to(np.array([ax, ay, LIFT_Z]), gripper_open=False)
    run_steps(100, "lift")
    # 6) Move to above zone B and lower
    arm_to(np.array([bx, by, LIFT_Z]), gripper_open=False)
    run_steps(100, "move to zone B")
    arm_to(np.array([bx, by, PLACE_HEIGHT]), gripper_open=False)
    run_steps(80, "lower to place")
    # 7) Open gripper (release)
    arm_to(np.array([bx, by, PLACE_HEIGHT]), gripper_open=True)
    run_steps(50, "release")
    # 8) Hold
    n_used = 100 + 100 + 80 + 80 + 100 + 80 + 100 + 100 + 80 + 50
    remaining = max(0, steps - n_used)
    if remaining > 0:
        run_steps(remaining, f"hold ({remaining} steps)")

    print("Done.")
    if args.headless:
        print("Headless run finished.")


if __name__ == "__main__":
    main()
