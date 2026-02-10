"""
Shared config for the 3 tasks: reach, pick_place, push.
"""

# Zone and box (pick_place and push)
ZONE_A_CENTER = (0.5, 0.0, 0.08)
ZONE_B_CENTER = (0.35, 0.22, 0.08)
BOX_SIZE = (0.06, 0.06, 0.06)

# Approach (pick_place)
SAFE_HEIGHT = 0.28
HIGH_PRE_GRASP_Z = 0.20
LIFT_Z = 0.26
PLACE_HEIGHT = 0.20
# Never command below box top — avoid arm overshooting to ground
GRASP_Z_ABOVE_BOX_TOP = 0.02  # grasp this much above box top (safe floor)

# Reach task: target on a high box so arm must reach overhead; box placed further for full reach
REACH_BOX_POS = (0.52, 0.26, 0.125)   # center; half-height 0.125 so top at 0.25
REACH_BOX_SIZE = (0.08, 0.08, 0.25)
REACH_TARGET_POS = (0.52, 0.26, 0.27)  # on top of box (above box top)

# Push task: block start and target zone center (push block toward this)
PUSH_BLOCK_START = (0.45, 0.0, 0.08)
PUSH_TARGET_CENTER = (0.35, 0.15, 0.08)
PUSH_HEIGHT = 0.12  # EE z when pushing (above block top)
PUSH_DISTANCE = 0.20  # straight-line push distance (m)

# Zone marker size
ZONE_HALF = 0.08
ZONE_THICK = 0.002

# Video recording (dataset generation)
RECORD_DEFAULT_DIR = "data/videos"
RECORD_DEFAULT_FPS = 30
RECORD_DEFAULT_RES = (1280, 720)
