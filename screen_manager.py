"""
screen_manager.py — Flappy Kiro
Renders all UI screens and HUD overlays using Pygame fonts.
"""

import pygame

import config
from score_manager import ScoreManager


class ScreenManager:
    """
    Handles rendering of all non-gameplay UI:
      - Start screen (title + prompt)
      - In-game HUD (score + high score)
      - Game Over screen (heading, scores, restart/quit instructions)
    """

    def __init__(self, surface: pygame.Surface, score_manager: ScoreManager) -> None:
        """
        Initialise fonts and store references.

        Args:
            surface:       The main Pygame render surface.
            score_manager: Shared ScoreManager for score/high-score values.
        """
        self._surface = surface
        self._score_manager = score_manager

        # Use Pygame's built-in font (no external font file needed)
        self._font_large = pygame.font.SysFont(None, config.FONT_SIZE_LARGE)
        self._font_medium = pygame.font.SysFont(None, config.FONT_SIZE_MEDIUM)
        self._font_small = pygame.font.SysFont(None, config.FONT_SIZE_SMALL)

    # ------------------------------------------------------------------
    # Start screen (FR-02)
    # ------------------------------------------------------------------

    def draw_start_screen(self) -> None:
        """
        Render the title/start screen.
        Shows game title and "Press Space to Start" prompt.
        """
        self._surface.fill(config.COLOR_BG)

        # Title
        title = self._font_large.render("Flappy Kiro", True, config.COLOR_TEXT)
        title_rect = title.get_rect(
            center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 3)
        )
        self._surface.blit(title, title_rect)

        # Subtitle
        subtitle = self._font_medium.render("~ Ghosty's Adventure ~", True, (180, 180, 230))
        subtitle_rect = subtitle.get_rect(
            center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 3 + 55)
        )
        self._surface.blit(subtitle, subtitle_rect)

        # Prompt
        prompt = self._font_medium.render("Press SPACE to Start", True, (200, 255, 200))
        prompt_rect = prompt.get_rect(
            center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT * 2 // 3)
        )
        self._surface.blit(prompt, prompt_rect)

        # High score (if any from a previous game this session)
        if self._score_manager.high_score > 0:
            hs_text = self._font_small.render(
                f"Best: {self._score_manager.high_score}", True, config.COLOR_TEXT
            )
            hs_rect = hs_text.get_rect(
                center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT * 2 // 3 + 45)
            )
            self._surface.blit(hs_text, hs_rect)

    # ------------------------------------------------------------------
    # In-game HUD (FR-06, FR-07)
    # ------------------------------------------------------------------

    def draw_hud(self) -> None:
        """
        Render the in-game score overlay.
        Displays current score (top-centre) and session high score.
        """
        # Current score — top-centre
        score_text = self._font_medium.render(
            str(self._score_manager.score), True, config.COLOR_TEXT
        )
        score_rect = score_text.get_rect(centerx=config.SCREEN_WIDTH // 2, top=10)
        self._surface.blit(score_text, score_rect)

        # High score — top-right
        hs_text = self._font_small.render(
            f"Best: {self._score_manager.high_score}", True, config.COLOR_TEXT
        )
        hs_rect = hs_text.get_rect(right=config.SCREEN_WIDTH - 10, top=10)
        self._surface.blit(hs_text, hs_rect)

    # ------------------------------------------------------------------
    # Game Over screen (FR-08)
    # ------------------------------------------------------------------

    def draw_game_over_screen(self) -> None:
        """
        Render the Game Over overlay on top of the frozen gameplay frame.
        Shows heading, final score, high score, and restart/quit controls.
        """
        # Semi-transparent dark overlay
        overlay = pygame.Surface(
            (config.SCREEN_WIDTH, config.SCREEN_HEIGHT), pygame.SRCALPHA
        )
        overlay.fill((0, 0, 0, 160))
        self._surface.blit(overlay, (0, 0))

        cx = config.SCREEN_WIDTH // 2
        cy = config.SCREEN_HEIGHT // 2

        # "Game Over" heading
        heading = self._font_large.render("Game Over", True, (255, 80, 80))
        self._surface.blit(heading, heading.get_rect(center=(cx, cy - 100)))

        # Final score
        score_text = self._font_medium.render(
            f"Score: {self._score_manager.score}", True, config.COLOR_TEXT
        )
        self._surface.blit(score_text, score_text.get_rect(center=(cx, cy - 30)))

        # High score
        hs_text = self._font_medium.render(
            f"Best:  {self._score_manager.high_score}", True, (255, 230, 100)
        )
        self._surface.blit(hs_text, hs_text.get_rect(center=(cx, cy + 20)))

        # Controls
        restart_text = self._font_small.render("Press R to Restart", True, (180, 255, 180))
        self._surface.blit(restart_text, restart_text.get_rect(center=(cx, cy + 80)))

        quit_text = self._font_small.render("Press Q to Quit", True, (255, 180, 180))
        self._surface.blit(quit_text, quit_text.get_rect(center=(cx, cy + 115)))
