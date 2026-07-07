# Functional Design — Business Logic Model

## Unit: flappy-kiro

---

## 1. Physics Model — Ghosty Movement

Ghosty's vertical motion is governed by a simple projectile physics model updated each frame using the elapsed delta time (`dt` in seconds).

### Variables

| Variable | Type | Description |
|---|---|---|
| `y` | float | Ghosty's vertical position (pixels from top) |
| `vel_y` | float | Ghosty's vertical velocity (px/s, positive = downward) |
| `GRAVITY` | float (const) | Downward acceleration (px/s²) — suggested: 900.0 |
| `FLAP_VELOCITY` | float (const) | Upward velocity on flap (px/s) — suggested: -380.0 (negative = up) |

### Physics Update (per frame)

```
vel_y = vel_y + GRAVITY * dt
y     = y + vel_y * dt
```

### Flap (on Spacebar)

```
vel_y = FLAP_VELOCITY   (override current velocity)
```

### Boundary Clamping

- If `rect.bottom >= SCREEN_HEIGHT` → collision (ground hit)
- If `rect.top <= 0` → collision (ceiling hit)

---

## 2. Wall Pair Model

Each wall pair is a data structure with:

| Field | Type | Description |
|---|---|---|
| `x` | float | Left edge of both wall segments |
| `gap_top` | int | Y coordinate of the top of the gap |
| `gap_size` | int | Height of the gap in pixels |
| `passed` | bool | Whether Ghosty has already passed this pair |
| `width` | int (const) | Wall segment width — sourced from Config |

### Derived Rectangles

```
top_rect    = Rect(x, 0, width, gap_top)
bottom_rect = Rect(x, gap_top + gap_size, width, SCREEN_HEIGHT - (gap_top + gap_size))
```

### Gap Position Randomisation

Gap top is randomised each spawn within safe bounds:

```
gap_top = random.randint(GAP_MARGIN, SCREEN_HEIGHT - gap_size - GAP_MARGIN)
```

Where `GAP_MARGIN` (e.g. 60 px) prevents the gap from spawning flush against the top or bottom edge.

---

## 3. Wall Scrolling and Lifecycle

### Per-frame Movement

```
for each wall_pair:
    wall_pair.x -= speed * dt
```

### Culling (off-screen removal)

```
wall_pairs = [w for w in wall_pairs if w.x + WALL_WIDTH > 0]
```

### Spawn Trigger

A new pair is spawned when the rightmost existing wall has scrolled far enough left:

```
if len(wall_pairs) == 0 or wall_pairs[-1].x <= SCREEN_WIDTH - WALL_SPAWN_INTERVAL:
    spawn new wall_pair at x = SCREEN_WIDTH
```

`WALL_SPAWN_INTERVAL` (e.g. 250 px) controls horizontal density of walls.

---

## 4. Scoring Logic

A wall pair is counted as "passed" the first frame that:

```
wall_pair.x + WALL_WIDTH < ghost.x   AND   wall_pair.passed == False
```

When this condition is met:

```
wall_pair.passed = True
score += 1
```

Only one score point per wall pair is ever awarded (guarded by `passed` flag).

---

## 5. Difficulty Scaling Algorithm

Both scroll speed and gap size scale continuously as a function of current score.

### Scroll Speed

```
speed = WALL_SPEED_INITIAL + score * SPEED_INCREMENT_PER_POINT
speed = min(speed, WALL_SPEED_MAX)
```

### Gap Size

```
gap = WALL_GAP_INITIAL - score * GAP_DECREMENT_PER_POINT
gap = max(gap, WALL_GAP_MIN)
```

### Suggested Config Values

| Constant | Suggested Value | Notes |
|---|---|---|
| `WALL_SPEED_INITIAL` | 200 px/s | Comfortable starting speed |
| `WALL_SPEED_MAX` | 450 px/s | Upper cap |
| `SPEED_INCREMENT_PER_POINT` | 5 px/s | Speed added per point scored |
| `WALL_GAP_INITIAL` | 180 px | Generous starting gap |
| `WALL_GAP_MIN` | 100 px | Minimum playable gap floor |
| `GAP_DECREMENT_PER_POINT` | 2 px | Gap shrink per point |

---

## 6. Collision Detection Logic

Collision is detected each frame during PLAYING state:

```python
def check_collision(ghost_rect, wall_rects, screen_height):
    # Ground collision
    if ghost_rect.bottom >= screen_height:
        return True
    # Ceiling collision
    if ghost_rect.top <= 0:
        return True
    # Wall collision
    for wall_rect in wall_rects:
        if ghost_rect.colliderect(wall_rect):
            return True
    return False
```

Uses Pygame's `Rect.colliderect()` which performs AABB (axis-aligned bounding box) intersection.

---

## 7. Game State Transitions

```
INITIAL STATE: START

START
  - Input: SPACE key
  - Action: reset all components, start BGM
  - Next: PLAYING

PLAYING
  - Input: SPACE key
  - Action: ghost.flap(), play_jump()
  - Each frame: update physics, walls, score, difficulty
  - Check: collision or out-of-bounds
  - If collision: score_manager.finish_game(), play_game_over(), stop_bgm()
  - Next (on collision): GAME_OVER

GAME_OVER
  - Input: R key → reset all components → next: START
  - Input: Q key → pygame.quit(), sys.exit()
  - No physics updates in this state
```

---

## 8. Session High Score Logic

```
At game start:   session_high_score = 0 (or retained from previous game this session)
During play:     score increments independently
At game end:
    if score > high_score:
        high_score = score
On app close:    high_score is discarded (session-only, no persistence)
```

---

## 9. Testable Properties (PBT-01 Compliance)

| Component | Property Category | Property Description |
|---|---|---|
| Physics `update()` | Invariant | After any sequence of updates with `dt > 0`, `vel_y` changes monotonically (increases) in absence of flap |
| Physics `update()` | Invariant | `y` moves in direction of `vel_y` sign every frame |
| `DifficultyManager.update()` | Invariant | `speed` always in `[WALL_SPEED_INITIAL, WALL_SPEED_MAX]` for any non-negative score |
| `DifficultyManager.update()` | Invariant | `gap_size` always in `[WALL_GAP_MIN, WALL_GAP_INITIAL]` for any non-negative score |
| `ScoreManager.add_points()` | Invariant | Score never decreases |
| `ScoreManager.finish_game()` | Invariant | `high_score >= score` always holds after `finish_game()` |
| `DifficultyManager.update()` | Oracle | Results match direct formula application for random score inputs |
| Gap randomisation | Invariant | `gap_top` always in `[GAP_MARGIN, SCREEN_HEIGHT - gap_size - GAP_MARGIN]` |
| Scoring pass detection | Invariant | Each wall pair contributes at most 1 point to score |
