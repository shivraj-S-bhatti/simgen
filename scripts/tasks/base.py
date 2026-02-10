"""
Shared scene build, PD setup, and arm helpers for the 3 tasks.
"""
import os

import numpy as np

import genesis as gs

from . import config


def reach_box_aabb():
    """Return (min_xyz, max_xyz) AABB of the reach box in world frame (center + half-extents)."""
    cx, cy, cz = config.REACH_BOX_POS
    hx, hy, hz = 0.5 * config.REACH_BOX_SIZE[0], 0.5 * config.REACH_BOX_SIZE[1], 0.5 * config.REACH_BOX_SIZE[2]
    return (cx - hx, cy - hy, cz - hz), (cx + hx, cy + hy, cz + hz)


def point_in_aabb(point, aabb_min, aabb_max):
    """Return True if point (x,y,z) is inside the AABB (inclusive)."""
    x, y, z = point
    return (
        aabb_min[0] <= x <= aabb_max[0]
        and aabb_min[1] <= y <= aabb_max[1]
        and aabb_min[2] <= z <= aabb_max[2]
    )


def get_mjcf_path():
    path = "xml/franka_emika_panda/panda.xml"
    if not os.path.isabs(path):
        pkg = os.path.dirname(gs.__file__)
        fallback = os.path.join(pkg, "assets", "xml", "franka_emika_panda", "panda.xml")
        if os.path.isfile(fallback):
            return fallback
    return path


class ArmContext:
    """Holds scene, robot, and helpers (run_steps, arm_to)."""

    def __init__(self, scene, franka, box=None, record_camera=None, record_fps=30):
        self.scene = scene
        self.franka = franka
        self.box = box
        self.record_camera = record_camera
        self.record_fps = record_fps
        self.quat_down = np.array([0.0, 1.0, 0.0, 0.0], dtype=gs.np_float)
        self.q_gripper_open = np.array([0.04, 0.04], dtype=gs.np_float)
        self.q_gripper_closed = np.array([0.0, 0.0], dtype=gs.np_float)
        jnt_names = [
            "joint1", "joint2", "joint3", "joint4", "joint5", "joint6", "joint7",
            "finger_joint1", "finger_joint2",
        ]
        self.dofs_idx = [franka.get_joint(n).dof_idx_local for n in jnt_names]
        self.dofs_idx_arm = self.dofs_idx[:7]
        self.end_effector = franka.get_link("hand")
        kp = np.array([4500, 4500, 3500, 3500, 2000, 2000, 2000, 100, 100], dtype=gs.np_float)
        kv = np.array([450, 450, 350, 350, 200, 200, 200, 10, 10], dtype=gs.np_float)
        franka.set_dofs_kp(kp, dofs_idx_local=self.dofs_idx)
        franka.set_dofs_kv(kv, dofs_idx_local=self.dofs_idx)

    def run_steps(self, n, msg=""):
        for _ in range(n):
            self.scene.step()
            if self.scene.visualizer is not None:
                self.scene.visualizer.update()
            if self.record_camera is not None:
                self.record_camera.render(rgb=True)
        if msg:
            print(f"  {msg}")

    def start_recording(self):
        """Start capturing frames (no-op if no record camera)."""
        if self.record_camera is not None:
            self.record_camera.start_recording()

    def stop_recording(self, save_to_filename):
        """Save captured frames to MP4 (no-op if no record camera)."""
        if self.record_camera is not None:
            self.record_camera.stop_recording(save_to_filename=save_to_filename, fps=self.record_fps)

    def arm_to(self, pos_xyz, gripper_open=True):
        q = self.franka.inverse_kinematics(
            link=self.end_effector, pos=np.asarray(pos_xyz, dtype=gs.np_float), quat=self.quat_down
        )
        self.franka.control_dofs_position(q[:7], dofs_idx_local=self.dofs_idx_arm)
        g = self.q_gripper_open if gripper_open else self.q_gripper_closed
        self.franka.control_dofs_position(g, dofs_idx_local=self.dofs_idx[7:9])

    def get_ee_pos(self):
        """Current end-effector position in world frame (for closed-loop control)."""
        return np.asarray(self.end_effector.get_pos(), dtype=float)

    def arm_to_waypoints(self, waypoints, steps_between=40, gripper_open=True):
        """Execute a sequence of Cartesian waypoints (x,y,z) with arm_to + run_steps."""
        for i, pos in enumerate(waypoints):
            self.arm_to(tuple(pos), gripper_open=gripper_open)
            self.run_steps(steps_between, f"waypoint {i + 1}/{len(waypoints)}" if waypoints else None)


# Viewer/capture camera: on the (1, 1, 1) vector looking at the origin
CAMERA_DISTANCE = 1.4  # distance from origin along (1,1,1); smaller = closer to arm
VIEWER_CAMERA_POS = (CAMERA_DISTANCE, CAMERA_DISTANCE, CAMERA_DISTANCE)
VIEWER_CAMERA_LOOKAT = (0.0, 0.0, 0.0)
VIEWER_CAMERA_UP = (0.0, 0.0, 1.0)


def build_scene(
    show_viewer,
    include_box=False,
    include_zone_markers=False,
    box_pos=None,
    reach_target_pos=None,
    include_reach_box=False,
    record_video=False,
    record_res=None,
    record_fps=30,
):
    """
    Build scene: plane, optional zone markers, Franka, optional box, optional reach-target object.
    box_pos: for pick_place (ZONE_A) or push (PUSH_BLOCK_START). If include_box and box_pos is None, use ZONE_A_CENTER.
    reach_target_pos: if set, add a small sphere at that position (for reach task).
    include_reach_box: if True, add the high box under the reach target (arm must reach overhead).
    record_video: if True, add a camera and capture frames in run_steps for later save to MP4.
    record_res: (width, height) for recording camera; default from config.
    record_fps: fps for output video.
    Returns ArmContext (with .scene, .franka, .box or None, .record_camera, .record_fps).
    """
    if record_res is None:
        record_res = config.RECORD_DEFAULT_RES
    gs.init(backend=gs.cpu, logging_level="warning")
    scene = gs.Scene(
        show_viewer=show_viewer,
        viewer_options=gs.options.ViewerOptions(
            camera_pos=VIEWER_CAMERA_POS,
            camera_lookat=VIEWER_CAMERA_LOOKAT,
        ),
        vis_options=gs.options.VisOptions(show_world_frame=True),
    )
    scene.add_entity(gs.morphs.Plane())

    if include_zone_markers:
        scene.add_entity(gs.morphs.Box(
            pos=(config.ZONE_A_CENTER[0], config.ZONE_A_CENTER[1], config.ZONE_THICK / 2),
            size=(config.ZONE_HALF * 2, config.ZONE_HALF * 2, config.ZONE_THICK),
        ))
        scene.add_entity(gs.morphs.Box(
            pos=(config.ZONE_B_CENTER[0], config.ZONE_B_CENTER[1], config.ZONE_THICK / 2),
            size=(config.ZONE_HALF * 2, config.ZONE_HALF * 2, config.ZONE_THICK),
        ))

    franka = scene.add_entity(gs.morphs.MJCF(file=get_mjcf_path()))
    box = None
    if include_box:
        pos = box_pos if box_pos is not None else config.ZONE_A_CENTER
        box = scene.add_entity(gs.morphs.Box(pos=pos, size=config.BOX_SIZE))

    if include_reach_box:
        scene.add_entity(gs.morphs.Box(
            pos=config.REACH_BOX_POS,
            size=config.REACH_BOX_SIZE,
            fixed=True,
        ))
    if reach_target_pos is not None:
        scene.add_entity(gs.morphs.Sphere(pos=reach_target_pos, radius=0.03))

    record_camera = None
    if record_video:
        record_camera = scene.add_camera(
            res=record_res,
            pos=VIEWER_CAMERA_POS,
            lookat=VIEWER_CAMERA_LOOKAT,
            up=VIEWER_CAMERA_UP,
            model="pinhole",
            fov=30,
            GUI=False,
            debug=True,
        )

    scene.build()
    return ArmContext(scene, franka, box, record_camera=record_camera, record_fps=record_fps)
