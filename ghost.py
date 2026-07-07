"""
ghost.py — Flappy Kiro
Player character Ghosty: physics state, sprite rendering with fallback.
"""

import sys
from typing import Optional

import pygame

import config


class Ghost:
    """
    Represents the player's ghost character Ghosty.

    Handles vertical physics (gravity + flap impulse) and rendering.
    Sprite is loaded from config.ASSET_GHOSTY; if the file is missing or
    invalid a filled ellipse is drawn as fallback (BR-10, REL-01).
    """

    def __init__(self, x: int, y: int) -> None:
        """
        Initialise Ghosty at the given position.

        Args:
            x: Fixed horizontal position (px).
            y: Initial vertical centre position (px).
        """
        self._x: float = float(x)
        self._y: float = float(y)
        self._vel_y: float = 0.0
        self._width: int = config.GHOST_WIDTH
        self._height: int = config.GHOST_HEIGHT

        # Attempt sprite load; fall back to None (BR-10)
        self._sprite: Optional[pygame.Surface] = None
        try:
            raw = pygame.image.load(config.ASSET_GHOSTY).convert_alpha()
            self._sprite = pygame.transform.scale(raw, (self._width, self._height))
        except Exception as exc:
            print(
                f"WARNING [Ghost]: Could not load '{config.ASSET_GHOSTY}': {exc}",
                file=sys.stderr,
            )

    # ------------------------------------------------------------------
    # Physics
    # ------------------------------------------------------------------

    def update(self, dt: float) -> None:
        """
        Advance Ghosty's physics by one frame.

        Applies gravity to velocity, then integrates position (BR-11 —
        all movement multiplied by dt for frame-rate independence).

        Args:
            dt: Elapsed time in seconds since the last frame.
        """
        self._vel_y += config.GRAVITY * dt
        self._y += self._vel_y * dt

    def flap(self) -> None:
        """
        Apply an upward velocity impulse (override current vertical velocity).
        Called on Spacebar press during PLAYING state (BR-01).
        """
        self._vel_y = config.FLAP_VELOCITY

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------

    def draw(self, surface: pygame.Surface) -> None:
        """
        Render Ghosty onto the surface.

        Blits the sprite if loaded; draws a filled ellipse otherwise.

        Args:
            surface: Pygame surface to draw onto.
        """
        r = self.rect
        if self._sprite is not None:
            surface.blit(self._sprite, r)
        else:
            pygame.draw.ellipse(surface, config.COLOR_GHOST_FALLBACK, r)

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def rect(self) -> pygame.Rect:
        """
        Axis-aligned bounding rectangle used for collision detection.
        Top-left origin derived from centre position.
        """
        left = int(self._x - self._width // 2)
        top = int(self._y - self._height // 2)
        return pygame.Rect(left, top, self._width, self._height)

    @property
    def x(self) -> float:
        """Ghosty's horizontal position (read-only)."""
        return self._x

    @property
    def y(self) -> float:
        """Ghosty's vertical centre position (read-only)."""
        return self._y

    @property
    def vel_y(self) -> float:
        """Ghosty's current vertical velocity (read-only, for testing)."""
        return self._vel_y
