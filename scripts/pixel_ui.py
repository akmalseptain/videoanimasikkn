"""
Crisp pixel-art UI components & font helpers rendered at 1920x1080
on top of 4x nearest-neighbor upscaled 480x270 pixel art scenes.
"""
from __future__ import annotations
from pathlib import Path
from typing import Tuple
from PIL import Image, ImageDraw, ImageFont

FONT_DIR = Path("assets/fonts")


def load_font(name: str, size: int, weight: int = 600) -> ImageFont.FreeTypeFont:
    path_map = {
        "pixel": FONT_DIR / "PixelifySans.ttf",
        "silk": FONT_DIR / "Silkscreen-Bold.ttf",
        "fredoka": FONT_DIR / "Fredoka.ttf",
        "sans": FONT_DIR / "PlusJakartaSans.ttf",
    }
    font_path = path_map.get(name, FONT_DIR / "PlusJakartaSans.ttf")
    font = ImageFont.truetype(str(font_path), size=size)
    if name in ("pixel", "sans"):
        try:
            font.set_variation_by_axes([weight])
        except Exception:
            pass
    elif name == "fredoka":
        try:
            font.set_variation_by_axes([weight, 100])
        except Exception:
            pass
    return font


class FontPack:
    def __init__(self):
        self.title_xl = load_font("pixel", 60, 700)
        self.title_lg = load_font("pixel", 46, 600)
        self.banner = load_font("pixel", 36, 600)
        self.card_head = load_font("fredoka", 32, 700)
        self.badge = load_font("silk", 20, 700)
        self.label_lg = load_font("fredoka", 28, 600)
        self.label_md = load_font("fredoka", 24, 600)
        self.label_sm = load_font("sans", 20, 700)


def draw_pixel_panel(
    img: Image.Image,
    box: Tuple[int, int, int, int],
    fill: Tuple[int, int, int, int],
    border: Tuple[int, int, int, int] = (28, 34, 46, 255),
    shadow: Tuple[int, int, int, int] = (20, 25, 36, 110),
    accent_top: Tuple[int, int, int, int] | None = None,
    px: int = 4,
):
    """
    Draws a crisp stepped-corner retro RPG/educational pixel panel at 1920x1080
    with pixel unit px=4 (matching the 4x upscaled pixel art grid!).
    box = (x1, y1, x2, y2)
    """
    x1, y1, x2, y2 = box
    # Snap to 4px grid for 100% cohesive pixel alignment
    x1 = (x1 // px) * px
    y1 = (y1 // px) * px
    x2 = (x2 // px) * px
    y2 = (y2 // px) * px

    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    # Drop shadow offset by 2*px
    if shadow[3] > 0:
        sx1, sy1, sx2, sy2 = x1 + px * 2, y1 + px * 2, x2 + px * 2, y2 + px * 2
        d.rectangle([sx1 + px, sy1, sx2 - px, sy2], fill=shadow)
        d.rectangle([sx1, sy1 + px, sx2, sy2 - px], fill=shadow)

    # Outer border (notched pixel corners)
    d.rectangle([x1 + px, y1, x2 - px, y2], fill=border)
    d.rectangle([x1, y1 + px, x2, y2 - px], fill=border)

    # Inner fill
    d.rectangle([x1 + px, y1 + px, x2 - px, y2 - px], fill=fill)

    # Optional top colored header strip
    if accent_top is not None:
        strip_h = px * 3
        d.rectangle([x1 + px, y1 + px, x2 - px, y1 + px + strip_h], fill=accent_top)

    # Crisp inner top highlight (subtle 1-px-grid sheen)
    d.rectangle([x1 + px * 2, y1 + px, x2 - px * 2, y1 + px * 2 - 1], fill=(255, 255, 255, 90))

    img.alpha_composite(overlay)


def draw_centered_text(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill=(28, 34, 46, 255),
    shadow=None,
    shadow_offset: int = 3,
):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = cx - tw // 2 - bbox[0]
    ty = cy - th // 2 - bbox[1]
    if shadow is not None:
        draw.text((tx + shadow_offset, ty + shadow_offset), text, font=font, fill=shadow)
    draw.text((tx, ty), text, font=font, fill=fill)


def draw_emphasis_banner(
    img: Image.Image,
    text: str,
    fonts: FontPack,
    y_center: int = 990,
    bg_color=(255, 251, 235, 245),
    accent_color=(21, 128, 61, 255),
    text_color=(20, 40, 28, 255),
    alpha_scale: float = 1.0,
):
    if alpha_scale <= 0.02:
        return
    temp_draw = ImageDraw.Draw(img)
    bbox = temp_draw.textbbox((0, 0), text, font=fonts.banner)
    tw = bbox[2] - bbox[0]
    w = max(540, tw + 112)
    h = 76
    cx = 960
    x1, y1 = cx - w // 2, y_center - h // 2
    x2, y2 = cx + w // 2, y_center + h // 2

    panel_layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw_pixel_panel(
        panel_layer,
        (x1, y1, x2, y2),
        fill=bg_color,
        border=(28, 34, 46, 255),
        accent_top=accent_color,
    )
    pd = ImageDraw.Draw(panel_layer)
    draw_centered_text(pd, cx, y_center + 4, text, fonts.banner, fill=text_color)

    if alpha_scale < 0.99:
        r, g, b, a = panel_layer.split()
        a = a.point(lambda v: int(v * alpha_scale))
        panel_layer = Image.merge("RGBA", (r, g, b, a))
    img.alpha_composite(panel_layer)


def draw_scene_pill(
    img: Image.Image,
    label: str,
    fonts: FontPack,
    x: int = 44,
    y: int = 36,
    accent=(21, 128, 61, 255),
):
    d = ImageDraw.Draw(img)
    bbox = d.textbbox((0, 0), label, font=fonts.badge)
    tw = bbox[2] - bbox[0]
    w = tw + 44
    h = 44
    draw_pixel_panel(
        img,
        (x, y, x + w, y + h),
        fill=(255, 255, 255, 240),
        border=(28, 34, 46, 255),
        shadow=(20, 25, 36, 90),
    )
    # Small colored pixel square indicator
    d = ImageDraw.Draw(img)
    d.rectangle([x + 12, y + 14, x + 24, y + 26], fill=accent)
    draw_centered_text(d, x + 20 + (w - 20) // 2, y + h // 2 - 1, label, fonts.badge, fill=(28, 34, 46, 255))
