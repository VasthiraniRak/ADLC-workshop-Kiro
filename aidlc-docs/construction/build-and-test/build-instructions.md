# Build Instructions — Flappy Kiro

## Prerequisites

| Requirement | Version | Notes |
|---|---|---|
| Python | 3.9+ (3.14 confirmed available) | `python --version` |
| pip | Latest | Used to install dependencies |
| OS | Windows / macOS / Linux | Cross-platform via Pygame |
| Disk Space | ~50 MB | Pygame + dependencies |

## System Dependencies

No OS-level native libraries need manual installation on Windows — Pygame ships with pre-compiled binaries.

---

## Build Steps

### Step 1: Navigate to Workspace Root

```powershell
cd D:\aidc-workshop
```

### Step 2: (Recommended) Create a Virtual Environment

```powershell
python -m venv .venv
.venv\Scripts\activate      # Windows PowerShell
# source .venv/bin/activate  # macOS / Linux
```

### Step 3: Install All Dependencies

```powershell
pip install -r requirements.txt
```

**Expected output** — all three packages install successfully:

```
Successfully installed pygame-2.6.1 pytest-8.3.5 hypothesis-6.135.26
```

### Step 4: Verify Installation

```powershell
python -c "import pygame; print('pygame:', pygame.__version__)"
python -c "import pytest; print('pytest:', pytest.__version__)"
python -c "import hypothesis; print('hypothesis:', hypothesis.__version__)"
```

All three commands should print the expected version without errors.

---

## Build Artifacts

Flappy Kiro is an interpreted Python application — there is no compilation step. The "build" is successful once all dependencies install without errors.

| Artifact | Location | Description |
|---|---|---|
| Application modules | `D:\aidc-workshop\*.py` | All game source files |
| Test suite | `D:\aidc-workshop\tests\` | pytest + Hypothesis tests |
| Assets | `D:\aidc-workshop\assets\` | Sprites and audio files |
| Dependencies | `requirements.txt` | Pinned dependency list |

---

## Running the Game

After dependencies are installed:

```powershell
python main.py
```

A 480×640 px window titled "Flappy Kiro" will appear. Press **Space** to start.

---

## Troubleshooting

### `ModuleNotFoundError: No module named 'pygame'`
Run `pip install -r requirements.txt`. If pip is blocked by system policy, use a virtual environment or ask your system administrator to whitelist pip.

### `pip` blocked by Application Control policy
Create a virtual environment first: `python -m venv .venv` then activate it. This may bypass policy restrictions for user-scoped installs.

### `pygame.error: No available video device`
Running in a headless environment (CI, SSH). Set `SDL_VIDEODRIVER=dummy` for unit tests (see unit test instructions). The game itself requires a display.

### Missing audio (no sounds)
The game continues without audio if assets are missing. Ensure `assets/jump.wav` and `assets/game_over.wav` exist. `assets/bgm.ogg` is optional.
