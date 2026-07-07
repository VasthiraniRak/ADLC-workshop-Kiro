# Application Design — Component Dependencies

## Dependency Matrix

| Component | Depends On | Communication Pattern |
|---|---|---|
| `Game` | `Ghost`, `WallManager`, `DifficultyManager`, `ScoreManager`, `AudioManager`, `ScreenManager`, `Config` | Direct method calls (orchestrator → components) |
| `Ghost` | `Config` | Reads constants at init and in `update()`/`flap()` |
| `WallManager` | `Config` | Reads constants at init; receives speed/gap from `Game` per frame |
| `DifficultyManager` | `Config` | Reads initial constants; uses Config scaling params in `update()` |
| `ScoreManager` | *(none)* | Pure data; no dependencies |
| `AudioManager` | `Config` | Reads asset path constants at init |
| `ScreenManager` | `ScoreManager`, `Config` | Reads score values from `ScoreManager`; reads colours/fonts from Config |
| `Config` | *(none)* | Module-level constants; no dependencies |

---

## Dependency Diagram

```
                    +--------+
                    | Config |
                    +--------+
                         ^
          +--------------+-----------+-------------+
          |              |           |             |
     +--------+   +-------------+  +------------------+  +--------------+
     | Ghost  |   | WallManager |  | DifficultyManager|  | AudioManager |
     +--------+   +-------------+  +------------------+  +--------------+
          ^              ^                  ^                     ^
          |              |                  |                     |
          +-------+-------+------------------+---------------------+
                  |
             +--------+
             |  Game  | <---> ScoreManager
             +--------+          ^
                  |              |
             +---------------+   |
             | ScreenManager |---+
             +---------------+
```

Text representation of data flow:

```
Config (read-only constants)
  |-- imported by --> Ghost, WallManager, DifficultyManager, AudioManager, ScreenManager

Ghost
  |-- rect, x, y --> Game (collision detection, score pass detection)
  |-- draw()     --> Game calls each frame

WallManager
  |-- get_wall_rects()     --> Game (collision detection)
  |-- get_newly_passed()   --> Game (score increment)
  |-- draw()               --> Game calls each frame

DifficultyManager
  |-- speed, gap_size      --> Game (passed to WallManager.update())

ScoreManager
  |-- score, high_score    --> Game (passed to ScreenManager)
  |-- score, high_score    --> ScreenManager (HUD + game-over display)

AudioManager
  |-- play_jump()          --> Game calls on flap input
  |-- play_game_over()     --> Game calls on collision
  |-- start_bgm()          --> Game calls on game start
  |-- stop_bgm()           --> Game calls on game over

ScreenManager
  |-- draw_start_screen()   --> Game calls in START state
  |-- draw_hud()            --> Game calls in PLAYING state
  |-- draw_game_over_screen() --> Game calls in GAME_OVER state
```

---

## Key Design Decisions

**1. Config is a module, not a singleton class**
All constants are module-level. Components import `config` directly. This avoids dependency injection boilerplate at this scale.

**2. Game is the sole orchestrator**
No component calls another component directly (except `ScreenManager` reading from `ScoreManager`). All cross-component data flow is mediated by `Game`. This keeps coupling minimal and makes the game loop easy to reason about.

**3. WallManager receives speed and gap from Game (not from DifficultyManager directly)**
This keeps `WallManager` free of a direct dependency on `DifficultyManager` and makes the data flow explicit in the game loop.

**4. ScoreManager has no dependencies**
Pure data store. Makes it trivially unit-testable.

**5. AudioManager is self-contained**
`Game` calls named methods (`play_jump()`, etc.) and never touches Pygame mixer directly. This isolates all audio failure handling inside `AudioManager`.

---

## File Structure

```
D:\aidc-workshop\              (workspace root — application code here)
  main.py                      entry point — instantiates Game and calls run()
  config.py                    Config constants
  ghost.py                     Ghost component
  wall_manager.py              WallManager component
  difficulty_manager.py        DifficultyManager component
  score_manager.py             ScoreManager component
  audio_manager.py             AudioManager component
  screen_manager.py            ScreenManager component
  game.py                      Game orchestrator
  requirements.txt             pinned dependencies
  tests/
    test_ghost.py
    test_wall_manager.py
    test_difficulty_manager.py
    test_score_manager.py
    test_audio_manager.py
    conftest.py                shared Hypothesis strategies / fixtures
  assets/
    ghosty.png
    jump.wav
    game_over.wav
  aidlc-docs/                  documentation only
```
