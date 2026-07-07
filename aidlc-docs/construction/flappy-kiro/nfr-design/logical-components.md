# NFR Design — Logical Components

## Unit: flappy-kiro

---

## Overview

Flappy Kiro requires no external logical infrastructure components (no queues, caches, circuit breakers, load balancers, databases). All NFR concerns are addressed through in-process design patterns.

The logical component additions to the application design are:

---

## Logical Component: GameState Enum

**Module**: `game.py` (or `game_state.py`)  
**NFR Addressed**: Correctness, BR-01, BR-06, BR-13

```python
from enum import Enum, auto

class GameState(Enum):
    START = auto()
    PLAYING = auto()
    GAME_OVER = auto()
```

Used by `Game` to gate all input handling and update calls. Replaces string-based or integer state constants with a typed, exhaustive enum.

---

## Logical Component: Pygame Clock Wrapper

**Location**: Inline within `Game.run()`  
**NFR Addressed**: PERF-01, PERF-02, BR-11

`pygame.time.Clock` is the sole timing authority:

```python
clock = pygame.time.Clock()
dt = clock.tick(FPS) / 1000.0
```

`dt` is passed to every `update(dt)` call. No component performs its own time measurement.

---

## Logical Component: Hypothesis Test Suite

**Location**: `tests/` directory  
**NFR Addressed**: TEST-01 through TEST-06, PBT-03, 07, 08, 09

Structure:

```
tests/
  conftest.py           # shared Hypothesis strategies for domain types
  test_score_manager.py # ScoreManager unit + PBT tests
  test_difficulty_manager.py  # DifficultyManager unit + PBT tests
  test_ghost.py         # Ghost physics unit tests
  test_wall_manager.py  # WallManager spawn/cull/pass-detection tests
  test_audio_manager.py # AudioManager fallback behaviour (mock mixer)
```

All PBT tests import strategies from `conftest.py`. No raw `st.integers()` or `st.floats()` passed directly to domain-typed parameters (PBT-07).

---

## Logical Component: Warning Logger

**Location**: `AudioManager.__init__()`, `Ghost.__init__()`  
**NFR Addressed**: REL-04

Standardised warning pattern used for all asset load failures:

```python
import sys

print(f"WARNING [{__class__.__name__}]: Could not load '{path}': {e}", file=sys.stderr)
```

No separate logging framework required — `sys.stderr` output is sufficient for a desktop game.

---

## Component Interaction Summary (NFR View)

```
Game.run()
  |
  +-- clock.tick(FPS) ──> dt
  |
  +-- _update(dt)
  |     |-- ghost.update(dt)          [PERF: dt-based physics]
  |     |-- wall_manager.update(dt)   [PERF: dt-based scroll]
  |     |-- difficulty_manager.update(score)
  |     |-- _check_collisions()
  |
  +-- _draw()
  |
  +-- GameState enum ──> gates all of the above
  |
  +-- AudioManager ──> enabled flag ──> all play_* calls are no-ops if disabled
  |
  +-- Ghost._sprite ──> None fallback ──> ellipse rendered if sprite missing
```

---

## NFR Compliance Map

| NFR ID | Pattern / Logical Component | Status |
|---|---|---|
| PERF-01 | Pygame Clock fixed-timestep loop | Covered |
| PERF-02 | dt-based update, bounded wall list | Covered |
| PERF-03 | WallManager list cull per frame | Covered |
| PERF-04 | No heavy init — assets load at start | Covered |
| USAB-01..05 | ScreenManager draws all UI | Covered |
| REL-01..05 | Graceful degradation patterns | Covered |
| PORT-01..04 | Python 3.9+, Pygame 2.x, requirements.txt | Covered |
| MAINT-01..05 | Config module, docstrings, separation of concerns | Covered |
| TEST-01..06 | Hypothesis PBT suite, pytest, mock | Covered |
