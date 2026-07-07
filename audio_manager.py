"""
audio_manager.py — Flappy Kiro
Manages all sound playback with graceful degradation on failure.

Any mixer initialisation failure or missing asset sets enabled=False and
disables all audio for the session. The game continues unaffected (FR-10,
BR-09, REL-02, REL-03, REL-04, REL-05).
"""

import sys
from typing import Optional

import pygame

import config


class AudioManager:
    """
    Wraps pygame.mixer and provides named methods for all game sounds.

    If pygame.mixer fails to initialise, or any required audio asset is
    missing or unloadable, the manager sets _enabled=False and becomes
    a no-op for all playback methods. A WARNING is printed to stderr.
    """

    def __init__(self) -> None:
        """
        Initialise the mixer and attempt to load all audio assets.
        Sets _enabled=False on any failure.
        """
        self._enabled: bool = False
        self._jump_sfx: Optional[pygame.mixer.Sound] = None
        self._game_over_sfx: Optional[pygame.mixer.Sound] = None
        self._bgm_loaded: bool = False

        try:
            pygame.mixer.init()
        except Exception as exc:
            print(
                f"WARNING [AudioManager]: pygame.mixer init failed: {exc}",
                file=sys.stderr,
            )
            return

        # Load jump SFX
        try:
            self._jump_sfx = pygame.mixer.Sound(config.ASSET_JUMP_SFX)
        except Exception as exc:
            print(
                f"WARNING [AudioManager]: Could not load '{config.ASSET_JUMP_SFX}': {exc}",
                file=sys.stderr,
            )

        # Load game-over SFX
        try:
            self._game_over_sfx = pygame.mixer.Sound(config.ASSET_GAME_OVER_SFX)
        except Exception as exc:
            print(
                f"WARNING [AudioManager]: Could not load '{config.ASSET_GAME_OVER_SFX}': {exc}",
                file=sys.stderr,
            )

        # Load BGM (optional — failure is non-fatal even to SFX, REL-05)
        try:
            pygame.mixer.music.load(config.ASSET_BGM)
            self._bgm_loaded = True
        except Exception as exc:
            print(
                f"WARNING [AudioManager]: Could not load BGM '{config.ASSET_BGM}': {exc}",
                file=sys.stderr,
            )

        # Audio is enabled if at least the mixer initialised.
        # Individual assets may still be None (handled per method below).
        self._enabled = True

    # ------------------------------------------------------------------
    # Playback methods (all no-ops when disabled or asset unavailable)
    # ------------------------------------------------------------------

    def play_jump(self) -> None:
        """Play the jump sound effect once."""
        if self._enabled and self._jump_sfx is not None:
            try:
                self._jump_sfx.play()
            except Exception:
                pass

    def play_game_over(self) -> None:
        """Play the game-over sound effect once."""
        if self._enabled and self._game_over_sfx is not None:
            try:
                self._game_over_sfx.play()
            except Exception:
                pass

    def start_bgm(self) -> None:
        """Start the background music track looping indefinitely."""
        if self._enabled and self._bgm_loaded:
            try:
                pygame.mixer.music.play(loops=-1)
            except Exception:
                pass

    def stop_bgm(self) -> None:
        """Stop background music playback."""
        if self._enabled:
            try:
                pygame.mixer.music.stop()
            except Exception:
                pass

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def enabled(self) -> bool:
        """True if the mixer initialised successfully (read-only)."""
        return self._enabled
