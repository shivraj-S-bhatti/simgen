"""
01 – Hello Genesis
==================
Minimal run: init Genesis, create a scene with a floor and a box, step the sim.
Run: python tutorial/01_hello_genesis.py
"""
import genesis as gs

# 1. Initialize Genesis (required first). Use gs.cpu or gs.gpu / gs.cuda / gs.metal
# logging_level='warning' reduces FPS spam in the terminal
gs.init(backend=gs.cpu, logging_level="warning")

# 2. Create a scene. show_viewer=True opens an interactive window
scene = gs.Scene(show_viewer=True)

# 3. Add entities: a floor (plane) and a box above it
scene.add_entity(gs.morphs.Plane())
scene.add_entity(gs.morphs.Box(pos=(0, 0, 0.5), size=(0.2, 0.2, 0.2)))

# 4. Build the scene (required before stepping)
scene.build()

# 5. Run the simulation loop
# The viewer is a separate desktop window — it may open behind other windows; use Cmd+Tab or check the Dock.
print("Viewer window opened (separate from terminal). Look for it behind other windows or use Cmd+Tab.")
for i in range(1000):
    scene.step()
