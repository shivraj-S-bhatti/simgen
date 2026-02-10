# Genesis tutorial scripts

Run from the **project root** (`simgen/`):

```bash
python tutorial/01_hello_genesis.py
python tutorial/02_scene_and_entities.py
python tutorial/03_visualization.py
```

## Order

1. **01_hello_genesis.py** – Init, scene, plane, box, build, step. Minimal runnable example.
2. **02_scene_and_entities.py** – Viewer options, camera, world frame, Box/Sphere/Cylinder.
3. **03_visualization.py** – Same pattern with `scene.visualizer.update()` in the loop.

## Concepts

- **`gs.init(backend=...)`** – Must be called first. Use `gs.cpu`, `gs.gpu`, `gs.cuda`, or `gs.metal`.
- **Scene** – Holds entities and the simulator. Create with `gs.Scene(show_viewer=True)` for a window.
- **Entities** – Add with `scene.add_entity(gs.morphs.Plane())`, `gs.morphs.Box(...)`, `gs.morphs.Sphere(...)`, etc.
- **`scene.build()`** – Call once after adding entities, before any `scene.step()`.
- **Loop** – `scene.step()` advances physics; `scene.visualizer.update()` refreshes the viewer.

## Next steps

- Load robot URDF/MJCF: `gs.morphs.MJCF(file='path/to/model.xml')` or similar morphs.
- Control: apply forces/torques or use actuators (see Genesis docs “Control Your Robot”).
- Parallel sims: `gs.ParallelScene` for many environments.
- Cameras & rendering: add cameras to the scene and use the BatchRenderer for images.
- Docs: https://genesis-world.readthedocs.io/
