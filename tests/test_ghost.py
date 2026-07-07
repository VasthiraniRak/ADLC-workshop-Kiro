"""
test_ghost.py — Unit tests for Ghost physics.

Pygame display is NOT initialised in these tests.
Ghost.draw() is not tested here (requires display); covered by smoke test in Build & Test.
"""

import os
import sys

import pygame
import pytest

import config
from ghost import Ghost
from hypothesis import given
from tests.conftest import dt_strategy


# ---------------------------------------------------------------------------
# Minimal Pygame initialisation (no display window)
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def pygame_no_display():
    """Initialise only pygame core (no display) so Ghost can be instantiated."""
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    pygame.init()
    yield
    pygame.quit()


def make_ghost() -> Ghost:
    """Return a Ghost at the default starting position."""
    return Ghost(config.GHOST_START_X, config.GHOST_START_Y)


# ---------------------------------------------------------------------------
# Initialisation
# ---------------------------------------------------------------------------

class TestGhostInit:
    def test_initial_velocity_is_zero(self):
        g = make_ghost()
        assert g.vel_y == 0.0

    def test_initial_x_position(self):
        g = make_ghost()
        assert g.x == float(config.GHOST_START_X)

    def test_initial_y_position(self):
        g = make_ghost()
        assert g.y == float(config.GHOST_START_Y)

    def test_rect_width(self):
        g = make_ghost()
        assert g.rect.width == config.GHOST_WIDTH

    def test_rect_height(self):
        g = make_ghost()
        assert g.rect.height == config.GHOST_HEIGHT


# ---------------------------------------------------------------------------
# Physics: gravity
# ---------------------------------------------------------------------------

class TestGhostGravity:
    def test_gravity_increases_vel_y(self):
        """Gravity must increase vel_y (downward) each frame."""
        g = make_ghost()
        g.update(1.0 / 60.0)
        assert g.vel_y > 0.0

    def test_gravity_moves_y_downward(self):
        """After one frame with zero initial velocity, y must increase."""
        g = make_ghost()
        initial_y = g.y
        g.update(1.0 / 60.0)
        assert g.y > initial_y

    def test_vel_y_accumulates_over_frames(self):
        """Without a flap, vel_y should keep growing each frame."""
        g = make_ghost()
        g.update(1.0 / 60.0)
        v1 = g.vel_y
        g.update(1.0 / 60.0)
        v2 = g.vel_y
        assert v2 > v1

    def test_position_integrates_velocity(self):
        """y should change by approximately vel_y * dt."""
        g = make_ghost()
        dt = 0.05
        # One update step — check that movement is in right direction
        g.update(dt)
        assert g.y > float(config.GHOST_START_Y)


# ---------------------------------------------------------------------------
# Physics: flap
# ---------------------------------------------------------------------------

class TestGhostFlap:
    def test_flap_sets_negative_velocity(self):
        """Flap must set vel_y to FLAP_VELOCITY (upward = negative)."""
        g = make_ghost()
        g.flap()
        assert g.vel_y == config.FLAP_VELOCITY

    def test_flap_overrides_current_velocity(self):
        """Flap must override any existing downward velocity."""
        g = make_ghost()
        g.update(0.5)  # build up downward velocity
        assert g.vel_y > 0
        g.flap()
        assert g.vel_y == config.FLAP_VELOCITY

    def test_flap_causes_upward_movement(self):
        """After flap, the next update should move y upward."""
        g = make_ghost()
        g.flap()
        y_before = g.y
        g.update(1.0 / 60.0)
        assert g.y < y_before

    def test_flap_velocity_is_negative(self):
        """FLAP_VELOCITY constant must be negative (upward direction)."""
        assert config.FLAP_VELOCITY < 0.0


# ---------------------------------------------------------------------------
# Rect / bounding box
# ---------------------------------------------------------------------------

class TestGhostRect:
    def test_rect_is_pygame_rect(self):
        g = make_ghost()
        assert isinstance(g.rect, pygame.Rect)

    def test_rect_centre_approximately_equals_position(self):
        """Rect centre should be close to (x, y) within rounding."""
        g = make_ghost()
        r = g.rect
        assert abs(r.centerx - config.GHOST_START_X) <= 1
        assert abs(r.centery - config.GHOST_START_Y) <= 1

    def test_rect_updates_after_movement(self):
        """rect must reflect the updated y position after physics update."""
        g = make_ghost()
        old_top = g.rect.top
        g.update(0.1)
        assert g.rect.top > old_top


# ---------------------------------------------------------------------------
# Property-based tests (PBT-03 — invariants)
# ---------------------------------------------------------------------------

class TestGhostPBT:

    @given(dt_strategy)
    def test_gravity_always_increases_vel_y(self, dt):
        """vel_y must increase (more downward) after every update without flap."""
        g = make_ghost()
        before = g.vel_y
        g.update(dt)
        assert g.vel_y > before

    @given(dt_strategy)
    def test_positive_vel_y_means_downward_movement(self, dt):
        """When vel_y > 0 at start of update, y must increase."""
        g = make_ghost()
        g.update(dt)  # ensure vel_y > 0 via gravity
        y_before = g.y
        if g.vel_y > 0:
            g.update(dt)
            assert g.y > y_before
