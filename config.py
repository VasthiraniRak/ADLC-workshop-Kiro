"""
config.py — Flappy Kiro
Single source of truth for all tunable game constants.
No logic lives here — only named constants.
"""

import os

# ---------------------------------------------------------------------------
# Window / Display
# ---------------------------------------------------------------------------
SCREEN_WIDTH: int = 480
SCREEN_HEIGHT: int = 640
FPS: int = 60
WINDOW_TITLE: str = "Flappy Kiro"

# ---------------------------------------------------------------------------
# Physics
# ---------------------------------------------------------------------------
GRAVITY: float = 900.0       # px/s² — downward acceleration
FLAP_VELOCITY: float = -380.0  # px/s — upward impulse on Space press (negative = up)

# ---------------------------------------------------------------------------
# Ghost (Player)
# ---------------------------------------------------------------------------
GHOST_START_X: int = 100     # fixed horizontal position (px)
GHOST_START_Y: int = 300     # starting vertical centre (px)
GHOST_WIDTH: int = 40        # fallback sprite width (px)
GHOST_HEIGHT: int = 40       # fallback sprite height (px)

# ---------------------------------------------------------------------------
# Walls
# ---------------------------------------------------------------------------
WALL_WIDTH: int = 60                  # width of each wall segment (px)
WALL_SPAWN_INTERVAL: int = 250        # horizontal distance between wall pair spawn points (px)
GAP_MARGIN: int = 60                  # minimum distance from screen edge for gap placement (px)

# ---------------------------------------------------------------------------
# Difficulty Scaling
# ---------------------------------------------------------------------------
WALL_SPEED_INITIAL: float = 200.0     # starting scroll speed (px/s)
WALL_SPEED_MAX: float = 450.0         # maximum scroll speed cap (px/s)
SPEED_INCREMENT_PER_POINT: float = 5.0  # speed added per point scored

WALL_GAP_INITIAL: int = 180           # starting gap height (px)
WALL_GAP_MIN: int = 100               # minimum gap floor (px)
GAP_DECREMENT_PER_POINT: int = 2      # gap reduction per point scored

# ---------------------------------------------------------------------------
# Colours  (R, G, B)
# ---------------------------------------------------------------------------
COLOR_BG: tuple = (30, 30, 50)        # dark navy background
COLOR_WALL: tuple = (80, 160, 80)     # green walls (Flappy Bird style)
COLOR_TEXT: tuple = (255, 255, 255)   # white HUD text
COLOR_GHOST_FALLBACK: tuple = (200, 200, 255)  # pale blue fallback ellipse

# ---------------------------------------------------------------------------
# Asset Paths
# ---------------------------------------------------------------------------
_ASSET_DIR: str = os.path.join(os.path.dirname(__file__), "assets")

ASSET_GHOSTY: str = os.path.join(_ASSET_DIR, "ghosty.png")
ASSET_JUMP_SFX: str = os.path.join(_ASSET_DIR, "jump.wav")
ASSET_GAME_OVER_SFX: str = os.path.join(_ASSET_DIR, "game_over.wav")
ASSET_BGM: str = os.path.join(_ASSET_DIR, "bgm.ogg")  # empty / absent = graceful no-op

# ---------------------------------------------------------------------------
# UI / Font
# ---------------------------------------------------------------------------
FONT_SIZE_LARGE: int = 48
FONT_SIZE_MEDIUM: int = 32
FONT_SIZE_SMALL: int = 24
