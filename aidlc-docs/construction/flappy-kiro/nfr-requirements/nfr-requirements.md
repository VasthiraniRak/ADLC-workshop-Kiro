# NFR Requirements — flappy-kiro

---

## Performance

| ID | Requirement | Target | Measurement |
|---|---|---|---|
| PERF-01 | Frame rate | Stable 60 FPS on mid-range desktop CPU | Pygame clock reports ≤16.7 ms per frame under normal gameplay |
| PERF-02 | Update cycle | Total update+draw time per frame | < 10 ms on target hardware, leaving headroom within 16.7 ms budget |
| PERF-03 | Memory | No memory leak over long sessions | Active wall list bounded at all times; culled walls freed each frame |
| PERF-04 | Startup | Application launches and shows Start screen | < 3 seconds on target hardware |

**Design implications**: Use Pygame's `Clock.tick(FPS)` to cap frame rate and obtain delta time via `Clock.tick()` return value. Use delta-time physics (BR-11) to decouple logic from frame rate fluctuations.

---

## Usability

| ID | Requirement |
|---|---|
| USAB-01 | Single-key input (Spacebar) for all gameplay actions |
| USAB-02 | Restart (R) and Quit (Q) keys clearly labelled on Game Over screen |
| USAB-03 | Score visible at all times during gameplay (top-centre HUD) |
| USAB-04 | High score visible on HUD during gameplay and on Game Over screen |
| USAB-05 | Start screen shows title and unambiguous "Press Space to Start" prompt |

---

## Reliability / Error Handling

| ID | Requirement |
|---|---|
| REL-01 | Missing or corrupt `ghosty.png` → fallback rendered shape, game continues |
| REL-02 | Missing or corrupt audio assets → audio disabled, game continues (no crash) |
| REL-03 | Pygame mixer init failure → audio disabled, game continues (no crash) |
| REL-04 | Any asset load failure → warning logged to `stderr` with file path and exception |
| REL-05 | BGM asset not present → graceful no-op; SFX still play if their assets loaded |

---

## Portability

| ID | Requirement |
|---|---|
| PORT-01 | Runs on Python 3.9+ |
| PORT-02 | Runs on Windows, macOS, Linux with Pygame 2.x installed |
| PORT-03 | No OS-specific APIs beyond Pygame's abstraction layer |
| PORT-04 | `requirements.txt` lists all dependencies with pinned exact versions |

---

## Maintainability

| ID | Requirement |
|---|---|
| MAINT-01 | All tunable values defined as named constants in `config.py` only |
| MAINT-02 | No magic numbers in game logic modules |
| MAINT-03 | Public methods have docstrings |
| MAINT-04 | Non-obvious logic has inline comments |
| MAINT-05 | Game logic (physics, scoring, difficulty) separated from Pygame rendering calls |

---

## Testability

| ID | Requirement |
|---|---|
| TEST-01 | `ScoreManager`, `DifficultyManager`, and physics calculation functions are unit-testable without a Pygame display |
| TEST-02 | Collision detection logic is unit-testable with mock rects |
| TEST-03 | Property-based tests (Hypothesis) written for pure functions: physics invariants, difficulty scaling bounds, gap position bounds, scoring invariants |
| TEST-04 | PBT framework: **Hypothesis** (Python); partial enforcement (PBT-02, 03, 07, 08, 09) |
| TEST-05 | Test suite runnable via `pytest` with no display required |
| TEST-06 | `conftest.py` defines reusable Hypothesis strategies for domain types |

---

## Security

**Disabled** — prototype/game, no external input, no network, no user data.

---

## Resiliency

**Disabled** — local desktop game, no distributed system concerns.

---

## Tech Stack Decisions (see tech-stack-decisions.md)

- Python 3.9+, Pygame 2.x, pytest, Hypothesis
