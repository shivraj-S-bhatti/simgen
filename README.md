# SimGen

Genesis-based simulation for a Franka arm: three tasks (reach, pick_place, push) and optional video recording.

## Quick start

```bash
pip install torch  # then
pip install -r requirements.txt
python tutorial/01_hello_genesis.py
```

Python 3.10–3.12. Viewer opens in a separate window (Cmd+Tab if hidden).

## Tasks

| Task | What it does |
|------|----------------|
| **reach** | EE to target on a high box (OMPL motion planning if `pip install ompl`) |
| **pick_place** | Pick box from zone A, place in zone B |
| **push** | Push block toward target (closed gripper, trajectory) |

```bash
python scripts/run_task.py reach [--headless]
python scripts/run_task.py pick_place [--headless]
python scripts/run_task.py push [--headless]
```

Config: `scripts/tasks/config.py`.

### Clips (recorded from sim)

<video src="data/videos/reach/reach_000.mp4" controls width="480"></video>  
*Reach*

<video src="data/videos/pick_place/pick_place_000.mp4" controls width="480"></video>  
*Pick-place*

<video src="data/videos/push/push_000.mp4" controls width="480"></video>  
*Push*

## Recording videos

```bash
python scripts/run_task.py reach --record [--record-dir data/videos] [--runs 10]
```

`--record` writes MP4s to `{record-dir}/{task_name}/{task_name}_{run_id:03d}.mp4`. Use `--headless` for batch runs.

## Layout

- `scripts/run_task.py` — CLI: reach | pick_place | push
- `scripts/tasks/` — config, scene build, task logic
- `tutorial/` — Genesis intro scripts
- `data/videos/` — recorded MP4s (committed sample clips)

Docs: https://genesis-world.readthedocs.io/
