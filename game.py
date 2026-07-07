"""
game.py — Flappy Kiro
Top-level game orchestrator. Owns the main loop and state machine.
"""

import sys
from enum import Enum, auto

import pygame

import config
from audio_manager import AudioManager
from difficulty_manager import DifficultyManager
from ghost import Ghost
from score_manager import ScoreManager
from screen_manager import ScreenManager
from wall_manager import WallManager


class GameState(Enum):
    """Game state machine states."""
    START = auto()
    PLAYING = auto()
    GAME_OVER = auto()


class Game:
    """
    Orchestrates all game components and drives the main game loop.

    State machine:
        START ──(Space)──> PLAYING ──(collision)──> GAME_OVER
          ^                                               |
          └──────────────(R pressed)──────────────────────┘
                              (Q pressed) ──> EXIT
    """

    def __init__(self) -> None:
        """Initialise Pygame, create window, and instantiate all components."""
        pygame.init()
        self._screen = pygame.display.set_mode(
            (config.SCREEN_WIDTH, config.SCREEN_HEIGHT)
        )
        pygame.display.set_caption(config.WINDOW_TITLE)
        self._clock = pygame.time.Clock()

        # Game components
        self._score_manager = ScoreManager()
        self._difficulty_manager = DifficultyManager()
        self._ghost = Ghost(config.GHOST_START_X, config.GHOST_START_Y)
        self._wall_manager = WallManager()
        self._audio_manager = AudioManager()
        self._screen_manager = ScreenManager(self._screen, self._score_manager)

        self._state: GameState = GameState.START

    # ------------------------------------------------------------------
    # Public entry point
    # ------------------------------------------------------------------

    def run(self) -> None:
        """
        Enter the main game loop. Blocks until the user quits.
        Each iteration: process events → update → draw → tick clock.
        """
        while True:
            dt = self._clock.tick(config.FPS) / 1000.0  # seconds

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self._quit()
                self._handle_input(event)

            self._update(dt)
            self._draw()
            pygame.display.flip()

    # ------------------------------------------------------------------
    # Input handling
    # ------------------------------------------------------------------

    def _handle_input(self, event: pygame.event.Event) -> None:
        """
        Route input events to the correct handler based on current state.

        START state    : Space → begin game
        PLAYING state  : Space → flap
        GAME_OVER state: R → restart, Q → quit
        """
        if event.type != pygame.KEYDOWN:
            return

        if self._state == GameState.START:
            if event.key == pygame.K_SPACE:
                self._reset()
                self._state = GameState.PLAYING
                self._audio_manager.start_bgm()

        elif self._state == GameState.PLAYING:
            if event.key == pygame.K_SPACE:
                self._ghost.flap()
                self._audio_manager.play_jump()

        elif self._state == GameState.GAME_OVER:
            if event.key == pygame.K_r:
                self._state = GameState.START
            elif event.key == pygame.K_q:
                self._quit()

    # ------------------------------------------------------------------
    # Update
    # ------------------------------------------------------------------

    def _update(self, dt: float) -> None:
        """
        Advance game state by one frame.
        Only runs during PLAYING state (BR-06).

        Args:
            dt: Elapsed time in seconds since last frame.
        """
        if self._state != GameState.PLAYING:
            return

        # 1. Physics
        self._ghost.update(dt)

        # 2. Walls (scroll, spawn, cull)
        self._wall_manager.update(
            dt,
            self._difficulty_manager.speed,
            self._difficulty_manager.gap_size,
        )

        # 3. Scoring — award points for newly cleared walls
        points = self._wall_manager.get_newly_passed(self._ghost.x)
        if points:
            self._score_manager.add_points(points)

        # 4. Difficulty — recompute speed/gap from updated score
        self._difficulty_manager.update(self._score_manager.score)

        # 5. Collision detection (BR-06)
        if self._check_collisions():
            self._score_manager.finish_game()
            self._audio_manager.stop_bgm()
            self._audio_manager.play_game_over()
            self._state = GameState.GAME_OVER

    # ------------------------------------------------------------------
    # Collision detection (FR-05)
    # ------------------------------------------------------------------

    def _check_collisions(self) -> bool:
        """
        Return True if Ghosty has collided with a wall, the ground, or ceiling.

        Collision cases:
          - Ghost rect overlaps any wall rect (AABB via Pygame colliderect)
          - Ghost rect bottom >= SCREEN_HEIGHT (ground)
          - Ghost rect top <= 0 (ceiling)
        """
        ghost_rect = self._ghost.rect

        # Ground / ceiling bounds
        if ghost_rect.bottom >= config.SCREEN_HEIGHT:
            return True
        if ghost_rect.top <= 0:
            return True

        # Wall collision
        for wall_rect in self._wall_manager.get_wall_rects():
            if ghost_rect.colliderect(wall_rect):
                return True

        return False

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------

    def _draw(self) -> None:
        """
        Render the current frame based on game state.
        """
        if self._state == GameState.START:
            self._screen_manager.draw_start_screen()

        elif self._state == GameState.PLAYING:
            self._screen.fill(config.COLOR_BG)
            self._wall_manager.draw(self._screen)
            self._ghost.draw(self._screen)
            self._screen_manager.draw_hud()

        elif self._state == GameState.GAME_OVER:
            # Keep the last gameplay frame visible under the overlay
            self._screen.fill(config.COLOR_BG)
            self._wall_manager.draw(self._screen)
            self._ghost.draw(self._screen)
            self._screen_manager.draw_game_over_screen()

    # ------------------------------------------------------------------
    # Reset
    # ------------------------------------------------------------------

    def _reset(self) -> None:
        """
        Reset all mutable game state for a new game (BR-14).
        High score is preserved by ScoreManager.
        """
        self._score_manager.reset()
        self._difficulty_manager.reset()
        self._wall_manager.reset()
        # Re-create ghost at starting position (resets physics state cleanly)
        self._ghost = Ghost(config.GHOST_START_X, config.GHOST_START_Y)

    # ------------------------------------------------------------------
    # Quit
    # ------------------------------------------------------------------

    @staticmethod
    def _quit() -> None:
        """Clean up Pygame and exit the process."""
        pygame.quit()
        sys.exit(0)
