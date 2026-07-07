# Performance Test Instructions — Flappy Kiro

## Performance Requirements (from NFR-01, NFR-02)

| Metric | Target |
|---|---|
| Frame rate | Stable 60 FPS |
| Update + draw cycle | ≤ 16.7 ms per frame |
| Startup to Start screen | < 3 seconds |
| Memory growth over time | No unbounded growth (wall list bounded) |

---

## Manual Frame Rate Verification

Add a temporary FPS display to `game.py` during testing (remove before release):

```python
# In Game._draw(), temporarily add:
fps_text = pygame.font.SysFont(None, 24).render(
    f"FPS: {self._clock.get_fps():.0f}", True, (255, 255, 0)
)
self._screen.blit(fps_text, (5, 5))
```

Run the game and observe the FPS counter in the top-left corner.

**Expected**: FPS ≥ 58 consistently during gameplay (minor variance is acceptable).

---

## Automated Frame Timing Test

Run a headless simulation to measure update cycle time over 600 frames (10 seconds at 60 FPS):

```python
# performance_check.py (run manually, not part of test suite)
import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import time
import pygame
pygame.init()

from ghost import Ghost
from wall_manager import WallManager
from difficulty_manager import DifficultyManager
from score_manager import ScoreManager
import config

ghost = Ghost(config.GHOST_START_X, config.GHOST_START_Y)
wm = WallManager()
dm = DifficultyManager()
sm = ScoreManager()

dt = 1.0 / 60.0
frame_times = []

for _ in range(600):
    t0 = time.perf_counter()
    ghost.update(dt)
    wm.update(dt, dm.speed, dm.gap_size)
    points = wm.get_newly_passed(ghost.x)
    if points:
        sm.add_points(points)
    dm.update(sm.score)
    t1 = time.perf_counter()
    frame_times.append((t1 - t0) * 1000)

avg_ms = sum(frame_times) / len(frame_times)
max_ms = max(frame_times)
print(f"Average update time: {avg_ms:.3f} ms (target: <10 ms)")
print(f"Max update time:     {max_ms:.3f} ms (budget: <16.7 ms)")
print(f"Result: {'PASS' if max_ms < 16.7 else 'FAIL'}")

pygame.quit()
```

Run with:

```powershell
python performance_check.py
```

**Expected output**:
```
Average update time: X.XXX ms (target: <10 ms)
Max update time:     X.XXX ms (budget: <16.7 ms)
Result: PASS
```

---

## Memory Boundedness Verification

The wall list is bounded by design (walls are culled once off-screen). Verify over a long session:

```python
# In performance_check.py, add after the loop:
import sys
print(f"Active walls at end: {len(wm._walls)}  (expected: 2-4)")
```

**Expected**: 2–4 active walls at any time, regardless of session length.

---

## No Load / Stress Testing Required

Flappy Kiro is a local desktop application with a single user, no network, and no concurrency. Traditional load/stress testing (multiple concurrent users, request throughput) is not applicable.
