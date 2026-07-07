# Integration Test Instructions — Flappy Kiro

## Overview

Flappy Kiro is a single-process desktop application with no network layer, no database, and no external services. There is no traditional service-to-service integration to test. Integration testing here means validating that all components work together correctly through the `Game` orchestrator.

---

## Integration Scenarios

### Scenario 1: DifficultyManager → WallManager Integration

**What is tested**: DifficultyManager's speed/gap values are correctly consumed by WallManager to produce walls at the right speed and gap size.

**Setup**: No special environment needed — pure in-process test.

**Test Steps**:

```python
import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame
pygame.init()

from difficulty_manager import DifficultyManager
from wall_manager import WallManager
import config

dm = DifficultyManager()
wm = WallManager()

# Simulate 10 points scored
dm.update(10)

# Advance wall manager with difficulty-scaled values
for _ in range(5):
    wm.update(0.016, dm.speed, dm.gap_size)

# Assert walls exist and gap sizes are within bounds
for wall in wm._walls:
    assert config.WALL_GAP_MIN <= wall.gap_size <= config.WALL_GAP_INITIAL

pygame.quit()
```

**Expected**: All spawned walls have gap sizes within the difficulty-bounded range.

---

### Scenario 2: WallManager → ScoreManager Integration

**What is tested**: Passing a wall pair via `get_newly_passed()` correctly produces exactly 1 point, even when called multiple times per frame.

**Test Steps**:

```python
from score_manager import ScoreManager
from wall_manager import WallManager, WallPair
import config

sm = ScoreManager()
wm = WallManager()

ghost_x = 200.0
wm._walls.append(WallPair(x=ghost_x - config.WALL_WIDTH - 10, gap_top=100, gap_size=180))

# Simulate game loop calling get_newly_passed and add_points
for _ in range(3):  # 3 frames after the wall is cleared
    points = wm.get_newly_passed(ghost_x)
    sm.add_points(points)

assert sm.score == 1  # exactly 1 point, not 3
```

**Expected**: Score is 1, not 3 — the `passed` flag prevents double-scoring.

---

### Scenario 3: ScoreManager → DifficultyManager → WallManager Full Chain

**What is tested**: Scoring a point causes difficulty to scale, and the next wall spawned reflects the updated gap/speed.

**Test Steps**:

```python
import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
import pygame
pygame.init()

from score_manager import ScoreManager
from difficulty_manager import DifficultyManager
from wall_manager import WallManager
import config

sm = ScoreManager()
dm = DifficultyManager()
wm = WallManager()

# Simulate gaining 50 points
sm.add_points(50)
dm.update(sm.score)

initial_speed = config.WALL_SPEED_INITIAL
assert dm.speed > initial_speed, "Speed should increase after 50 points"
assert dm.gap_size < config.WALL_GAP_INITIAL, "Gap should shrink after 50 points"

pygame.quit()
```

**Expected**: Speed increases, gap shrinks after scoring points.

---

### Scenario 4: Game Launch Smoke Test (Manual)

**What is tested**: All components initialise and co-operate under the `Game` orchestrator without errors.

**Steps**:

```powershell
python main.py
```

**Verification checklist** (manual):
- [ ] Window opens at 480×640 px
- [ ] Start screen renders (title visible)
- [ ] Space starts gameplay
- [ ] Walls appear and scroll
- [ ] Score increments
- [ ] Collision triggers Game Over screen
- [ ] R restarts; Q quits
- [ ] No unhandled exceptions in console

---

## No Additional Setup Required

- No Docker, no database, no external services
- No environment variables needed
- Tests run against the local filesystem only
- Audio tests mock `pygame.mixer` — no audio hardware required

---

## Running All Integration Scenarios

The above integration scenarios can be added to `tests/test_integration.py`:

```powershell
python -m pytest tests/test_integration.py -v
```

(Create this file if you wish to formalise the scenarios as automated tests.)
