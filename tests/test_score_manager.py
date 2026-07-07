"""
test_score_manager.py — Unit and property-based tests for ScoreManager.
"""

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from score_manager import ScoreManager
from tests.conftest import score_strategy, points_strategy


# ---------------------------------------------------------------------------
# Example-based unit tests
# ---------------------------------------------------------------------------

class TestScoreManagerInit:
    def test_initial_score_is_zero(self):
        sm = ScoreManager()
        assert sm.score == 0

    def test_initial_high_score_is_zero(self):
        sm = ScoreManager()
        assert sm.high_score == 0


class TestScoreManagerAddPoints:
    def test_add_points_increases_score(self):
        sm = ScoreManager()
        sm.add_points(1)
        assert sm.score == 1

    def test_add_multiple_points(self):
        sm = ScoreManager()
        sm.add_points(5)
        sm.add_points(3)
        assert sm.score == 8

    def test_add_zero_points_no_change(self):
        sm = ScoreManager()
        sm.add_points(5)
        sm.add_points(0)
        assert sm.score == 5

    def test_add_negative_points_ignored(self):
        """Negative point values must not decrease the score (BR invariant)."""
        sm = ScoreManager()
        sm.add_points(10)
        sm.add_points(-3)
        assert sm.score == 10


class TestScoreManagerReset:
    def test_reset_clears_score(self):
        sm = ScoreManager()
        sm.add_points(42)
        sm.reset()
        assert sm.score == 0

    def test_reset_preserves_high_score(self):
        """High score must survive a game reset (BR-14)."""
        sm = ScoreManager()
        sm.add_points(15)
        sm.finish_game()
        sm.reset()
        assert sm.high_score == 15

    def test_reset_then_score_starts_from_zero(self):
        sm = ScoreManager()
        sm.add_points(10)
        sm.reset()
        sm.add_points(3)
        assert sm.score == 3


class TestScoreManagerFinishGame:
    def test_finish_game_updates_high_score_when_higher(self):
        sm = ScoreManager()
        sm.add_points(20)
        sm.finish_game()
        assert sm.high_score == 20

    def test_finish_game_does_not_update_on_tie(self):
        """Ties do NOT update the high score (BR-08)."""
        sm = ScoreManager()
        sm.add_points(10)
        sm.finish_game()
        sm.reset()
        sm.add_points(10)
        sm.finish_game()
        assert sm.high_score == 10  # unchanged (was already 10)

    def test_finish_game_does_not_update_when_lower(self):
        sm = ScoreManager()
        sm.add_points(20)
        sm.finish_game()
        sm.reset()
        sm.add_points(5)
        sm.finish_game()
        assert sm.high_score == 20

    def test_high_score_persists_across_multiple_games(self):
        sm = ScoreManager()
        sm.add_points(7)
        sm.finish_game()
        sm.reset()
        sm.add_points(3)
        sm.finish_game()
        sm.reset()
        sm.add_points(10)
        sm.finish_game()
        assert sm.high_score == 10


# ---------------------------------------------------------------------------
# Property-based tests (PBT-03 — Invariant Properties)
# ---------------------------------------------------------------------------

class TestScoreManagerPBT:

    @given(points_strategy)
    def test_score_never_decreases_after_add(self, n):
        """Score must never decrease when adding non-negative points."""
        sm = ScoreManager()
        sm.add_points(10)
        before = sm.score
        sm.add_points(n)
        assert sm.score >= before

    @given(score_strategy)
    def test_high_score_gte_score_after_finish_game(self, n):
        """high_score >= score must always hold after finish_game()."""
        sm = ScoreManager()
        sm.add_points(n)
        sm.finish_game()
        assert sm.high_score >= sm.score

    @given(score_strategy, score_strategy)
    def test_high_score_is_max_of_games(self, s1, s2):
        """High score equals the maximum of all games played this session."""
        sm = ScoreManager()
        sm.add_points(s1)
        sm.finish_game()
        sm.reset()
        sm.add_points(s2)
        sm.finish_game()
        assert sm.high_score == max(s1, s2)

    @given(points_strategy)
    def test_reset_always_gives_zero_score(self, n):
        """After reset(), score is always 0 regardless of prior state."""
        sm = ScoreManager()
        sm.add_points(n)
        sm.reset()
        assert sm.score == 0

    @given(score_strategy)
    def test_high_score_monotonically_non_decreasing(self, s):
        """high_score must never decrease across successive finish_game calls."""
        sm = ScoreManager()
        sm.add_points(s)
        sm.finish_game()
        prev_high = sm.high_score
        sm.reset()
        sm.finish_game()  # score is 0; high score should not change
        assert sm.high_score >= prev_high
