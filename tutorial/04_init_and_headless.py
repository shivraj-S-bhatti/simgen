"""
04 – Init options and headless run
====================================
Shows gs.init() options and running without a viewer (e.g. for scripts/batch).
Run: python tutorial/04_init_and_headless.py
"""
import genesis as gs

# Full init example (customize as needed)
gs.init(
    seed=None,
    precision="32",
    debug=False,
    eps=1e-12,
    logging_level=None,  # or 'warning' to reduce log noise
    backend=gs.cpu,     # or gs.gpu, gs.cuda, gs.metal
    theme="dark",       # or 'light', 'dumb'
    logger_verbose_time=False,
)

# Headless scene: no viewer window (e.g. for data generation, training)
scene = gs.Scene(show_viewer=False)

scene.add_entity(gs.morphs.Plane())
scene.add_entity(gs.morphs.Box(pos=(0, 0, 0.5), size=(0.2, 0.2, 0.2)))
scene.build()

# Run simulation without opening a window
for i in range(500):
    scene.step()

print("Headless run finished.")
