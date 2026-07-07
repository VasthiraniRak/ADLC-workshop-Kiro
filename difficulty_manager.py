"""
difficulty_manager.py — Flappy Kiro
Computes scroll speed and gap size as continuous functions of the current score.
No Pygame dependency — fully unit-testable without a display.
"""

import config


class DifficultyManager:
    """
    Maintains current difficulty parameters (scroll speed and wall gap size)
    derived from the player's score.

    Both values scale linearly with score and are clamped to defined bounds
    so the game remains playable at all difficulty levels (FR-09, BR-03, BR-04).
    """

    def __init__(self) -> None:
        """Initialise to starting difficulty values."""
        self._speed: float = config.WALL_SPEED_INITIAL
        self._gap_size: int = config.WALL_GAP_INITIAL

    def reset(self) -> None:
        """
        Reset speed and gap size to initial values.
        Called at the start of each new game.
        """
        self._speed = config.WALL_SPEED_INITIAL
        self._gap_size = config.WALL_GAP_INITIAL

    def update(self, score: int) -> None:
        """
        Recompute scroll speed and gap size from the current score.

        Speed formula:
            speed = WALL_SPEED_INITIAL + score * SPEED_INCREMENT_PER_POINT
            speed clamped to [WALL_SPEED_INITIAL, WALL_SPEED_MAX]  (BR-03)

        Gap formula:
            gap = WALL_GAP_INITIAL - score * GAP_DECREMENT_PER_POINT
            gap clamped to [WALL_GAP_MIN, WALL_GAP_INITIAL]         (BR-04)

        Args:
            score: The current player score (must be >= 0).
        """
        raw_speed = config.WALL_SPEED_INITIAL + score * config.SPEED_INCREMENT_PER_POINT
        self._speed = min(raw_speed, config.WALL_SPEED_MAX)

        raw_gap = config.WALL_GAP_INITIAL - score * config.GAP_DECREMENT_PER_POINT
        self._gap_size = max(raw_gap, config.WALL_GAP_MIN)

    @property
    def speed(self) -> float:
        """Current wall scroll speed in px/s (read-only)."""
        return self._speed

    @property
    def gap_size(self) -> int:
        """Current wall gap height in pixels (read-only)."""
        return self._gap_size
