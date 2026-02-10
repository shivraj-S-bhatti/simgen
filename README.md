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

![Reach](data/videos/reach/reach_000.gif)  
*Reach* — [Full clip (MP4)](data/videos/reach/reach_000.mp4)

![Pick-place](data/videos/pick_place/pick_place_000.gif)  
*Pick-place* — [Full clip (MP4)](data/videos/pick_place/pick_place_000.mp4)

![Push](data/videos/push/push_000.gif)  
*Push* — [Full clip (MP4)](data/videos/push/push_000.mp4)

Regenerating GIFs: run `./scripts/make_gifs.sh` from the repo root (requires ffmpeg).

## Recording videos

```bash
python scripts/run_task.py reach --record [--record-dir data/videos] [--runs 10]
```

`--record` writes MP4s to `{record-dir}/{task_name}/{task_name}_{run_id:03d}.mp4`. Use `--headless` for batch runs.

## Layout

- `scripts/run_task.py` — CLI: reach | pick_place | push
- `scripts/tasks/` — config, scene build, task logic
- `tutorial/` — Genesis intro scripts
- `data/videos/` — recorded MP4s and GIFs (committed sample clips)
- `scripts/make_gifs.sh` — convert task MP4s to GIFs for README

Docs: https://genesis-world.readthedocs.io/
