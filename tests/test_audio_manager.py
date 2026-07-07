"""
test_audio_manager.py — Unit tests for AudioManager fallback behaviour.
Uses unittest.mock to patch pygame.mixer so no real audio hardware is required.
"""

import sys
from unittest.mock import MagicMock, patch, PropertyMock

import pytest

import config
from audio_manager import AudioManager


# ---------------------------------------------------------------------------
# Helper: build a fully-working mock mixer environment
# ---------------------------------------------------------------------------

def _mock_mixer_ok():
    """Return a context-manager patch stack for a healthy mixer + assets."""
    mock_sound = MagicMock()
    mock_mixer = MagicMock()
    mock_mixer.Sound.return_value = mock_sound
    mock_mixer.music = MagicMock()
    return mock_mixer, mock_sound


# ---------------------------------------------------------------------------
# Mixer initialisation failures
# ---------------------------------------------------------------------------

class TestAudioManagerInitFailure:
    def test_enabled_false_when_mixer_init_raises(self):
        """AudioManager must be disabled if pygame.mixer.init() raises."""
        with patch("audio_manager.pygame.mixer") as mock_mixer:
            mock_mixer.init.side_effect = Exception("no audio device")
            am = AudioManager()
        assert am.enabled is False

    def test_no_exception_raised_on_mixer_init_failure(self):
        """AudioManager constructor must not propagate mixer exceptions."""
        with patch("audio_manager.pygame.mixer") as mock_mixer:
            mock_mixer.init.side_effect = RuntimeError("broken")
            try:
                am = AudioManager()
            except Exception:
                pytest.fail("AudioManager raised an exception on mixer init failure")

    def test_enabled_false_does_not_crash_play_jump(self):
        """play_jump() on a disabled AudioManager must be a no-op."""
        with patch("audio_manager.pygame.mixer") as mock_mixer:
            mock_mixer.init.side_effect = Exception("no audio")
            am = AudioManager()
        am.play_jump()  # must not raise

    def test_enabled_false_does_not_crash_play_game_over(self):
        with patch("audio_manager.pygame.mixer") as mock_mixer:
            mock_mixer.init.side_effect = Exception("no audio")
            am = AudioManager()
        am.play_game_over()  # must not raise

    def test_enabled_false_does_not_crash_start_bgm(self):
        with patch("audio_manager.pygame.mixer") as mock_mixer:
            mock_mixer.init.side_effect = Exception("no audio")
            am = AudioManager()
        am.start_bgm()  # must not raise

    def test_enabled_false_does_not_crash_stop_bgm(self):
        with patch("audio_manager.pygame.mixer") as mock_mixer:
            mock_mixer.init.side_effect = Exception("no audio")
            am = AudioManager()
        am.stop_bgm()  # must not raise


# ---------------------------------------------------------------------------
# Missing asset files
# ---------------------------------------------------------------------------

class TestAudioManagerMissingAssets:
    def test_missing_jump_sfx_does_not_disable_manager(self):
        """
        A missing jump.wav should NOT disable the whole AudioManager —
        only that sound becomes unavailable.
        """
        with patch("audio_manager.pygame.mixer") as mock_mixer:
            mock_mixer.init.return_value = None
            # jump SFX load fails
            mock_mixer.Sound.side_effect = [
                FileNotFoundError("jump.wav not found"),  # first call (jump)
                MagicMock(),                              # second call (game_over)
            ]
            mock_mixer.music = MagicMock()
            mock_mixer.music.load.return_value = None
            am = AudioManager()
        assert am.enabled is True  # mixer init succeeded

    def test_missing_bgm_does_not_crash(self):
        """Missing BGM file must not disable SFX or raise an exception."""
        with patch("audio_manager.pygame.mixer") as mock_mixer:
            mock_mixer.init.return_value = None
            mock_sound = MagicMock()
            mock_mixer.Sound.return_value = mock_sound
            mock_mixer.music = MagicMock()
            mock_mixer.music.load.side_effect = FileNotFoundError("bgm not found")
            try:
                am = AudioManager()
            except Exception:
                pytest.fail("AudioManager raised on missing BGM")
        assert am.enabled is True


# ---------------------------------------------------------------------------
# Successful initialisation — playback methods called correctly
# ---------------------------------------------------------------------------

class TestAudioManagerPlayback:
    def _make_enabled_am(self):
        """Build an AudioManager with all mocks succeeding."""
        with patch("audio_manager.pygame.mixer") as mock_mixer:
            mock_mixer.init.return_value = None
            mock_sound = MagicMock()
            mock_mixer.Sound.return_value = mock_sound
            mock_mixer.music = MagicMock()
            mock_mixer.music.load.return_value = None
            am = AudioManager()
            return am, mock_mixer, mock_sound

    def test_enabled_true_on_success(self):
        am, _, _ = self._make_enabled_am()
        assert am.enabled is True

    def test_play_jump_calls_sound_play(self):
        am, mock_mixer, mock_sound = self._make_enabled_am()
        am.play_jump()
        mock_sound.play.assert_called_once()

    def test_play_game_over_calls_sound_play(self):
        am, mock_mixer, mock_sound = self._make_enabled_am()
        am.play_game_over()
        mock_sound.play.assert_called_once()

    def test_start_bgm_calls_music_play(self):
        am, mock_mixer, mock_sound = self._make_enabled_am()
        am.start_bgm()
        mock_mixer.music.play.assert_called_once_with(loops=-1)

    def test_stop_bgm_calls_music_stop(self):
        am, mock_mixer, mock_sound = self._make_enabled_am()
        am.stop_bgm()
        mock_mixer.music.stop.assert_called_once()
