"""Tests for avatar rendering."""
from unittest.mock import patch
import io
import os
from pathlib import Path

from src.avatar import (
    render_sarah_avatar,
    show_avatar,
    update_avatar,
    clear_avatar_line,
    pixels,
    _find_asset,
    detect_image_protocol,
    get_png_bytes,
    render_kitty,
    render_iterm2,
)


def test_render_sarah_avatar():
    """Test render_sarah_avatar produces valid ANSI half-block output."""
    output = render_sarah_avatar()
    assert isinstance(output, str)
    assert len(output) > 0
    assert "▀" in output or "▄" in output
    assert "\033[" in output


def test_render_sarah_avatar_mouth_open():
    """Test render_sarah_avatar with mouth_open=True."""
    output = render_sarah_avatar(cols=32, mouth_open=True)
    assert isinstance(output, str)
    assert len(output) > 0
    assert "\033[" in output


def test_pixels():
    """Test pixels function returns expected grid dimensions."""
    grid = pixels(cols=20, mouth_open=False)
    assert isinstance(grid, list)
    assert len(grid) > 0
    assert len(grid[0]) == 20

    grid_open = pixels(cols=20, mouth_open=True)
    assert len(grid_open) == len(grid)


def test_show_avatar_halfblock():
    """Test show_avatar half-block fallback prints caption."""
    with patch.dict(os.environ, {"SARAH_IMAGE_PROTOCOL": "halfblock"}, clear=False):
        with patch("sys.stdout", new=io.StringIO()) as fake_stdout:
            show_avatar("idle")
            val = fake_stdout.getvalue()
            assert "Sarah" in val


def test_show_avatar_kitty():
    """Test show_avatar emits Kitty graphics escape sequence."""
    with patch.dict(os.environ, {"SARAH_IMAGE_PROTOCOL": "kitty"}, clear=False):
        with patch("sys.stdout", new=io.StringIO()) as fake_stdout:
            show_avatar("idle", width=24)
            val = fake_stdout.getvalue()
            assert "\033_G" in val
            assert "Sarah · idle" in val


def test_update_avatar():
    """Test update_avatar redraws avatar with ANSI escape codes."""
    with patch.dict(os.environ, {"SARAH_IMAGE_PROTOCOL": "halfblock"}, clear=False):
        with patch("sys.stdout", new=io.StringIO()) as fake_stdout:
            show_avatar("listening", width=30)
            update_avatar("speaking", width=30, mouth_open=True)
            val = fake_stdout.getvalue()
            assert "Sarah · speaking" in val


def test_clear_avatar_line():
    """Test clear_avatar_line cleans terminal lines."""
    with patch.dict(os.environ, {"SARAH_IMAGE_PROTOCOL": "halfblock"}, clear=False):
        with patch("sys.stdout", new=io.StringIO()) as fake_stdout:
            show_avatar("idle", width=30)
            clear_avatar_line()
            val = fake_stdout.getvalue()
            assert "\033[A" in val

    with patch("sys.stdout", new=io.StringIO()) as fake_stdout:
        clear_avatar_line(lines=5)
        val = fake_stdout.getvalue()
        assert "\033[A\033[K" in val


def test_find_asset_bust_png():
    """Asset is always packages/shared/assets/bust.png."""
    asset = _find_asset()
    assert asset.name == "bust.png"
    assert asset.is_file()
    assert asset.as_posix().endswith("packages/shared/assets/bust.png")


def test_find_asset_missing_raises():
    """Missing bust.png raises FileNotFoundError."""
    import pytest
    from src import avatar as avatar_mod

    with patch.object(avatar_mod, "_ASSET_PATH", Path("/tmp/missing-bust.png")):
        with pytest.raises(FileNotFoundError):
            avatar_mod._find_asset()


def test_detect_image_protocol_override():
    with patch.dict(os.environ, {"SARAH_IMAGE_PROTOCOL": "kitty"}, clear=False):
        assert detect_image_protocol() == "kitty"
    with patch.dict(os.environ, {"SARAH_IMAGE_PROTOCOL": "iterm2"}, clear=False):
        assert detect_image_protocol() == "iterm2"
    with patch.dict(os.environ, {"SARAH_IMAGE_PROTOCOL": "halfblock"}, clear=False):
        assert detect_image_protocol() == "halfblock"


def test_detect_image_protocol_kitty_env():
    env = {
        "SARAH_IMAGE_PROTOCOL": "",
        "KITTY_WINDOW_ID": "1",
        "TERM": "xterm-kitty",
        "TERM_PROGRAM": "",
    }
    with patch.dict(os.environ, env, clear=False):
        assert detect_image_protocol() == "kitty"


def test_get_png_bytes():
    closed = get_png_bytes(mouth_open=False)
    opened = get_png_bytes(mouth_open=True)
    assert closed.startswith(b"\x89PNG")
    assert opened.startswith(b"\x89PNG")
    assert len(opened) > 0


def test_render_kitty():
    out = render_kitty(cols=20, mouth_open=False, image_id=7)
    assert out.startswith("\033_G")
    assert "a=T" in out
    assert "i=7" in out
    assert out.endswith("\033\\")


def test_render_iterm2():
    out = render_iterm2(cols=20, mouth_open=True)
    assert out.startswith("\033]1337;File=inline=1")
    assert "width=20" in out
