# Application Design — Services

## Overview

Flappy Kiro is a single-process desktop application with no network layer, no persistence service, and no external APIs. "Services" in this context are the orchestration patterns and cross-cutting coordination responsibilities managed by the `Game` component acting as the top-level service orchestrator.

---

## Service: Game Loop Orchestration

**Owner**: `Game` component (`game.py`)

**Purpose**: Coordinate all components every frame in the correct order, enforcing the game state machine.

**State Machine**:

```
START ──(Space pressed)──> PLAYING ──(collision detected)──> GAME_OVER
  ^                                                               |
  └──────────────────────(R pressed)──────────────────────────────┘
                               (Q pressed) ──> EXIT
```

**Per-frame orchestration order during PLAYING state**:
1. Process input events (`_handle_input`)
2. `ghost.update(dt)` — advance physics
3. `wall_manager.update(dt, speed, gap_size)` — scroll and spawn walls
4. `score_manager.add_points(wall_manager.get_newly_passed(ghost.x))` — award points
5. `difficulty_manager.update(score_manager.score)` — recompute speed/gap
6. `_check_collisions()` — if True → transition to GAME_OVER
7. `_draw()` — render current frame

**State transition responsibilities**:
- On PLAYING → GAME_OVER: call `score_manager.finish_game()`, `audio.play_game_over()`, `audio.stop_bgm()`
- On GAME_OVER → START: call `_reset()` on all components
- On START → PLAYING: call `_reset()`, `audio.start_bgm()`

---

## Service: Asset Loading

**Owner**: `Ghost` and `AudioManager` components (at construction time)

**Purpose**: Load image and audio assets from disk at startup. Centralise error handling so failures are logged and gracefully handled without crashing.

**Loading contract**:
- Each asset-dependent component attempts to load its asset in `__init__`
- On failure: log a `WARNING` to stderr with the asset path and exception message
- On failure: set an internal fallback flag and continue with degraded rendering or silent audio
- The game MUST start successfully even if all assets are missing

**Asset paths**: All paths sourced from `Config` constants to ensure a single place of truth.

---

## Service: Collision Detection

**Owner**: `Game` component (`_check_collisions` method)

**Purpose**: Determine each frame whether Ghosty has collided with any obstacle.

**Inputs**: `ghost.rect`, `wall_manager.get_wall_rects()`, screen bounds from Config  
**Output**: `bool` — True if any collision is detected

**Collision cases**:
1. Ghost rect overlaps any wall rect (top or bottom segment)
2. Ghost rect's bottom edge >= `SCREEN_HEIGHT` (hit ground)
3. Ghost rect's top edge <= 0 (hit ceiling)

---

## Service: Difficulty Scaling

**Owner**: `DifficultyManager` component; consumed by `Game` which passes values to `WallManager`

**Purpose**: Provide continuously scaling difficulty parameters (scroll speed, gap size) as a function of current score, so the game progressively challenges the player without discrete jumps.

**Consumed by**: `Game._update()` — passes `difficulty_manager.speed` and `difficulty_manager.gap_size` to `wall_manager.update()` each frame.

---

## Service: Audio Coordination

**Owner**: `AudioManager` component; invoked by `Game` at state transitions and input events

**Purpose**: Centralise all sound playback so no other component has a direct Pygame mixer dependency.

**Invocation points**:
- `audio.play_jump()` — on every Space press during PLAYING
- `audio.start_bgm()` — on transition to PLAYING
- `audio.stop_bgm()` — on transition to GAME_OVER
- `audio.play_game_over()` — on transition to GAME_OVER

---

## Note on Service Scope

This application has no:
- Database or persistence service (session high score is in-memory only)
- Network service (no leaderboard, no telemetry)
- Background threads (single-threaded Pygame loop)
- Dependency injection container (direct instantiation is appropriate at this scale)

All cross-component coordination flows through the `Game` orchestrator.
