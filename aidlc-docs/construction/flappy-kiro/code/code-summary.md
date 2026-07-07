# Code Generation Summary — flappy-kiro

## Generated Files

### Application Code (`D:\aidc-workshop\`)

| File | Purpose | FRs Covered |
|---|---|---|
| `main.py` | Entry point — `Game().run()` | FR-01 |
| `config.py` | All tunable constants (physics, speed, gaps, colours, asset paths) | All |
| `game.py` | Game orchestrator, main loop, state machine, collision detection | FR-01, FR-02, FR-05, FR-06, FR-07, FR-08, FR-11 |
| `ghost.py` | Ghosty physics (gravity, flap impulse), sprite rendering with fallback | FR-03 |
| `wall_manager.py` | Wall pair lifecycle: spawn, scroll, cull, pass detection | FR-04, FR-06 |
| `difficulty_manager.py` | Continuous speed/gap scaling from score | FR-09 |
| `score_manager.py` | Current score + session high score (in-memory) | FR-06, FR-07 |
| `audio_manager.py` | SFX + BGM playback with graceful fallback on any failure | FR-10 |
| `screen_manager.py` | Start screen, in-game HUD, Game Over screen | FR-02, FR-08 |
| `requirements.txt` | Pinned dependencies: pygame==2.6.1, pytest==8.3.5, hypothesis==6.135.26 | NFR: PORT-04 |
| `pytest.ini` | Pytest + Hypothesis configuration (max_examples=200) | NFR: TEST-05 |

### Test Code (`D:\aidc-workshop\tests\`)

| File | Tests | PBT? |
|---|---|---|
| `conftest.py` | Shared Hypothesis strategies (score, dt, positions, gap_size) | Yes (PBT-07) |
| `test_score_manager.py` | 14 example + 5 PBT tests for ScoreManager | Yes (PBT-03) |
| `test_difficulty_manager.py` | 10 example + 4 PBT tests for DifficultyManager | Yes (PBT-03) |
| `test_ghost.py` | 13 example + 2 PBT tests for Ghost physics | Yes (PBT-03) |
| `test_wall_manager.py` | 13 example + 2 PBT tests for WallManager | Yes (PBT-03) |
| `test_audio_manager.py` | 11 tests for AudioManager (mock mixer, fallback behaviour) | No |

---

## PBT Compliance Summary (Partial Enforcement: PBT-02, 03, 07, 08, 09)

| Rule | Status | Notes |
|---|---|---|
| PBT-02 (Round-trip) | N/A | No serialization/deserialization in this project |
| PBT-03 (Invariant) | Compliant | DifficultyManager bounds, ScoreManager monotonicity, ghost gravity, wall pass-count |
| PBT-07 (Generator Quality) | Compliant | Domain strategies in conftest.py: score_strategy, dt_strategy, gap_size_strategy, etc. |
| PBT-08 (Shrinking + Reproducibility) | Compliant | Hypothesis default shrinking enabled; seed logged on failure automatically |
| PBT-09 (Framework Selection) | Compliant | Hypothesis documented in tech-stack-decisions.md and in requirements.txt |

---

## Architecture Notes

- All application code at workspace root `D:\aidc-workshop\` (never inside aidlc-docs/)
- `GameState` enum in `game.py` drives all input routing and update gating
- `config.py` is the sole source of all numeric constants — no magic numbers elsewhere
- `AudioManager` and `Ghost` are self-healing: failures set a flag, not an exception
- `ScoreManager` and `DifficultyManager` have zero Pygame dependency — directly testable
- Delta-time (`dt`) used throughout for frame-rate independence (BR-11)

---

## Extension Compliance

- **Security Baseline**: Disabled — N/A
- **Resiliency Baseline**: Disabled — N/A
- **Property-Based Testing (Partial)**: Compliant — all applicable rules satisfied
