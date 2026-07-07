# Application Design — Component Methods

**Note**: Method signatures and purposes are defined here. Detailed business rules and algorithms (exact physics formulas, difficulty scaling equations, collision logic) are specified in Functional Design (Construction Phase).

---

## Config (`config.py`)

No methods — module-level constants only.

---

## Ghost (`ghost.py`)

### `__init__(x: int, y: int) -> None`
**Purpose**: Initialise Ghosty at position (x, y). Load `ghosty.png` sprite; set fallback flag if load fails.  
**Inputs**: `x` — initial horizontal position; `y` — initial vertical centre position  
**Outputs**: None  
**Side effects**: Sets `self.vel_y = 0.0`, loads sprite or sets fallback flag

### `update(dt: float) -> None`
**Purpose**: Advance Ghosty's physics by one frame. Applies gravity to velocity, then integrates position.  
**Inputs**: `dt` — elapsed time in seconds since last frame  
**Outputs**: None  
**Side effects**: Mutates `self.y`, `self.vel_y`

### `flap() -> None`
**Purpose**: Apply an upward velocity impulse (overrides current vertical velocity).  
**Inputs**: None  
**Outputs**: None  
**Side effects**: Sets `self.vel_y` to `FLAP_VELOCITY` (negative = upward)

### `draw(surface: pygame.Surface) -> None`
**Purpose**: Blit sprite to surface at current position; draw fallback ellipse if sprite unavailable.  
**Inputs**: `surface` — the Pygame render surface  
**Outputs**: None

### `rect` *(property)*
**Purpose**: Return the current axis-aligned bounding rectangle for collision detection.  
**Returns**: `pygame.Rect`

---

## WallManager (`wall_manager.py`)

### `__init__() -> None`
**Purpose**: Initialise empty wall list and spawn tracking state.  
**Inputs**: None  
**Outputs**: None

### `reset() -> None`
**Purpose**: Clear all walls and reset spawn counter. Called at game restart.  
**Inputs**: None  
**Outputs**: None

### `update(dt: float, speed: float, gap_size: int) -> None`
**Purpose**: Move all walls left by `speed * dt`, spawn a new pair if the spawn interval has elapsed, cull off-screen walls.  
**Inputs**: `dt` — frame delta in seconds; `speed` — current scroll speed (px/s); `gap_size` — current gap height (px)  
**Outputs**: None  
**Side effects**: May append to or remove from internal wall list; advances spawn counter

### `draw(surface: pygame.Surface) -> None`
**Purpose**: Render all wall pairs as solid-colour rectangles.  
**Inputs**: `surface` — render surface  
**Outputs**: None

### `get_wall_rects() -> list[pygame.Rect]`
**Purpose**: Return a flat list of all wall rectangles (top + bottom segments of every pair) for collision checking.  
**Inputs**: None  
**Returns**: `list[pygame.Rect]`

### `get_newly_passed(ghost_x: float) -> int`
**Purpose**: Inspect each wall pair; return how many pairs' right edges have just crossed behind `ghost_x` this frame (0 or 1 in practice).  
**Inputs**: `ghost_x` — Ghosty's current horizontal position  
**Returns**: `int` — number of wall pairs newly passed

---

## DifficultyManager (`difficulty_manager.py`)

### `__init__() -> None`
**Purpose**: Set initial speed and gap size from Config constants.

### `reset() -> None`
**Purpose**: Restore speed and gap size to initial values. Called at game restart.

### `update(score: int) -> None`
**Purpose**: Recompute scroll speed and gap size from the current score using the configured scaling functions. Clamps values to defined min/max bounds.  
**Inputs**: `score` — current player score  
**Outputs**: None  
**Side effects**: Updates `self._speed`, `self._gap_size`

### `speed` *(property)*
**Returns**: `float` — current scroll speed in px/s

### `gap_size` *(property)*
**Returns**: `int` — current gap height in pixels

---

## ScoreManager (`score_manager.py`)

### `__init__() -> None`
**Purpose**: Initialise `_score = 0`, `_high_score = 0`.

### `reset() -> None`
**Purpose**: Reset `_score` to 0. High score is preserved.

### `add_points(n: int) -> None`
**Purpose**: Add `n` to the current score.  
**Inputs**: `n` — points to add (typically 1)  
**Outputs**: None  
**Side effects**: Increments `_score`

### `finish_game() -> None`
**Purpose**: Compare `_score` against `_high_score`; update `_high_score` if greater.  
**Inputs**: None  
**Outputs**: None

### `score` *(property)*
**Returns**: `int` — current score

### `high_score` *(property)*
**Returns**: `int` — session high score

---

## AudioManager (`audio_manager.py`)

### `__init__() -> None`
**Purpose**: Initialise `pygame.mixer`; attempt to load all audio assets. Set `_enabled = False` on any failure; log a warning to stderr.

### `play_jump() -> None`
**Purpose**: Play the jump sound effect once. No-op if `_enabled` is False.

### `play_game_over() -> None`
**Purpose**: Play the game-over sound effect once. No-op if `_enabled` is False.

### `start_bgm() -> None`
**Purpose**: Start the background music track looping indefinitely. No-op if `_enabled` is False.

### `stop_bgm() -> None`
**Purpose**: Stop background music playback. No-op if `_enabled` is False.

### `enabled` *(property)*
**Returns**: `bool` — True if mixer initialised and all assets loaded successfully

---

## ScreenManager (`screen_manager.py`)

### `__init__(surface: pygame.Surface, score_manager: ScoreManager) -> None`
**Purpose**: Store surface and score_manager references; load/initialise fonts.

### `draw_start_screen() -> None`
**Purpose**: Render the start screen — title "Flappy Kiro", ghost sprite or name, "Press Space to Start" prompt.

### `draw_hud() -> None`
**Purpose**: Render the in-game overlay — current score (top-centre) and session high score.

### `draw_game_over_screen() -> None`
**Purpose**: Render the game-over overlay — "Game Over" heading, final score, high score, "Press R to Restart", "Press Q to Quit".

---

## Game (`game.py`)

### `__init__() -> None`
**Purpose**: Initialise Pygame display and clock. Instantiate all components (Config is imported, not instantiated). Set initial state to `START`.

### `run() -> None`
**Purpose**: Enter the main loop. Each iteration: process events, update state, draw frame, tick clock. Loop exits when the user quits.

### `_handle_input(event: pygame.event.Event) -> None`
**Purpose**: Route the event to the correct handler based on `self.state`.  
- `START` state: Space → transition to `PLAYING`, call `_reset()`, `audio.start_bgm()`
- `PLAYING` state: Space → `ghost.flap()`, `audio.play_jump()`
- `GAME_OVER` state: R → `_reset()`, transition to `START`; Q → quit

### `_update(dt: float) -> None`
**Purpose**: During `PLAYING` state — call `ghost.update()`, `wall_manager.update()`, `difficulty_manager.update()`, check collisions, add scored points.

### `_check_collisions() -> bool`
**Purpose**: Return True if Ghosty's rect overlaps any wall rect or goes outside the vertical screen bounds.

### `_draw() -> None`
**Purpose**: Fill background, call `wall_manager.draw()`, `ghost.draw()`. Delegate HUD/screen overlays to `screen_manager` based on current state.

### `_reset() -> None`
**Purpose**: Call `reset()` on `ghost`, `wall_manager`, `difficulty_manager`, `score_manager`. Reinitialise Ghosty's starting position and velocity.
