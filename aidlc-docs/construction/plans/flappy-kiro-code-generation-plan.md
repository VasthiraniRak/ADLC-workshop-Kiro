# Code Generation Plan — flappy-kiro

## Unit Context

- **Unit**: flappy-kiro (single-unit greenfield Python/Pygame desktop application)
- **Workspace Root**: `D:\aidc-workshop\`
- **Application Code Location**: `D:\aidc-workshop\` (workspace root — NOT aidlc-docs/)
- **Tests Location**: `D:\aidc-workshop\tests\`
- **Documentation Summaries**: `aidlc-docs/construction/flappy-kiro/code/`

## Stories Covered (all FRs)

- FR-01: Application entry point (`main.py`)
- FR-02: Start screen (ScreenManager, Game state machine)
- FR-03: Ghosty sprite + physics (Ghost)
- FR-04: Wall generation, scrolling, gaps (WallManager)
- FR-05: Collision detection (Game)
- FR-06: Scoring (ScoreManager, WallManager pass detection)
- FR-07: Session high score (ScoreManager)
- FR-08: Game Over screen + restart/quit (ScreenManager, Game)
- FR-09: Progressive difficulty (DifficultyManager)
- FR-10: Audio — SFX + BGM + fallback (AudioManager)
- FR-11: Window and canvas (Game, config)

---

## Generation Steps

### Step 1: Project Structure and Configuration
- [x] Create `D:\aidc-workshop\config.py` — all game constants
- [x] Create `D:\aidc-workshop\requirements.txt` — pinned dependencies
- [x] Create `D:\aidc-workshop\pytest.ini` — pytest + Hypothesis configuration
- [x] Create `D:\aidc-workshop\tests\__init__.py` — make tests a package
- [x] Create `D:\aidc-workshop\tests\conftest.py` — shared Hypothesis strategies

### Step 2: ScoreManager
- [x] Create `D:\aidc-workshop\score_manager.py`
  - `__init__`, `reset`, `add_points`, `finish_game`, `score` property, `high_score` property
  - Covers FR-06, FR-07

### Step 3: ScoreManager Tests
- [x] Create `D:\aidc-workshop\tests\test_score_manager.py`
  - Example-based unit tests (reset, add_points, finish_game, high score preservation)
  - Hypothesis PBT invariant tests (score never decreases, high_score >= score after finish_game)

### Step 4: DifficultyManager
- [x] Create `D:\aidc-workshop\difficulty_manager.py`
  - `__init__`, `reset`, `update(score)`, `speed` property, `gap_size` property
  - Scaling formulas from business-logic-model.md §5
  - Covers FR-09

### Step 5: DifficultyManager Tests
- [x] Create `D:\aidc-workshop\tests\test_difficulty_manager.py`
  - Example-based: initial values, scaling at known scores, clamp at max/min
  - Hypothesis PBT invariant tests (speed bounds, gap bounds for all non-negative scores)

### Step 6: Ghost Component
- [x] Create `D:\aidc-workshop\ghost.py`
  - `__init__(x, y)`, `update(dt)`, `flap()`, `draw(surface)`, `rect` property
  - Sprite load with fallback ellipse
  - Covers FR-03

### Step 7: Ghost Tests
- [x] Create `D:\aidc-workshop\tests\test_ghost.py`
  - Example-based: gravity accumulation, flap sets correct velocity, rect position
  - Physics invariant: `vel_y` increases over time without flap

### Step 8: WallManager
- [x] Create `D:\aidc-workshop\wall_manager.py`
  - `WallPair` dataclass/class (x, gap_top, gap_size, passed, width)
  - `WallManager.__init__`, `reset`, `update(dt, speed, gap_size)`, `draw(surface)`, `get_wall_rects()`, `get_newly_passed(ghost_x)`
  - Spawn, scroll, cull, pass-detection logic
  - Covers FR-04, FR-06 (pass detection)

### Step 9: WallManager Tests
- [x] Create `D:\aidc-workshop\tests\test_wall_manager.py`
  - Example-based: spawn on update, cull off-screen walls, pass detection, no double-score
  - Hypothesis PBT: gap_top always in valid bounds for any gap_size and score

### Step 10: AudioManager
- [x] Create `D:\aidc-workshop\audio_manager.py`
  - `__init__` with mixer init + asset loading + graceful fallback
  - `play_jump()`, `play_game_over()`, `start_bgm()`, `stop_bgm()`, `enabled` property
  - Covers FR-10

### Step 11: AudioManager Tests
- [x] Create `D:\aidc-workshop\tests\test_audio_manager.py`
  - Mock `pygame.mixer` to test: enabled=False on init failure, no exception on play when disabled, enabled=True on successful init

### Step 12: ScreenManager
- [x] Create `D:\aidc-workshop\screen_manager.py`
  - `__init__(surface, score_manager)`, `draw_start_screen()`, `draw_hud()`, `draw_game_over_screen()`
  - Covers FR-02, FR-08 UI

### Step 13: Game Orchestrator
- [x] Create `D:\aidc-workshop\game.py`
  - `GameState` enum
  - `Game.__init__`, `run()`, `_handle_input()`, `_update(dt)`, `_check_collisions()`, `_draw()`, `_reset()`
  - Full state machine: START → PLAYING → GAME_OVER
  - Covers FR-01, FR-02, FR-05, FR-06, FR-07, FR-08, FR-11

### Step 14: Entry Point
- [x] Create `D:\aidc-workshop\main.py`
  - Minimal entry point: `if __name__ == "__main__": Game().run()`

### Step 15: Code Documentation Summary
- [x] Create `aidlc-docs/construction/flappy-kiro/code/code-summary.md`
  - List all generated files with brief descriptions
  - Note test coverage per module
  - Note PBT compliance summary

---

## Total Steps: 15

## Notes
- Tests are written alongside each module (Steps 3, 5, 7, 9, 11) to keep context focused
- ScreenManager and Game have no unit tests at this stage — they depend heavily on a Pygame display; smoke testing covered in Build and Test phase
- `conftest.py` strategies created in Step 1 and used from Step 3 onwards
- All code files at `D:\aidc-workshop\` (workspace root), never inside `aidlc-docs\`
