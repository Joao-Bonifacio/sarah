import base64
import io
import os
import shutil
from functools import lru_cache
from pathlib import Path

from typing import Any

from PIL import Image, ImageEnhance, ImageDraw

# apps/cli/src/avatar.py -> repo root is parents[3]
_ASSET_PATH = (
    Path(__file__).resolve().parents[3]
    / "packages"
    / "shared"
    / "assets"
    / "bust.png"
)


def _find_asset() -> Path:
    """Return packages/shared/assets/bust.png."""
    if not _ASSET_PATH.is_file():
        raise FileNotFoundError(f"Avatar asset not found: {_ASSET_PATH}")
    return _ASSET_PATH

ASSET = _find_asset()
MOUTH_AT = (0.505, 0.505)          # mouth position as a fraction of the image (x, y)
MOUTH_COLOR = (120, 45, 60)
_last_height = 0
_active_protocol = "halfblock"


def detect_image_protocol() -> str:
    """Detect supported terminal image protocol: 'kitty', 'iterm2', or 'halfblock'."""
    override = os.environ.get("SARAH_IMAGE_PROTOCOL", "").strip().lower()
    if override in ("kitty", "iterm2", "halfblock"):
        return override

    if os.environ.get("KITTY_WINDOW_ID") or "kitty" in os.environ.get("TERM", "").lower():
        return "kitty"
    term_program = os.environ.get("TERM_PROGRAM", "").lower()
    if "iterm" in term_program or "wezterm" in term_program:
        return "iterm2"
    return "halfblock"


def get_png_bytes(mouth_open: bool = False) -> bytes:
    """Return PNG bytes of the avatar image, with mouth open if requested."""
    asset_path = _find_asset()
    if not asset_path.is_file():
        img = Image.new("RGBA", (1, 1), (0, 0, 0, 0))
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()

    if not mouth_open:
        return asset_path.read_bytes()

    img = Image.open(asset_path).convert("RGBA")
    draw = ImageDraw.Draw(img)
    mx = int(MOUTH_AT[0] * img.width)
    my = int(MOUTH_AT[1] * img.height)
    rx = max(3, img.width // 35)
    ry = max(2, img.height // 50)
    draw.ellipse([mx - rx, my - ry, mx + rx, my + ry], fill=(*MOUTH_COLOR, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def render_kitty(cols: int = 30, mouth_open: bool = False, image_id: int = 1) -> str:
    """Format the avatar image using Kitty graphics protocol."""
    data = get_png_bytes(mouth_open=mouth_open)
    b64_data = base64.b64encode(data).decode("ascii")
    chunks = [b64_data[i:i + 4096] for i in range(0, len(b64_data), 4096)]

    parts = []
    for idx, chunk in enumerate(chunks):
        is_last = (idx == len(chunks) - 1)
        m = 0 if is_last else 1
        if idx == 0:
            cmd = f"a=T,f=100,t=d,c={cols},i={image_id},q=2,m={m}"
        else:
            cmd = f"m={m}"
        parts.append(f"\033_G{cmd};{chunk}\033\\")
    return "".join(parts)


def render_iterm2(cols: int = 30, mouth_open: bool = False) -> str:
    """Format the avatar image using iTerm2 / WezTerm inline image protocol."""
    data = get_png_bytes(mouth_open=mouth_open)
    b64_data = base64.b64encode(data).decode("ascii")
    return f"\033]1337;File=inline=1;width={cols}:{b64_data}\a"


@lru_cache(maxsize=8)
def _base(cols: int) -> Image.Image:
    """Load the image and shrink it to `cols` pixels wide (height forced to an even number)."""
    img = Image.open(_find_asset()).convert("RGBA")
    height = max(2, round(cols * img.height / img.width / 2) * 2)
    # Pillow >=9 uses Image.Resampling.LANCZOS; older builds expose Image.LANCZOS.
    resample = getattr(getattr(Image, "Resampling", Image), "LANCZOS", 1)
    img = img.resize((cols, height), resample)
    rgb = ImageEnhance.Color(img.convert("RGB")).enhance(1.25)   # a bit more color: it gets washed out when small
    rgb = ImageEnhance.Contrast(rgb).enhance(1.15)
    rgb.putalpha(img.getchannel("A"))
    return rgb


def pixels(cols: int = 48, mouth_open: bool = False):
    """Return a grid of (r, g, b) tuples, or None for transparent pixels."""
    img = _base(cols).copy()
    if mouth_open:
        mx, my = int(MOUTH_AT[0] * img.width), int(MOUTH_AT[1] * img.height)
        for dx in range(-(max(1, cols // 28)), max(1, cols // 28) + 1):
            for dy in (0, 1):
                if 0 <= mx + dx < img.width and 0 <= my + dy < img.height:
                    img.putpixel((mx + dx, my + dy), (*MOUTH_COLOR, 255))
    data: Any = img.load()
    return [[None if data[x, y][3] < 128 else data[x, y][:3] for x in range(img.width)]
            for y in range(img.height)]


def render_sarah_avatar(cols: int = 48, mouth_open: bool = False) -> str:
    """Return the avatar as a string with 24-bit ANSI escape codes (two pixels per character)."""
    grid = pixels(cols, mouth_open)
    lines = []
    for y in range(0, len(grid), 2):
        line = ""
        for top, bottom in zip(grid[y], grid[y + 1]):
            if top is None and bottom is None:
                line += "\033[0m "
            elif bottom is None:
                line += "\033[0m\033[38;2;%d;%d;%dm▀" % top
            elif top is None:
                line += "\033[0m\033[38;2;%d;%d;%dm▄" % bottom
            else:
                line += "\033[38;2;%d;%d;%dm\033[48;2;%d;%d;%dm▀" % (*top, *bottom)
        lines.append(line + "\033[0m")
    return "\n".join(lines)


def _block(state: str, width: int, mouth_open: bool) -> str:
    term = shutil.get_terminal_size((80, 24))
    cols = max(16, min(width, term.columns - 2))
    pad = " " * ((term.columns - cols) // 2)
    art = "\n".join(pad + line for line in render_sarah_avatar(cols, mouth_open).split("\n"))
    caption = f"Sarah · {state}"
    return f"{art}\n{' ' * ((term.columns - len(caption)) // 2)}{caption}"


def show_avatar(state: str = "idle", width: int = 48, mouth_open: bool = False) -> None:
    """Print the avatar once, centered, with a small caption."""
    global _last_height, _active_protocol
    proto = detect_image_protocol()
    _active_protocol = proto
    term = shutil.get_terminal_size((80, 24))
    cols = max(16, min(width, term.columns - 2))
    pad = " " * max(0, (term.columns - cols) // 2)
    caption = f"Sarah · {state}"
    caption_pad = " " * max(0, (term.columns - len(caption)) // 2)

    if proto == "kitty":
        img_rows = max(4, round(cols * 0.45))
        kitty_esc = render_kitty(cols=cols, mouth_open=mouth_open, image_id=1)
        print(f"\n{pad}{kitty_esc}")
        print(f"{caption_pad}{caption}", flush=True)
        _last_height = img_rows + 3
    elif proto == "iterm2":
        img_rows = max(4, round(cols * 0.45))
        iterm_esc = render_iterm2(cols=cols, mouth_open=mouth_open)
        print(f"\n{pad}{iterm_esc}")
        print(f"{caption_pad}{caption}", flush=True)
        _last_height = img_rows + 3
    else:
        block = _block(state, cols, mouth_open)
        print("\n" + block, flush=True)
        _last_height = block.count("\n") + 2


def update_avatar(state: str = "idle", width: int = 48, mouth_open: bool = False) -> None:
    """Redraw the avatar in place (use after show_avatar, e.g. to animate the mouth)."""
    global _last_height, _active_protocol
    if _active_protocol in ("kitty", "iterm2"):
        clear_avatar_line()
        show_avatar(state=state, width=width, mouth_open=mouth_open)
    else:
        if _last_height:
            print(f"\033[{_last_height}A", end="")
        term = shutil.get_terminal_size((80, 24))
        cols = max(16, min(width, term.columns - 2))
        block = _block(state, cols, mouth_open)
        print("\033[J\n" + block, flush=True)
        _last_height = block.count("\n") + 2


def clear_avatar_line(lines: int = 0) -> None:
    """Erase the avatar block (moves the cursor up and clears)."""
    global _last_height, _active_protocol
    if _active_protocol == "kitty":
        print("\033_Ga=d,d=i,i=1,q=2\033\\", end="")
    n = lines or _last_height
    for _ in range(n):
        print("\033[A\033[K", end="")
    print("", flush=True)
    _last_height = 0

