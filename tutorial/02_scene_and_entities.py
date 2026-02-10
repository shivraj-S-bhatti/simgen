"""
02 – Scene and entities
========================
Conventions: add entities, build once, then step. Optional viewer and camera.
Run: python tutorial/02_scene_and_entities.py
"""
import genesis as gs

gs.init(backend=gs.cpu, logging_level="warning")

# Scene with optional viewer and camera position
scene = gs.Scene(
    show_viewer=True,
    viewer_options=gs.options.ViewerOptions(
        camera_pos=(3, 0, 2),
        camera_lookat=(0, 0, 0.5),
    ),
    vis_options=gs.options.VisOptions(show_world_frame=True),
)

# Floor
scene.add_entity(gs.morphs.Plane())

# Rigid bodies: Box, Sphere (position, scale, etc.)
scene.add_entity(gs.morphs.Box(pos=(0, 0, 0.5), size=(0.3, 0.3, 0.3)))
scene.add_entity(gs.morphs.Sphere(pos=(0.5, 0, 0.3), radius=0.2))
scene.add_entity(gs.morphs.Cylinder(pos=(-0.5, 0, 0.4), radius=0.1, height=0.4))

scene.build()

for i in range(1500):
    scene.step()
    # Update the visualizer each frame so the viewer stays responsive
    if scene.visualizer is not None:
        scene.visualizer.update()
