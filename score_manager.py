"""
score_manager.py — Flappy Kiro
Tracks current game score and session-only high score.
No Pygame dependency — fully unit-testable without a display.
"""


class ScoreManager:
    """
    Manages the current score and session high score.

    The high score persists for the lifetime of the application process only.
    It is never written to disk (FR-07).
    """

    def __init__(self) -> None:
        """Initialise score and high score to zero."""
        self._score: int = 0
        self._high_score: int = 0

    def reset(self) -> None:
        """
        Reset the current score to zero for a new game.
        The session high score is preserved (BR-14).
        """
        self._score = 0

    def add_points(self, n: int) -> None:
        """
        Add n points to the current score.

        Args:
            n: Number of points to add. Negative values are ignored (score
               must never decrease — BR invariant).
        """
        if n > 0:
            self._score += n

    def finish_game(self) -> None:
        """
        Called when a game ends. Updates the high score if the current score
        exceeds it (BR-08: ties do NOT update the high score).
        """
        if self._score > self._high_score:
            self._high_score = self._score

    @property
    def score(self) -> int:
        """Current game score (read-only)."""
        return self._score

    @property
    def high_score(self) -> int:
        """Session high score (read-only)."""
        return self._high_score
