# NFR Design — Patterns

## Unit: flappy-kiro

---

## Pattern 1: Fixed-Timestep Game Loop (Performance / Frame-Rate Independence)

**Addresses**: PERF-01, PERF-02, BR-11

**Description**: Use Pygame's `Clock.tick(FPS)` to cap frame rate. Obtain delta time (`dt`) from its return value in milliseconds, converted to seconds. Pass `dt` to every physics and movement method.

**Implementation**:

```python
clock = pygame.time.Clock()

while running:
    dt = clock.tick(FPS) / 1000.0  # seconds
    # handle events
    # update(dt)
    # draw()
```

**Rationale**: Decouples game speed from hardware frame rate. Prevents physics from running faster/slower on different machines.

---

## Pattern 2: Graceful Degradation — Audio Fallback (Reliability)

**Addresses**: REL-01 through REL-05, BR-09

**Description**: `AudioManager` wraps all mixer calls in try/except. On any failure it sets `_enabled = False` and logs to `stderr`. All public methods are no-ops when disabled.

**Implementation pattern**:

```python
class AudioManager:
    def __init__(self):
        self._enabled = False
        try:
            pygame.mixer.init()
            self._jump_sfx = pygame.mixer.Sound(config.ASSET_JUMP_SFX)
            self._game_over_sfx = pygame.mixer.Sound(config.ASSET_GAME_OVER_SFX)
            # load BGM ...
            self._enabled = True
        except Exception as e:
            print(f"WARNING: Audio unavailable: {e}", file=sys.stderr)

    def play_jump(self):
        if self._enabled:
            self._jump_sfx.play()
```

**Rationale**: Game continues to function correctly on machines with no audio driver or missing asset files.

---

## Pattern 3: Sprite Fallback Rendering (Reliability)

**Addresses**: REL-01, BR-10

**Description**: `Ghost.__init__` attempts to load `ghosty.png`. On failure it sets `_sprite = None` and logs a warning. `draw()` checks this flag and renders a filled ellipse as fallback.

**Implementation pattern**:

```python
try:
    self._sprite = pygame.image.load(config.ASSET_GHOSTY).convert_alpha()
except Exception as e:
    print(f"WARNING: Could not load {config.ASSET_GHOSTY}: {e}", file=sys.stderr)
    self._sprite = None

def draw(self, surface):
    if self._sprite:
        surface.blit(self._sprite, self.rect)
    else:
        pygame.draw.ellipse(surface, (200, 200, 255), self.rect)
```

---

## Pattern 4: Config Module (Maintainability / Single Source of Truth)

**Addresses**: MAINT-01, MAINT-02

**Description**: All tunable values live in `config.py` as module-level constants. No other module contains numeric literals for game parameters. Modules do `import config` and reference `config.GRAVITY` etc.

**Benefit**: To retune difficulty, audio volume, wall density, or physics — only `config.py` needs editing.

---

## Pattern 5: State Machine (Correctness / Input Routing)

**Addresses**: BR-01, BR-06, BR-13

**Description**: `Game` maintains an explicit `state` variable (`GameState.START`, `PLAYING`, `GAME_OVER`). Input handling and update logic are gated by current state using an enum-based dispatch.

**Implementation pattern**:

```python
from enum import Enum, auto

class GameState(Enum):
    START = auto()
    PLAYING = auto()
    GAME_OVER = auto()
```

**Benefit**: Prevents accidental physics updates during Start/Game-Over screens; makes state transitions explicit and auditable.

---

## Pattern 6: Bounded Object Pool — Wall Pairs (Performance / Memory)

**Addresses**: PERF-03

**Description**: `WallManager` maintains a Python list of active `WallPair` objects. Off-screen pairs are removed each frame (list comprehension filter). The list is bounded by `SCREEN_WIDTH / WALL_SPAWN_INTERVAL` (≈2-3 pairs visible at once).

**Benefit**: Memory is bounded and predictable; no unbounded growth over long sessions.

---

## Pattern 7: Property-Based Testing Strategy (Testability)

**Addresses**: TEST-01 through TEST-06, PBT-03, PBT-07, PBT-08, PBT-09

**Description**: Hypothesis strategies defined in `tests/conftest.py` for domain types. Tests verify invariants across generated inputs. Shrinking enabled by default (Hypothesis default). Seeds logged by Hypothesis on failure.

**Strategies to define in conftest.py**:

```python
from hypothesis import strategies as st

# Non-negative integer score
score_strategy = st.integers(min_value=0, max_value=10_000)

# Frame delta time (realistic range: 1ms to 100ms)
dt_strategy = st.floats(min_value=0.001, max_value=0.1)

# Vertical screen position
y_position_strategy = st.integers(min_value=0, max_value=640)

# Horizontal screen position
x_position_strategy = st.integers(min_value=0, max_value=480)
```

**Invariant tests (PBT-03)**:

```python
@given(score_strategy)
def test_difficulty_speed_bounds(score):
    dm = DifficultyManager()
    dm.update(score)
    assert config.WALL_SPEED_INITIAL <= dm.speed <= config.WALL_SPEED_MAX

@given(score_strategy)
def test_difficulty_gap_bounds(score):
    dm = DifficultyManager()
    dm.update(score)
    assert config.WALL_GAP_MIN <= dm.gap_size <= config.WALL_GAP_INITIAL

@given(st.integers(min_value=0, max_value=1000))
def test_score_never_decreases(n_points):
    sm = ScoreManager()
    sm.add_points(n_points)
    prev = sm.score
    sm.add_points(0)
    assert sm.score >= prev

@given(score_strategy, score_strategy)
def test_high_score_always_gte_score(s1, s2):
    sm = ScoreManager()
    sm.add_points(s1)
    sm.finish_game()
    sm.reset()
    sm.add_points(s2)
    sm.finish_game()
    assert sm.high_score >= s2
```
