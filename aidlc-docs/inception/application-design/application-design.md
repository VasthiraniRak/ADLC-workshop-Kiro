# Application Design — Flappy Kiro

## Summary

Flappy Kiro is a single-process Python/Pygame desktop application. It is decomposed into **seven logical components** plus a top-level entry point. The `Game` component acts as the sole orchestrator, running the main loop and coordinating all other components each frame. There is no network layer, no persistence, and no background threads.

---

## Architecture Overview

```
main.py
  |
  v
Game (game.py)  <-- State machine: START | PLAYING | GAME_OVER
  |
  +-- Ghost (ghost.py)              Player physics + sprite rendering
  +-- WallManager (wall_manager.py) Wall lifecycle, scrolling, spawn
  +-- DifficultyManager             Continuous speed/gap scaling
  |     (difficulty_manager.py)
  +-- ScoreManager (score_manager.py) Score + session high score
  +-- AudioManager (audio_manager.py) SFX + BGM with graceful fallback
  +-- ScreenManager (screen_manager.py) Start / HUD / Game-Over UI
  |
  All components read constants from:
  +-- Config (config.py)            Single source of all tunable values
```

---

## Components at a Glance

| Component | Module | Responsibility |
|---|---|---|
| Config | `config.py` | All tunable constants (physics, speed, colours, asset paths) |
| Ghost | `ghost.py` | Ghosty physics (gravity, flap impulse), sprite rendering |
| WallManager | `wall_manager.py` | Wall pair lifecycle: spawn, scroll, cull, pass detection |
| DifficultyManager | `difficulty_manager.py` | Compute scroll speed and gap size from score |
| ScoreManager | `score_manager.py` | Current score + session high score (in-memory) |
| AudioManager | `audio_manager.py` | jump.wav, game_over.wav, looping BGM; graceful fallback |
| ScreenManager | `screen_manager.py` | Start screen, in-game HUD, Game Over screen |
| Game | `game.py` | Main loop, state machine, input routing, collision detection |

---

## Game State Machine

```
  [APP LAUNCH]
       |
       v
   +---------+
   |  START  |  <--- (R pressed from GAME_OVER, or initial launch)
   +---------+
       |  Space pressed
       v
  +---------+
  | PLAYING |  --- collision / out of bounds ---> +-----------+
  +---------+                                     | GAME_OVER |
                                                  +-----------+
                                                       |  R pressed
                                                       v
                                                  [back to START]
                                                       |  Q pressed
                                                       v
                                                    [EXIT]
```

---

## Key Design Decisions

**Config is a module (not a class)** — module-level constants, no instantiation needed. All components `import config` directly.

**Game is the sole orchestrator** — no component calls another directly (exception: `ScreenManager` reads from `ScoreManager`). All cross-component data flows through `Game`. Keeps coupling minimal.

**WallManager receives speed + gap from Game** — decouples `WallManager` from `DifficultyManager`; data flow is explicit in the game loop.

**AudioManager owns all mixer calls** — `Game` never touches `pygame.mixer` directly. All audio failure handling is encapsulated.

**Ghost renders itself** — loads `ghosty.png` at construction; falls back to drawn ellipse if asset is missing. No crash on missing sprite.

**Pure components are dependency-free** — `ScoreManager`, `DifficultyManager` have no Pygame dependency, making them directly unit-testable without a display.

---

## File Structure

```
D:\aidc-workshop\
  main.py
  config.py
  ghost.py
  wall_manager.py
  difficulty_manager.py
  score_manager.py
  audio_manager.py
  screen_manager.py
  game.py
  requirements.txt
  tests/
    conftest.py
    test_ghost.py
    test_wall_manager.py
    test_difficulty_manager.py
    test_score_manager.py
    test_audio_manager.py
  assets/
    ghosty.png
    jump.wav
    game_over.wav
  aidlc-docs/   (documentation only)
```

---

## Detailed Artifact References

- **Components**: `aidlc-docs/inception/application-design/components.md`
- **Component Methods**: `aidlc-docs/inception/application-design/component-methods.md`
- **Services**: `aidlc-docs/inception/application-design/services.md`
- **Dependencies**: `aidlc-docs/inception/application-design/component-dependency.md`
