"""
03 – Visualization and stepping
================================
Same scene loop pattern: build once, then step + visualizer.update() for live view.
Run: python tutorial/03_visualization.py
"""
import genesis as gs

gs.init(backend=gs.cpu)

scene = gs.Scene(
    show_viewer=True,
    viewer_options=gs.options.ViewerOptions(
        camera_pos=(2, 2, 1.5),
        camera_lookat=(0, 0, 0.3),
    ),
    vis_options=gs.options.VisOptions(show_world_frame=True),
)

scene.add_entity(gs.morphs.Plane())
scene.add_entity(gs.morphs.Box(pos=(0, 0, 0.4), size=(0.2, 0.2, 0.2)))
scene.add_entity(gs.morphs.Sphere(pos=(0.3, 0.2, 0.5), radius=0.15))

scene.build()

# Standard loop: step physics, then update the viewer
for i in range(2000):
    scene.step()
    scene.visualizer.update()
