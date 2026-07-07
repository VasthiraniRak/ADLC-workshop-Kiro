# Functional Design — Domain Entities

## Unit: flappy-kiro

---

## Entity: GhostState

Represents the complete physics state of the player character Ghosty.

| Field | Type | Constraints |
|---|---|---|
| `x` | float | Fixed (constant horizontal position ~100 px) |
| `y` | float | 0.0 .. SCREEN_HEIGHT |
| `vel_y` | float | Unconstrained; negative = upward |
| `width` | int | Sprite/fallback width (px) |
| `height` | int | Sprite/fallback height (px) |
| `sprite_loaded` | bool | True if ghosty.png loaded successfully |

**Invariants**:
- `x` does not change during gameplay
- `y` is modified by physics update each frame
- `vel_y` is overwritten on flap, otherwise accumulated via gravity

---

## Entity: WallPair

Represents a single pair of wall segments (top + bottom) with a gap.

| Field | Type | Constraints |
|---|---|---|
| `x` | float | Starts at SCREEN_WIDTH; decreases each frame |
| `gap_top` | int | In `[GAP_MARGIN, SCREEN_HEIGHT - gap_size - GAP_MARGIN]` |
| `gap_size` | int | In `[WALL_GAP_MIN, WALL_GAP_INITIAL]` at time of spawn |
| `passed` | bool | False until Ghosty clears the pair; then True forever |
| `width` | int | Fixed constant (e.g. 60 px) |

**Derived values** (not stored, computed on demand):
- `top_rect` = `Rect(x, 0, width, gap_top)`
- `bottom_rect` = `Rect(x, gap_top + gap_size, width, SCREEN_HEIGHT - (gap_top + gap_size))`
- `right_edge` = `x + width`

**Lifecycle**:
1. Spawned at `x = SCREEN_WIDTH` with random `gap_top`
2. Scrolls left each frame
3. Marked `passed = True` when right edge crosses Ghosty's x
4. Removed when `right_edge <= 0`

---

## Entity: GameSession

Represents the in-memory state of the current play session.

| Field | Type | Description |
|---|---|---|
| `state` | Enum (START, PLAYING, GAME_OVER) | Current game state machine state |
| `score` | int | Current game score (resets per game) |
| `high_score` | int | Session best score (persists until app close) |

---

## Entity: DifficultyState

Computed values for current difficulty level.

| Field | Type | Description |
|---|---|---|
| `speed` | float | Current wall scroll speed (px/s) |
| `gap_size` | int | Current wall gap height (px) |

**Derived from**: Current `score` using linear scaling formulas (see business-logic-model.md §5).

---

## Entity: AudioState

Tracks audio system availability.

| Field | Type | Description |
|---|---|---|
| `enabled` | bool | True if mixer init succeeded and all assets loaded |
| `bgm_playing` | bool | True if background music is currently looping |

---

## Entity: GameConfig (constants module)

Not an instantiated entity — a module of named constants. All entities and components reference these values.

| Constant | Type | Description |
|---|---|---|
| `SCREEN_WIDTH` | int | 480 |
| `SCREEN_HEIGHT` | int | 640 |
| `FPS` | int | 60 |
| `GRAVITY` | float | Downward acceleration (px/s²) |
| `FLAP_VELOCITY` | float | Upward impulse velocity (px/s, negative) |
| `WALL_WIDTH` | int | Width of wall segments (px) |
| `WALL_SPEED_INITIAL` | float | Starting scroll speed (px/s) |
| `WALL_SPEED_MAX` | float | Maximum scroll speed cap (px/s) |
| `WALL_GAP_INITIAL` | int | Starting gap height (px) |
| `WALL_GAP_MIN` | int | Minimum gap floor (px) |
| `WALL_SPAWN_INTERVAL` | int | Horizontal distance between wall pair centres (px) |
| `GAP_MARGIN` | int | Minimum distance from screen edge for gap placement (px) |
| `SPEED_INCREMENT_PER_POINT` | float | Speed increase per point scored |
| `GAP_DECREMENT_PER_POINT` | int | Gap reduction per point scored |
| `COLOR_BG` | tuple | Background colour (R, G, B) |
| `COLOR_WALL` | tuple | Wall colour (R, G, B) |
| `COLOR_TEXT` | tuple | HUD/UI text colour (R, G, B) |
| `ASSET_DIR` | str | Path to assets directory |
| `ASSET_GHOSTY` | str | Path to ghosty.png |
| `ASSET_JUMP_SFX` | str | Path to jump.wav |
| `ASSET_GAME_OVER_SFX` | str | Path to game_over.wav |
| `ASSET_BGM` | str | Path to BGM file (empty string if not bundled) |
| `GHOST_START_X` | int | Ghosty's fixed horizontal position (px) |
| `GHOST_START_Y` | int | Ghosty's starting vertical position (px) |

---

## Entity Relationships

```
GameSession
  |-- has-one --> GhostState
  |-- has-many --> WallPair (0..N active at any time)
  |-- has-one --> DifficultyState (recomputed each frame)
  |-- has-one --> AudioState
  |-- references --> GameConfig (read-only)
```
