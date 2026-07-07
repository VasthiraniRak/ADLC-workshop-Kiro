# Flappy Kiro — Requirements Document

## Intent Analysis Summary

| Field | Value |
|---|---|
| **User Request** | Build a Flappy Bird clone called Flappy Kiro, where the player controls a ghost character (Ghosty) that navigates through randomly-gapped walls by pressing Spacebar. Collisions end gameplay; each wall pass scores a point. |
| **Request Type** | New Project (Greenfield) |
| **Scope Estimate** | Single Component — single Python desktop application |
| **Complexity Estimate** | Moderate — game loop, physics, collision detection, asset management, scoring, audio, difficulty scaling |

---

## Technology Stack

| Concern | Decision |
|---|---|
| **Language** | Python 3 |
| **Game Library** | Pygame |
| **Platform** | Desktop application (Windows / macOS / Linux) |
| **Canvas Dimensions** | 480 × 640 px (portrait) |
| **Test Framework (PBT)** | Hypothesis (Python) — partial enforcement (PBT-02, PBT-03, PBT-07, PBT-08, PBT-09) |

---

## Functional Requirements

### FR-01: Application Entry Point
The game SHALL launch as a standalone Python desktop application via `python main.py` (or equivalent entry point). No browser or web server is required.

### FR-02: Start Screen
The game SHALL display a title/start screen on launch showing:
- Game title: "Flappy Kiro"
- Character name or sprite
- Prompt: "Press Space to Start"
The game loop SHALL NOT begin until the player presses Spacebar on this screen.

### FR-03: Player Character — Ghosty
- Ghosty SHALL be rendered using the sprite from `assets/ghosty.png`.
- Ghosty SHALL be positioned at approximately x = 100, vertically centred at game start.
- Ghosty SHALL continuously descend under gravity (constant downward acceleration) each frame.
- Pressing Spacebar SHALL apply an immediate upward velocity impulse to Ghosty.
- Ghosty SHALL NOT be able to move horizontally; only the background/walls scroll.

### FR-04: Wall Generation
- Walls SHALL appear as pairs: one extending down from the top of the screen, one extending up from the bottom.
- Each wall pair SHALL have an equally-sized gap placed at a random vertical position each time.
- Gap size SHALL be constant at game start and MAY shrink progressively as difficulty increases (see FR-09).
- Walls SHALL scroll from right to left at a constant speed (which increases with difficulty — see FR-09).
- A new wall pair SHALL be spawned at a fixed horizontal interval.
- Walls SHALL be removed from memory once they scroll fully off the left edge.
- Walls SHALL be rendered as simple solid-colour rectangles (minimalist style).

### FR-05: Collision Detection
The game SHALL detect collisions between Ghosty and:
- The top or bottom wall segments of any wall pair.
- The ground (bottom edge of the canvas).
- The ceiling (top edge of the canvas) — optional, but Ghosty must not exit the screen.

On any collision, gameplay SHALL end immediately.

### FR-06: Scoring
- The player's score SHALL start at 0 at the beginning of each game session.
- The score SHALL increment by 1 each time Ghosty successfully passes through the gap in a wall pair (i.e., the wall pair's right edge crosses Ghosty's position).
- The current score SHALL be displayed on screen during gameplay (e.g., top-centre).
- The session high score SHALL also be displayed during gameplay.

### FR-07: Session High Score
- The high score SHALL be tracked in memory for the current session only (resets when the application is closed).
- At game over, if the current score exceeds the session high score, the high score SHALL be updated.
- The high score SHALL be visible on the game-over screen and during active gameplay.

### FR-08: Game Over Screen
When gameplay ends (collision detected), the game SHALL:
1. Stop the game loop.
2. Play the `assets/game_over.wav` sound effect.
3. Display a "Game Over" screen showing:
   - "Game Over" heading.
   - Final score.
   - Session high score.
   - "Press R to Restart" prompt.
   - "Press Q to Quit" prompt.
4. On R key press: reset and restart the game (return to start screen or directly to gameplay — start screen preferred).
5. On Q key press: close the application.

### FR-09: Progressive Difficulty
- Scroll speed and/or gap size SHALL adjust dynamically as the score increases.
- Difficulty SHALL scale gradually and continuously (not in fixed steps).
- Suggested scaling: scroll speed increases proportionally with score; gap size decreases proportionally with score, down to a defined minimum gap floor (to keep the game playable).
- Difficulty parameters SHALL be defined as named constants to allow easy tuning.

### FR-10: Audio
- `assets/jump.wav` SHALL play each time the player presses Spacebar (flap sound).
- `assets/game_over.wav` SHALL play on collision/death (game-over sound).
- A looping background music track SHALL play during gameplay.
  - If no background music file is bundled, a simple synthesized or silent track SHALL be used, or the feature gracefully disabled when no background music asset is available.
- Audio failures (missing file, unsupported format) SHALL be handled gracefully — the game SHALL continue to run without audio rather than crashing.

### FR-11: Window and Canvas
- The game window SHALL be 480 × 640 px.
- The window title SHALL be "Flappy Kiro".
- The game SHALL run at a target of 60 frames per second.

---

## Non-Functional Requirements

### NFR-01: Performance
- The game SHALL maintain a stable 60 FPS on a modern desktop machine (mid-range CPU, no GPU requirement).
- Frame time per update-and-draw cycle SHALL not exceed ~16.7 ms under normal gameplay conditions.

### NFR-02: Usability
- The only input required during gameplay SHALL be the Spacebar key.
- Restart and Quit controls on the game-over screen SHALL be clearly labelled.
- The start screen SHALL clearly communicate how to begin.

### NFR-03: Portability
- The game SHALL run on Python 3.9+ with Pygame 2.x installed.
- No operating-system-specific APIs SHALL be used beyond what Pygame abstracts.
- A `requirements.txt` (or equivalent) SHALL list all dependencies with pinned versions.

### NFR-04: Maintainability
- Game configuration constants (gravity, flap velocity, scroll speed range, gap size range, wall spawn interval, FPS) SHALL be defined in a single constants/configuration module.
- Game logic SHALL be separated from rendering code where practical.
- Code SHALL include docstrings and inline comments for non-obvious logic.

### NFR-05: Testability
- Pure game-logic functions (physics calculations, collision detection, score increment, difficulty scaling) SHALL be unit-testable without requiring a running Pygame window.
- Property-based tests SHALL be written using **Hypothesis** for applicable pure functions (partial enforcement: PBT-02, PBT-03, PBT-07, PBT-08, PBT-09).

### NFR-06: Error Handling
- Missing asset files (sprites, sounds) SHALL produce a clear error message on startup rather than a silent crash.
- Audio loading failures SHALL log a warning and disable audio gracefully.

### NFR-07: Dependencies
- All third-party dependencies SHALL use pinned versions (e.g., `pygame==2.6.1`, `hypothesis==6.x.x`) in `requirements.txt`.

---

## Assets

| File | Usage |
|---|---|
| `assets/ghosty.png` | Player sprite (Ghosty) |
| `assets/jump.wav` | Sound effect — Spacebar flap |
| `assets/game_over.wav` | Sound effect — collision/death |
| Background music | Looping track during gameplay (asset TBD or graceful fallback) |

---

## Extension Configuration

| Extension | Status | Decision |
|---|---|---|
| Property-Based Testing | **Enabled (Partial)** | Rules PBT-02, PBT-03, PBT-07, PBT-08, PBT-09 enforced. Applies to pure logic functions. |
| Security Baseline | **Disabled** | Skipped — prototype/experimental project |
| Resiliency Baseline | **Disabled** | Skipped — prototype/experimental project |

---

## Out of Scope

- Multiplayer or networked gameplay
- Persistent leaderboards (high score does not survive application restart)
- Mobile / touch input
- Browser / web deployment
- Level editor or custom wall patterns
- Character selection or unlockables
