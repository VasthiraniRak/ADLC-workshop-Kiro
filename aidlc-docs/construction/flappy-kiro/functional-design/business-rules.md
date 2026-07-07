# Functional Design — Business Rules

## Unit: flappy-kiro

---

## BR-01: Flap Input Constraint
**Rule**: The flap action (Spacebar) is only processed during the `PLAYING` game state.
**Violation behaviour**: Spacebar presses in `START` or `GAME_OVER` states trigger state transitions, not flap physics.

---

## BR-02: Single-Pass Scoring
**Rule**: Each wall pair awards exactly one point to the player. Once a pair has been passed and scored, it MUST NOT award additional points regardless of subsequent position changes.
**Implementation**: Each wall pair carries a `passed` boolean flag; score increment is conditional on `passed == False`.

---

## BR-03: Speed Clamping
**Rule**: Scroll speed MUST NOT exceed `WALL_SPEED_MAX` regardless of score.
**Formula**: `speed = min(WALL_SPEED_INITIAL + score * SPEED_INCREMENT_PER_POINT, WALL_SPEED_MAX)`

---

## BR-04: Gap Size Floor
**Rule**: Wall gap size MUST NOT fall below `WALL_GAP_MIN` regardless of score.
**Formula**: `gap_size = max(WALL_GAP_INITIAL - score * GAP_DECREMENT_PER_POINT, WALL_GAP_MIN)`
**Rationale**: Ensures the game remains physically completable at all difficulty levels.

---

## BR-05: Gap Position Bounds
**Rule**: The top edge of a wall gap MUST be placed within `[GAP_MARGIN, SCREEN_HEIGHT - gap_size - GAP_MARGIN]`.
**Rationale**: Prevents gaps from appearing flush against the screen edge, ensuring the player can always navigate through.

---

## BR-06: Collision Terminates Play Immediately
**Rule**: On the frame a collision is detected (wall overlap, ground, or ceiling), gameplay MUST stop. No further physics updates, wall scrolling, or scoring occur in that frame after collision detection.

---

## BR-07: High Score Persistence Scope
**Rule**: The session high score persists only for the lifetime of the application process. It is reset to zero when the application is launched and is NEVER written to disk.

---

## BR-08: High Score Update Condition
**Rule**: The high score is updated only when `score > high_score` at game end. Ties do NOT update the high score.

---

## BR-09: Audio Failure Non-Blocking
**Rule**: Any audio initialisation or playback failure MUST NOT raise an unhandled exception or prevent gameplay. The game MUST continue with audio silently disabled.

---

## BR-10: Asset Fallback
**Rule**: If `ghosty.png` fails to load (file missing or invalid), Ghosty MUST be rendered as a fallback drawn shape (e.g. filled ellipse). The game MUST NOT crash on missing sprite asset.

---

## BR-11: Delta Time Frame Independence
**Rule**: All physics and movement calculations MUST be multiplied by `dt` (elapsed seconds since last frame) to ensure frame-rate-independent behaviour. Hard-coded per-frame pixel offsets are prohibited.

---

## BR-12: Wall Removal
**Rule**: A wall pair MUST be removed from the active list once its right edge (`x + WALL_WIDTH`) is at or below 0 (fully off-screen to the left). Removed pairs do not contribute to collision detection or scoring.

---

## BR-13: Game Start Requires Explicit Input
**Rule**: The game loop MUST NOT begin physics updates until the player presses Spacebar on the Start screen. The Start screen MUST remain visible and static until that input.

---

## BR-14: Restart Resets Game State, Not High Score
**Rule**: Pressing R on the Game Over screen resets: Ghosty position/velocity, all walls, current score, difficulty parameters. It MUST NOT reset the session high score.

---

## Validation Summary

| Rule | Component Enforcing | Testable |
|---|---|---|
| BR-01 | Game (input handler) | Unit test |
| BR-02 | WallManager (`passed` flag) | Unit test + PBT (invariant) |
| BR-03 | DifficultyManager | Unit test + PBT (invariant) |
| BR-04 | DifficultyManager | Unit test + PBT (invariant) |
| BR-05 | WallManager (spawn) | Unit test + PBT (invariant) |
| BR-06 | Game (collision check) | Unit test |
| BR-07 | ScoreManager | Unit test |
| BR-08 | ScoreManager.finish_game() | Unit test + PBT (invariant) |
| BR-09 | AudioManager | Unit test (mock mixer) |
| BR-10 | Ghost (sprite load) | Unit test |
| BR-11 | Ghost, WallManager, DifficultyManager | Unit test |
| BR-12 | WallManager (cull logic) | Unit test |
| BR-13 | Game (state machine) | Unit test |
| BR-14 | Game._reset() | Unit test |
