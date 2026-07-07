"""
conftest.py — Shared Hypothesis strategies for Flappy Kiro tests.
All domain-typed generators are defined here and imported by test modules (PBT-07).
"""

import pytest
from hypothesis import strategies as st


# ---------------------------------------------------------------------------
# Domain Strategies
# ---------------------------------------------------------------------------

# Non-negative integer score (0 to a realistic max)
score_strategy = st.integers(min_value=0, max_value=10_000)

# Frame delta time: realistic range 1 ms to 100 ms expressed in seconds
dt_strategy = st.floats(min_value=0.001, max_value=0.1, allow_nan=False, allow_infinity=False)

# Vertical pixel position within the screen
y_position_strategy = st.integers(min_value=0, max_value=640)

# Horizontal pixel position within the screen
x_position_strategy = st.integers(min_value=0, max_value=480)

# Number of points to add in a single call (0 to a large realistic value)
points_strategy = st.integers(min_value=0, max_value=1_000)

# Gap size: any value in the legal game range (WALL_GAP_MIN to WALL_GAP_INITIAL)
gap_size_strategy = st.integers(min_value=100, max_value=180)
