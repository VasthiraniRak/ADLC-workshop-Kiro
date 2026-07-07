# Tech Stack Decisions — flappy-kiro

---

## Runtime

| Decision | Choice | Rationale |
|---|---|---|
| Language | Python 3.9+ | Specified in requirements; widely available, cross-platform |
| Game framework | Pygame 2.x | Specified in requirements; provides display, input, sound, clock |
| Entry point | `python main.py` | Standard Python convention |

---

## Dependencies (pinned)

| Package | Version | Purpose |
|---|---|---|
| `pygame` | `2.6.1` | Game window, rendering, input, audio, clock |
| `pytest` | `8.3.5` | Test runner |
| `hypothesis` | `6.135.26` | Property-based testing (partial enforcement) |

All versions pinned in `requirements.txt`. No open-range specifiers (`>=`, `~=`) permitted (NFR: PORT-04).

---

## Testing Stack

| Tool | Role |
|---|---|
| `pytest` | Test discovery, execution, assertions |
| `Hypothesis` | PBT strategies and property tests |
| `unittest.mock` | Mocking Pygame mixer and display in unit tests |
| `conftest.py` | Shared Hypothesis strategies for domain types (score, dt, positions) |

### Hypothesis Configuration

```ini
# pytest.ini or pyproject.toml [tool.pytest.ini_options]
[hypothesis]
max_examples = 200
deriving = new_from_default
```

Seed logging: Hypothesis logs the seed on failure automatically. CI must capture stdout/stderr.

---

## No Additional Dependencies

The following are deliberately excluded:

| Tool | Reason for Exclusion |
|---|---|
| Database / ORM | No persistence — session-only high score |
| Networking library | No network features |
| Dependency injection | Direct instantiation appropriate at this scale |
| Asset pipeline | PNG and WAV assets loaded directly by Pygame |
| Packaging tool | `requirements.txt` sufficient; no PyPI publishing needed |

---

## PBT Enforcement Mode

**Mode**: Partial (PBT-02, 03, 07, 08, 09 enforced as blocking constraints)

| Rule | Applies To |
|---|---|
| PBT-02 (Round-trip) | N/A — no serialization/deserialization in this project |
| PBT-03 (Invariant) | DifficultyManager bounds, ScoreManager monotonicity, gap position bounds, collision pass-count |
| PBT-07 (Generator Quality) | Domain generators for score (int ≥ 0), dt (float 0.001..0.1), positions |
| PBT-08 (Shrinking + Reproducibility) | All PBT tests — Hypothesis default shrinking enabled, seed logged on failure |
| PBT-09 (Framework Selection) | **Hypothesis** selected and documented here |

PBT-02 is N/A for this project (no serialization round-trips exist).
