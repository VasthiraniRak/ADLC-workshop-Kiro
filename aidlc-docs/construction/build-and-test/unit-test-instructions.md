# Unit Test Execution Instructions — Flappy Kiro

## Overview

The test suite uses **pytest** as the test runner and **Hypothesis** for property-based tests.
All unit tests run **without a display window** — the test fixtures set `SDL_VIDEODRIVER=dummy`
so Pygame can initialise in headless/CI environments.

---

## Test Modules

| Module | Tests | Coverage Area |
|---|---|---|
| `tests/test_score_manager.py` | 14 example + 5 PBT | Scoring, high score, reset |
| `tests/test_difficulty_manager.py` | 10 example + 4 PBT | Speed/gap bounds, scaling formulas |
| `tests/test_ghost.py` | 13 example + 2 PBT | Physics: gravity, flap, rect |
| `tests/test_wall_manager.py` | 13 example + 2 PBT | Spawn, cull, scroll, pass detection |
| `tests/test_audio_manager.py` | 11 example | Mixer fallback, mock playback calls |
| **Total** | **~57 tests** | All pure-logic components |

**Note**: `ScreenManager` and `Game` are not unit-tested (display-dependent). They are validated via smoke test (see below).

---

## Run All Unit Tests

```powershell
cd D:\aidc-workshop
python -m pytest tests/ -v
```

### Expected Output

```
tests/test_score_manager.py::TestScoreManagerInit::test_initial_score_is_zero PASSED
tests/test_score_manager.py::TestScoreManagerInit::test_initial_high_score_is_zero PASSED
...
tests/test_difficulty_manager.py::TestDifficultyManagerPBT::test_speed_always_within_bounds PASSED
...
============ 57 passed in X.XXs ============
```

---

## Run With Verbose PBT Output

```powershell
python -m pytest tests/ -v --hypothesis-show-statistics
```

This shows the number of examples Hypothesis generated for each property test.

---

## Run a Specific Test Module

```powershell
python -m pytest tests/test_score_manager.py -v
python -m pytest tests/test_difficulty_manager.py -v
python -m pytest tests/test_ghost.py -v
python -m pytest tests/test_wall_manager.py -v
python -m pytest tests/test_audio_manager.py -v
```

---

## Run With Coverage Report (Optional)

Install coverage first: `pip install pytest-cov`

```powershell
python -m pytest tests/ -v --cov=. --cov-report=term-missing
```

---

## Property-Based Test (Hypothesis) Details

Hypothesis runs **200 examples per property test** (configured in `pytest.ini`). On a failing case, it automatically shrinks to the minimal reproducing input and **logs the seed** so the failure can be replayed:

```
Falsifying example: test_speed_always_within_bounds(score=...)
You can reproduce this example by temporarily adding @reproduce_failure('...', b'...') as a decorator
```

To replay a specific failure, add the `@reproduce_failure` decorator shown in the output.

---

## PBT Compliance Checklist (Partial Enforcement)

| Rule | Status | Evidence |
|---|---|---|
| PBT-02 (Round-trip) | N/A | No serialization in project |
| PBT-03 (Invariant) | Compliant | DifficultyManager bounds, ScoreManager monotonicity, Ghost gravity, WallManager pass-count |
| PBT-07 (Generator Quality) | Compliant | Domain strategies in `tests/conftest.py`: `score_strategy`, `dt_strategy`, `gap_size_strategy` |
| PBT-08 (Shrinking + Reproducibility) | Compliant | Hypothesis default shrinking enabled; seed logged automatically on failure |
| PBT-09 (Framework) | Compliant | Hypothesis listed in `requirements.txt`, documented in `tech-stack-decisions.md` |

---

## Smoke Test (Manual — Requires Display)

After unit tests pass, verify the game launches correctly:

```powershell
python main.py
```

**Checklist**:
- [ ] 480×640 window opens, titled "Flappy Kiro"
- [ ] Start screen shows title and "Press SPACE to Start" prompt
- [ ] Space key starts gameplay; Ghosty falls under gravity
- [ ] Space during gameplay makes Ghosty flap upward
- [ ] Walls scroll from right to left
- [ ] Score increments on passing a wall pair
- [ ] Colliding with wall or ground shows Game Over screen
- [ ] R key restarts; Q key quits
- [ ] Score resets on restart; high score persists within session
- [ ] Jump sound plays on flap; game-over sound plays on death
- [ ] If `assets/bgm.ogg` is absent: no crash, game plays silently

---

## Troubleshooting Tests

### `ImportError: No module named 'pytest'`
Install dependencies: `pip install -r requirements.txt`

### `pygame.error: No available video device` in tests
Tests set `SDL_VIDEODRIVER=dummy` via `os.environ` fixture. If you see this, ensure the `autouse` fixture in each test file is applied before `pygame.init()`.

### Hypothesis `HealthCheck.too_slow` warning
Add `@settings(suppress_health_check=[HealthCheck.too_slow])` to slow tests, or increase timeout in `pytest.ini`.
