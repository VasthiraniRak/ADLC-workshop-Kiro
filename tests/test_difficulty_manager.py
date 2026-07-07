"""
test_difficulty_manager.py — Unit and property-based tests for DifficultyManager.
"""

import config
from difficulty_manager import DifficultyManager
from hypothesis import given
from tests.conftest import score_strategy


# ---------------------------------------------------------------------------
# Example-based unit tests
# ---------------------------------------------------------------------------

class TestDifficultyManagerInit:
    def test_initial_speed(self):
        dm = DifficultyManager()
        assert dm.speed == config.WALL_SPEED_INITIAL

    def test_initial_gap_size(self):
        dm = DifficultyManager()
        assert dm.gap_size == config.WALL_GAP_INITIAL


class TestDifficultyManagerReset:
    def test_reset_restores_initial_speed(self):
        dm = DifficultyManager()
        dm.update(100)
        dm.reset()
        assert dm.speed == config.WALL_SPEED_INITIAL

    def test_reset_restores_initial_gap(self):
        dm = DifficultyManager()
        dm.update(100)
        dm.reset()
        assert dm.gap_size == config.WALL_GAP_INITIAL


class TestDifficultyManagerUpdate:
    def test_speed_increases_with_score(self):
        dm = DifficultyManager()
        dm.update(0)
        speed_at_zero = dm.speed
        dm.update(10)
        assert dm.speed > speed_at_zero

    def test_gap_decreases_with_score(self):
        dm = DifficultyManager()
        dm.update(0)
        gap_at_zero = dm.gap_size
        dm.update(10)
        assert dm.gap_size < gap_at_zero

    def test_speed_clamped_at_max(self):
        """Speed must not exceed WALL_SPEED_MAX regardless of score (BR-03)."""
        dm = DifficultyManager()
        dm.update(100_000)
        assert dm.speed == config.WALL_SPEED_MAX

    def test_gap_clamped_at_min(self):
        """Gap must not go below WALL_GAP_MIN regardless of score (BR-04)."""
        dm = DifficultyManager()
        dm.update(100_000)
        assert dm.gap_size == config.WALL_GAP_MIN

    def test_speed_at_score_zero_equals_initial(self):
        dm = DifficultyManager()
        dm.update(0)
        assert dm.speed == config.WALL_SPEED_INITIAL

    def test_gap_at_score_zero_equals_initial(self):
        dm = DifficultyManager()
        dm.update(0)
        assert dm.gap_size == config.WALL_GAP_INITIAL

    def test_speed_formula_known_value(self):
        """Verify speed formula for a known score value."""
        dm = DifficultyManager()
        dm.update(10)
        expected = min(
            config.WALL_SPEED_INITIAL + 10 * config.SPEED_INCREMENT_PER_POINT,
            config.WALL_SPEED_MAX,
        )
        assert dm.speed == expected

    def test_gap_formula_known_value(self):
        """Verify gap formula for a known score value."""
        dm = DifficultyManager()
        dm.update(10)
        expected = max(
            config.WALL_GAP_INITIAL - 10 * config.GAP_DECREMENT_PER_POINT,
            config.WALL_GAP_MIN,
        )
        assert dm.gap_size == expected


# ---------------------------------------------------------------------------
# Property-based tests (PBT-03 — Invariant Properties)
# ---------------------------------------------------------------------------

class TestDifficultyManagerPBT:

    @given(score_strategy)
    def test_speed_always_within_bounds(self, score):
        """Speed must always be in [WALL_SPEED_INITIAL, WALL_SPEED_MAX] (BR-03)."""
        dm = DifficultyManager()
        dm.update(score)
        assert config.WALL_SPEED_INITIAL <= dm.speed <= config.WALL_SPEED_MAX

    @given(score_strategy)
    def test_gap_always_within_bounds(self, score):
        """Gap must always be in [WALL_GAP_MIN, WALL_GAP_INITIAL] (BR-04)."""
        dm = DifficultyManager()
        dm.update(score)
        assert config.WALL_GAP_MIN <= dm.gap_size <= config.WALL_GAP_INITIAL

    @given(score_strategy)
    def test_speed_matches_formula(self, score):
        """Speed must exactly match the clamped linear formula for any score."""
        dm = DifficultyManager()
        dm.update(score)
        expected = min(
            config.WALL_SPEED_INITIAL + score * config.SPEED_INCREMENT_PER_POINT,
            config.WALL_SPEED_MAX,
        )
        assert dm.speed == expected

    @given(score_strategy)
    def test_gap_matches_formula(self, score):
        """Gap must exactly match the clamped linear formula for any score."""
        dm = DifficultyManager()
        dm.update(score)
        expected = max(
            config.WALL_GAP_INITIAL - score * config.GAP_DECREMENT_PER_POINT,
            config.WALL_GAP_MIN,
        )
        assert dm.gap_size == expected
