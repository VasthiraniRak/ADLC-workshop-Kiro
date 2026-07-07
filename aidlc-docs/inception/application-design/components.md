# Application Design — Components

## Overview

Flappy Kiro is structured as a single Python/Pygame desktop application composed of six logical components plus a configuration module. Each component owns a clearly bounded responsibility; the `Game` component orchestrates all others via the main game loop.

---

## Component: Config

**Module**: `config.py`

**Purpose**: Central store for all tunable game constants. No logic — pure data.

**Responsibilities**:
- Define window dimensions, frame rate, gravity, flap velocity, wall parameters, difficulty scaling factors, colours, and asset paths
- Serve as the single source of truth for all magic numbers used across the codebase

**Key Constants** (illustrative):
- `SCREEN_WIDTH`, `SCREEN_HEIGHT`, `FPS`
- `GRAVITY`, `FLAP_VELOCITY`
- `WALL_SPEED_INITIAL`, `WALL_SPEED_MAX`, `WALL_GAP_INITIAL`, `WALL_GAP_MIN`
- `WALL_SPAWN_INTERVAL` (pixels between wall pairs)
- `SPEED_INCREMENT_PER_POINT`, `GAP_DECREMENT_PER_POINT`
- `ASSET_GHOSTY`, `ASSET_JUMP_SFX`, `ASSET_GAME_OVER_SFX`, `ASSET_BGM`
- Colour constants: `COLOR_BG`, `COLOR_WALL`, `COLOR_TEXT`

---

## Component: Ghost (Player)

**Module**: `ghost.py`

**Purpose**: Encapsulates Ghosty's state and physics.

**Responsibilities**:
- Maintain Ghosty's vertical position and velocity
- Apply gravity each frame (downward acceleration)
- Apply upward impulse on flap input
- Expose the bounding rectangle used for collision detection
- Render Ghosty using `ghosty.png`; fall back to a drawn ellipse if asset is unavailable

**Interfaces**:
- `Ghost(x: int, y: int)` — constructor; loads sprite
- `update(dt: float) -> None` — apply gravity and integrate position
- `flap() -> None` — apply upward velocity impulse
- `draw(surface: pygame.Surface) -> None` — render sprite or fallback shape
- `rect: pygame.Rect` — read-only bounding rectangle for collision

---

## Component: WallManager

**Module**: `wall_manager.py`

**Purpose**: Manages the lifecycle and movement of all wall pairs.

**Responsibilities**:
- Spawn new wall pairs at the configured horizontal interval
- Assign a random gap vertical position to each wall pair at spawn time
- Scroll all walls left at the current speed each frame
- Remove wall pairs that have scrolled off-screen
- Track which wall pairs have been passed (for scoring)
- Expose wall rectangles for collision detection
- Render all walls as solid-colour rectangles

**Interfaces**:
- `WallManager()` — constructor
- `reset() -> None` — clear all walls (used on game restart)
- `update(dt: float, speed: float, gap_size: int) -> None` — scroll walls, spawn new ones
- `draw(surface: pygame.Surface) -> None` — render all wall pairs
- `get_wall_rects() -> list[pygame.Rect]` — list of all wall collision rects
- `get_newly_passed(ghost_x: float) -> int` — returns count of wall pairs newly passed this frame (for scoring)

---

## Component: DifficultyManager

**Module**: `difficulty_manager.py`

**Purpose**: Computes current scroll speed and gap size based on score.

**Responsibilities**:
- Calculate wall scroll speed as a continuous function of score
- Calculate gap size as a continuous function of score, bounded by minimum floor
- Expose current speed and gap size to `Game` for use by `WallManager`

**Interfaces**:
- `DifficultyManager()` — constructor
- `reset() -> None` — reset to initial values
- `update(score: int) -> None` — recalculate speed and gap based on current score
- `speed: float` — current scroll speed (read-only property)
- `gap_size: int` — current gap size in pixels (read-only property)

---

## Component: ScoreManager

**Module**: `score_manager.py`

**Purpose**: Tracks current score and session high score.

**Responsibilities**:
- Maintain current game score (resets each new game)
- Maintain session high score (persists across restarts until app closes)
- Update high score when a game ends
- Expose score values for rendering and game-over display

**Interfaces**:
- `ScoreManager()` — constructor; initialises high score to 0
- `reset() -> None` — reset current score to 0 (does NOT reset high score)
- `add_points(n: int) -> None` — add n points to current score
- `finish_game() -> None` — update high score if current score exceeds it
- `score: int` — current score (read-only property)
- `high_score: int` — session high score (read-only property)

---

## Component: AudioManager

**Module**: `audio_manager.py`

**Purpose**: Wraps Pygame's mixer and manages all sound playback.

**Responsibilities**:
- Initialise Pygame mixer; gracefully handle initialisation failure
- Load `jump.wav`, `game_over.wav`, and BGM track; log warnings for missing files
- Play jump sound on flap
- Play game-over sound on death
- Start/stop looping background music
- Disable itself silently if any asset fails to load or mixer is unavailable (game continues without audio)

**Interfaces**:
- `AudioManager()` — constructor; initialises mixer and loads assets
- `play_jump() -> None` — play jump sound effect
- `play_game_over() -> None` — play game-over sound effect
- `start_bgm() -> None` — start looping background music
- `stop_bgm() -> None` — stop background music
- `enabled: bool` — whether audio is functional (read-only property)

---

## Component: ScreenManager

**Module**: `screen_manager.py`

**Purpose**: Renders all UI screens (Start, Playing HUD, Game Over).

**Responsibilities**:
- Render the Start screen (title, "Press Space to Start")
- Render the in-game HUD (current score, high score overlay)
- Render the Game Over screen (heading, final score, high score, restart/quit instructions)
- Accept references to `ScoreManager` for score values

**Interfaces**:
- `ScreenManager(surface: pygame.Surface, score_manager: ScoreManager)` — constructor
- `draw_start_screen() -> None` — render Start screen
- `draw_hud() -> None` — render in-game score overlay
- `draw_game_over_screen() -> None` — render Game Over screen

---

## Component: Game (Orchestrator)

**Module**: `game.py`

**Purpose**: Top-level orchestrator. Owns the main game loop and state machine.

**Responsibilities**:
- Initialise Pygame and all components
- Run the main loop at the target FPS
- Own the game state machine: `START`, `PLAYING`, `GAME_OVER`
- Dispatch input events to the correct handler per state
- Call `update()` on all components each frame during `PLAYING`
- Detect collisions between Ghost and walls/ground/ceiling
- Transition between states on events (Space → start, collision → game over, R → restart, Q → quit)
- Delegate rendering to `ScreenManager` and individual component `draw()` methods

**Interfaces**:
- `Game()` — constructor; initialises all components
- `run() -> None` — enters the main loop; blocks until quit
- `_handle_input(event: pygame.event.Event) -> None` — route input by state
- `_update(dt: float) -> None` — update all game components
- `_check_collisions() -> bool` — return True if collision detected
- `_draw() -> None` — render current frame
- `_reset() -> None` — reset all components for a new game
