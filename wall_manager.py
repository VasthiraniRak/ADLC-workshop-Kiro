"""
wall_manager.py — Flappy Kiro
Manages the lifecycle and scrolling movement of wall pairs.
"""

import random
from dataclasses import dataclass, field
from typing import List

import pygame

import config


@dataclass
class WallPair:
    """
    A single pair of wall segments (top + bottom) with a gap.

    Attributes:
        x:        Left edge of both segments (float for smooth sub-pixel movement).
        gap_top:  Y coordinate of the top of the gap.
        gap_size: Height of the gap in pixels.
        passed:   True once Ghosty has cleared this pair (prevents double-scoring).
    """
    x: float
    gap_top: int
    gap_size: int
    passed: bool = False

    @property
    def top_rect(self) -> pygame.Rect:
        """Rectangle for the upper wall segment."""
        return pygame.Rect(int(self.x), 0, config.WALL_WIDTH, self.gap_top)

    @property
    def bottom_rect(self) -> pygame.Rect:
        """Rectangle for the lower wall segment."""
        bottom_y = self.gap_top + self.gap_size
        return pygame.Rect(
            int(self.x),
            bottom_y,
            config.WALL_WIDTH,
            config.SCREEN_HEIGHT - bottom_y,
        )

    @property
    def right_edge(self) -> float:
        """X coordinate of the right edge of this wall pair."""
        return self.x + config.WALL_WIDTH


class WallManager:
    """
    Manages all active wall pairs: spawning, scrolling, culling, and scoring.

    Walls scroll from right to left. A new pair is spawned once the previous
    rightmost pair has moved far enough left. Off-screen pairs are removed
    each frame to keep memory bounded (PERF-03).
    """

    def __init__(self) -> None:
        """Initialise with an empty wall list."""
        self._walls: List[WallPair] = []
        # Tracks the x position at which the next wall should spawn.
        self._next_spawn_x: float = float(config.SCREEN_WIDTH) + config.WALL_SPAWN_INTERVAL

    def reset(self) -> None:
        """
        Clear all walls and reset spawn tracking.
        Called at the start of each new game.
        """
        self._walls = []
        self._next_spawn_x = float(config.SCREEN_WIDTH) + config.WALL_SPAWN_INTERVAL

    def update(self, dt: float, speed: float, gap_size: int) -> None:
        """
        Advance all walls by one frame.

        Steps:
          1. Scroll all walls left by speed * dt (BR-11 — dt-based movement).
          2. Spawn a new wall pair if the spawn threshold has been crossed.
          3. Cull wall pairs that have fully scrolled off the left edge (BR-12).

        Args:
            dt:       Frame delta in seconds.
            speed:    Current scroll speed in px/s.
            gap_size: Current gap height in pixels.
        """
        # 1. Scroll
        for wall in self._walls:
            wall.x -= speed * dt

        # Update next spawn threshold (moves with the wall it tracks)
        # We spawn when there are no walls or the last wall has scrolled
        # WALL_SPAWN_INTERVAL pixels from the right edge.
        if not self._walls or self._walls[-1].x <= config.SCREEN_WIDTH - config.WALL_SPAWN_INTERVAL:
            self._spawn(gap_size)

        # 3. Cull off-screen walls
        self._walls = [w for w in self._walls if w.right_edge > 0]

    def _spawn(self, gap_size: int) -> None:
        """
        Spawn a new wall pair at the right edge of the screen with a random gap.

        Gap top is randomised within safe margins (BR-05).

        Args:
            gap_size: Height of the gap in pixels.
        """
        min_gap_top = config.GAP_MARGIN
        max_gap_top = config.SCREEN_HEIGHT - gap_size - config.GAP_MARGIN
        if max_gap_top <= min_gap_top:
            # Defensive: gap too large for margins, centre it
            gap_top = (config.SCREEN_HEIGHT - gap_size) // 2
        else:
            gap_top = random.randint(min_gap_top, max_gap_top)

        self._walls.append(WallPair(
            x=float(config.SCREEN_WIDTH),
            gap_top=gap_top,
            gap_size=gap_size,
        ))

    def draw(self, surface: pygame.Surface) -> None:
        """
        Render all active wall pairs as solid-colour rectangles.

        Args:
            surface: Pygame surface to draw onto.
        """
        for wall in self._walls:
            pygame.draw.rect(surface, config.COLOR_WALL, wall.top_rect)
            pygame.draw.rect(surface, config.COLOR_WALL, wall.bottom_rect)

    def get_wall_rects(self) -> List[pygame.Rect]:
        """
        Return a flat list of all wall collision rectangles (top + bottom for
        every active wall pair).

        Returns:
            List of pygame.Rect objects for collision detection.
        """
        rects = []
        for wall in self._walls:
            rects.append(wall.top_rect)
            rects.append(wall.bottom_rect)
        return rects

    def get_newly_passed(self, ghost_x: float) -> int:
        """
        Detect and mark wall pairs that Ghosty has just cleared this frame.

        A wall pair is considered passed when its right edge has crossed
        behind ghost_x for the first time (BR-02 — single pass scoring).

        Args:
            ghost_x: Ghosty's current horizontal position.

        Returns:
            Number of wall pairs newly passed this frame (0 or 1 in practice).
        """
        count = 0
        for wall in self._walls:
            if not wall.passed and wall.right_edge < ghost_x:
                wall.passed = True
                count += 1
        return count
