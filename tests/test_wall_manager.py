"""
test_wall_manager.py — Unit and property-based tests for WallManager.
"""

import os
import pygame
import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

import config
from wall_manager import WallManager, WallPair
from tests.conftest import gap_size_strategy, dt_strategy, score_strategy


# ---------------------------------------------------------------------------
# Minimal Pygame initialisation (no display)
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def pygame_no_display():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    pygame.init()
    yield
    pygame.quit()


# ---------------------------------------------------------------------------
# Helper: advance WallManager enough frames to guarantee a spawn
# ---------------------------------------------------------------------------

def tick_until_spawn(wm: WallManager, n: int = 5) -> None:
    """Run n update steps to trigger the initial wall spawn."""
    for _ in range(n):
        wm.update(0.016, config.WALL_SPEED_INITIAL, config.WALL_GAP_INITIAL)


# ---------------------------------------------------------------------------
# Initialisation and Reset
# ---------------------------------------------------------------------------

class TestWallManagerInit:
    def test_initially_no_walls(self):
        wm = WallManager()
        assert wm.get_wall_rects() == []

    def test_reset_clears_walls(self):
        wm = WallManager()
        tick_until_spawn(wm)
        wm.reset()
        assert wm.get_wall_rects() == []


# ---------------------------------------------------------------------------
# Spawning
# ---------------------------------------------------------------------------

class TestWallManagerSpawn:
    def test_wall_spawns_on_first_update(self):
        """A wall pair should be spawned on the first update call."""
        wm = WallManager()
        wm.update(0.016, config.WALL_SPEED_INITIAL, config.WALL_GAP_INITIAL)
        assert len(wm.get_wall_rects()) > 0

    def test_spawned_wall_has_two_rects(self):
        """Each wall pair provides exactly 2 rects (top + bottom)."""
        wm = WallManager()
        tick_until_spawn(wm)
        rects = wm.get_wall_rects()
        # Should be a multiple of 2 (one pair = 2 rects)
        assert len(rects) % 2 == 0

    def test_gap_top_within_bounds(self):
        """Gap top must be placed within safe margins (BR-05)."""
        wm = WallManager()
        wm.update(0.016, config.WALL_SPEED_INITIAL, config.WALL_GAP_INITIAL)
        # Access internal walls directly
        for wall in wm._walls:
            assert wall.gap_top >= config.GAP_MARGIN
            assert wall.gap_top <= config.SCREEN_HEIGHT - wall.gap_size - config.GAP_MARGIN


# ---------------------------------------------------------------------------
# Scrolling
# ---------------------------------------------------------------------------

class TestWallManagerScrolling:
    def test_walls_scroll_left(self):
        """After an update, wall x should decrease."""
        wm = WallManager()
        wm.update(0.016, config.WALL_SPEED_INITIAL, config.WALL_GAP_INITIAL)
        initial_x = wm._walls[0].x if wm._walls else None
        if initial_x is not None:
            wm.update(0.016, config.WALL_SPEED_INITIAL, config.WALL_GAP_INITIAL)
            # x should decrease (moved left)
            assert wm._walls[0].x < initial_x or len(wm._walls) > 1


# ---------------------------------------------------------------------------
# Culling
# ---------------------------------------------------------------------------

class TestWallManagerCulling:
    def test_offscreen_walls_are_removed(self):
        """Walls past the left edge must be culled (BR-12)."""
        wm = WallManager()
        # Manually place a wall fully off-screen
        wm._walls.append(WallPair(x=-config.WALL_WIDTH - 10, gap_top=100, gap_size=180))
        wm.update(0.016, config.WALL_SPEED_INITIAL, config.WALL_GAP_INITIAL)
        # The manually placed wall should be culled
        for wall in wm._walls:
            assert wall.right_edge > 0


# ---------------------------------------------------------------------------
# Pass detection and scoring
# ---------------------------------------------------------------------------

class TestWallManagerPassDetection:
    def test_newly_passed_returns_zero_when_no_walls(self):
        wm = WallManager()
        assert wm.get_newly_passed(200.0) == 0

    def test_wall_scored_when_right_edge_behind_ghost(self):
        """A wall pair whose right edge is behind ghost_x should score 1."""
        wm = WallManager()
        # Place a wall fully to the left of ghost
        ghost_x = 200.0
        wm._walls.append(WallPair(x=ghost_x - config.WALL_WIDTH - 10, gap_top=100, gap_size=180))
        assert wm.get_newly_passed(ghost_x) == 1

    def test_wall_not_scored_twice(self):
        """Each wall pair can only score once (BR-02)."""
        wm = WallManager()
        ghost_x = 200.0
        wm._walls.append(WallPair(x=ghost_x - config.WALL_WIDTH - 10, gap_top=100, gap_size=180))
        first = wm.get_newly_passed(ghost_x)
        second = wm.get_newly_passed(ghost_x)
        assert first == 1
        assert second == 0  # already marked passed

    def test_wall_not_scored_before_cleared(self):
        """A wall still in front of ghost_x should not score."""
        wm = WallManager()
        ghost_x = 100.0
        # Wall starts ahead of ghost
        wm._walls.append(WallPair(x=float(config.SCREEN_WIDTH), gap_top=100, gap_size=180))
        assert wm.get_newly_passed(ghost_x) == 0

    def test_total_score_across_multiple_walls(self):
        """Multiple walls can each award exactly 1 point."""
        wm = WallManager()
        ghost_x = 300.0
        for i in range(3):
            wm._walls.append(WallPair(x=ghost_x - config.WALL_WIDTH - (i + 1) * 50,
                                       gap_top=100, gap_size=180))
        total = wm.get_newly_passed(ghost_x)
        assert total == 3


# ---------------------------------------------------------------------------
# Property-based tests (PBT-03 — Invariant Properties)
# ---------------------------------------------------------------------------

class TestWallManagerPBT:

    @given(gap_size_strategy)
    def test_gap_top_always_in_bounds_for_any_gap_size(self, gap_size):
        """Gap top must be within margins for any valid gap size (BR-05)."""
        wm = WallManager()
        # Spawn a wall with this gap size
        wm._spawn(gap_size)
        for wall in wm._walls:
            assert wall.gap_top >= config.GAP_MARGIN
            max_top = config.SCREEN_HEIGHT - gap_size - config.GAP_MARGIN
            if max_top > config.GAP_MARGIN:
                assert wall.gap_top <= max_top

    @given(st.integers(min_value=1, max_value=20))
    def test_pass_count_never_exceeds_wall_count(self, n_walls):
        """Total points awarded must never exceed number of wall pairs (BR-02)."""
        wm = WallManager()
        ghost_x = 300.0
        for i in range(n_walls):
            wm._walls.append(WallPair(
                x=ghost_x - config.WALL_WIDTH - (i + 1) * 30,
                gap_top=100,
                gap_size=180,
            ))
        first_pass = wm.get_newly_passed(ghost_x)
        second_pass = wm.get_newly_passed(ghost_x)
        assert first_pass == n_walls
        assert second_pass == 0  # no new passes second time
