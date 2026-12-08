"""
Hand-crafted 2D Pixel Art sprite library for 480x270 virtual resolution
(integer scaled 4x to 1920x1080 Full HD).
"""
from __future__ import annotations
import math
from typing import Dict, List, Tuple
from PIL import Image, ImageDraw

Color = Tuple[int, int, int, int]

# Master Palette (bright, clean, cheerful educational pixel art)
PALETTE: Dict[str, Color] = {
    ".": (0, 0, 0, 0),
    "K": (28, 34, 46, 255),      # Dark outline
    "W": (252, 253, 255, 255),   # Pure white highlight
    "S": (222, 230, 240, 255),   # Soft white shadow
    "G": (148, 163, 184, 255),   # Cool gray
    "D": (71, 85, 105, 255),     # Dark slate gray
    # Skin & hair
    "n": (229, 169, 126, 255),   # Indonesian warm skin
    "N": (196, 134, 92, 255),    # Skin shadow
    "H": (42, 32, 30, 255),      # Dark hair
    # Organic / Green / Nature
    "g": (74, 222, 128, 255),    # Light green
    "V": (34, 197, 94, 255),     # Vibrant green
    "E": (21, 128, 61, 255),     # Deep emerald
    "L": (22, 101, 52, 255),     # Dark leaf green
    # Yellow / Gold / Banana / Sun
    "Y": (250, 204, 21, 255),    # Bright yellow
    "y": (254, 240, 138, 255),   # Pale yellow
    "O": (249, 115, 22, 255),    # Orange
    "o": (251, 146, 60, 255),    # Light orange
    # Brown / Wood / Cardboard / Soil / Dry Leaf
    "b": (217, 155, 88, 255),    # Cardboard tan
    "B": (168, 107, 50, 255),    # Warm brown
    "T": (113, 63, 18, 255),     # Dark wood / compost brown
    # Blue / Water / Plastic / Anorganik
    "c": (125, 211, 252, 255),   # Pale sky cyan
    "C": (56, 189, 248, 255),    # Bright cyan-blue
    "U": (14, 165, 233, 255),    # Vibrant blue
    "u": (29, 78, 216, 255),     # Deep blue
    # Red / Pink / B3 / Hijab
    "R": (239, 68, 68, 255),     # Vivid red
    "r": (185, 28, 28, 255),     # Dark red
    "P": (244, 114, 182, 255),   # Soft pink
    "p": (251, 207, 232, 255),   # Pale pink
    "M": (20, 184, 166, 255),    # Teal
}


def parse_sprite(rows: List[str], overrides: Dict[str, Color] | None = None) -> Image.Image:
    h = len(rows)
    w = max(len(r) for r in rows) if h else 1
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    pal = dict(PALETTE)
    if overrides:
        pal.update(overrides)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != "." and ch in pal:
                px[x, y] = pal[ch]
    return img


# ============================================================
# WASTE ITEM PIXEL ART SPRITES (approx 16x16 or 18x18 px)
# ============================================================

# 1. ORGANIK
SPRITE_KULIT_BUAH = [
    "......KKKK......",
    ".....KYYYYK.....",
    ".....KYyYYK.....",
    "....KYYYYYYK....",
    "...KYYKYYKYYK...",
    "..KYYK.KK.KYYK..",
    ".KYYK......KYYK.",
    "KYYK...KK...KYYK",
    "KYK..KYYYYK..KYK",
    "KK..KYYBBYYK..KK",
    "...KYBKKKKBYK...",
    "..KBBK....KBBK..",
    "..KKK......KKK..",
]

SPRITE_SISA_SAYUR = [
    "....KKKKK.......",
    "...KgggggKK.....",
    "..KgVVVVVgVK....",
    ".KgVVgVVVVEVK...",
    ".KVVEEVVVEEVK...",
    "..KVVEVVEEVK.KK.",
    "..KKEEVEEEKKoOoK",
    "...KEEEEEKoOOooK",
    "....KWWWK.KoooK.",
    "....KWSWK..KooK.",
    ".....KWK....KK..",
    "......K.........",
]

SPRITE_SISA_MAKANAN = [
    "......KKKK......",
    ".....KWWWWK.....",
    "..KKKKSSSSKKKK..",
    ".KWWWWWWWWWWWWK.",
    "KWWKBBBBKWWWSWWK",
    "KWWKBBBBBKWWSSWK",
    "KWKBBBBBBKWWWSWK",
    ".KSSKKKKKKKKSSK.",
    "..KSSSSSSSSSSK..",
    "...KKKKKKKKKK...",
]

SPRITE_DAUN_KERING = [
    "........KKKK....",
    "......KKbBBBK...",
    "....KKbBBBBbK...",
    "...KbBBTBBbK....",
    "..KbBBTTBbK.....",
    ".KbBBTTTBK......",
    ".KBBTTBBK.......",
    "..KBTBBK........",
    "..KTTKK.........",
    ".KTK............",
    "KK..............",
]

# 2. ANORGANIK
SPRITE_BOTOL_PLASTIK = [
    ".....KKKK.......",
    ".....KRRK.......",
    ".....KRRK.......",
    "....KCCCCK......",
    "...KCWWWWCK.....",
    "..KCWCCCCWCK....",
    "..KCWCUUUCWK....",
    "..KCCUUUUCCK....",
    "..KCWCUUUCWK....",
    "..KCWCCCCWCK....",
    "..KCCUUUUCCK....",
    "..KCCUUUUCCK....",
    "..KCCCCCCCCK....",
    "...KKKKKKKK.....",
]

SPRITE_KARDUS = [
    "..KKKKKKKKKK....",
    ".KbbbbbbbbbbK...",
    "KbbbyybbbbbbbK..",
    "KKKKKKKKKKKKKK..",
    "KbbbbbbbbbbbbK..",
    "KbbBbbbbbbbBbK..",
    "KbbBbbbbbBbBbK..",
    "KbbBbbbbbbbBbK..",
    "KbbbbbbbbbbbbK..",
    "KBBBBBBBBBBBBK..",
    ".KKKKKKKKKKKK...",
]

SPRITE_KERTAS = [
    "..KKKKKKKKK.....",
    ".KWWWWWWWWKK....",
    ".KWGGGGGGWWWK...",
    ".KWWWWWWWWWWK...",
    ".KWGGGGGWWWWK...",
    ".KWWWWWWWWWWK...",
    ".KWGGGGGGGWWK...",
    ".KWWWWWWWWWWK...",
    ".KWGGGGGWWWWK...",
    ".KSSSSSSSSSSK...",
    "..KKKKKKKKKK....",
]

SPRITE_KALENG = [
    "...KKKKKKKK.....",
    "..KWWWWWWWWK....",
    "..KGGGGGGGGK....",
    "..KSSSSSSSSK....",
    "..KMMMMMMMMK....",
    "..KMMWWWWMMK....",
    "..KMMWMMWMMK....",
    "..KMMMMMMMMK....",
    "..KSSSSSSSSK....",
    "..KGGGGGGGGK....",
    "...KKKKKKKK.....",
]

# 3. RESIDU
SPRITE_POPOK = [
    "..KKKKKKKKKK....",
    ".KWWWWWWWWWWK...",
    "KWWCCCCCCCCWWK..",
    "KWWCWWWWWWCWWK..",
    "KWWWWWWWWWWWWK..",
    ".KWWSSSSSSWWK...",
    ".KWWSSSSSSWWK..",
    "..KSSSSSSSSK....",
    "...KKKKKKKK.....",
]

SPRITE_PEMBALUT = [
    "....KKKKKK......",
    "...KWWWWWWK.....",
    "..KWppppppWK....",
    ".KWWpPPPPpWWK...",
    "KWWKpPPPPpKWWK..",
    "KSSKpPPPPpKSSK..",
    ".KK.KppppK.KK...",
    "....KSSSSK......",
    ".....KKKK.......",
]

SPRITE_TISU_KOTOR = [
    "...KKKK.KKKK....",
    "..KWWWWKWWWWK...",
    ".KWSSWWWBWWWSK..",
    "KWWSSWBBBWSSWWK.",
    "KWWSWBBBBBWSWWK.",
    "KWSSWWBWBWWSSWK.",
    ".KSSSWWWWWSSSK..",
    "..KKKKKKKKKKK...",
]

# 4. B3
SPRITE_BATERAI = [
    "......KKKK......",
    ".....KGGGGK.....",
    "....KKKKKKKK....",
    "....KOOOOOOK....",
    "....KOOKKOOK....",
    "....KOKKKKOK....",
    "....KOOKKOOK....",
    "....KKKKKKKK....",
    "....KDDDDDDK....",
    "....KDDDDDDK....",
    "....KDDKKDDK....",
    "....KDDDDDDK....",
    "....KDDDDDDK....",
    ".....KKKKKK.....",
]

SPRITE_LAMPU = [
    ".....KKKKKK.....",
    "...KKyWWWWyKK...",
    "..KyWWWWWWWWyK..",
    "..KyWWYYYYWWyK..",
    "..KyWWyWWyWWyK..",
    "...KyYYYYYYyK...",
    "....KYYYYYYK....",
    ".....KGGGGK.....",
    ".....KDDDDK.....",
    ".....KGGGGK.....",
    "......KKKK......",
]

SPRITE_PESTISIDA = [
    ".....KKKK.......",
    ".....KRRK.......",
    "....KRRRRK......",
    "...KRRRRRRK.....",
    "..KRRYYYYRRK....",
    "..KRYKKKKYRK....",
    "..KRYKRRKYRK....",
    "..KRYKKKKYRK....",
    "..KRRYYYYRRK....",
    "..KRRRRRRRRK....",
    "..KRRRRRRRRK....",
    "...KKKKKKKK.....",
]

SPRITE_OBAT_EXPIRED = [
    "..KKKKKKKKKK....",
    ".KSSSSSSSSSSK...",
    "KSSRWSSSSRWSSK..",
    "KSSRRSSSSRRSSK..",
    "KSSSSSSSSSSSSK..",
    "KSSRWSSSSRWSSK..",
    "KSSRRSSSSRRSSK..",
    ".KSSSSSSSSSSK...",
    "..KKKKKKKKKK....",
]


WASTE_SPRITES = {
    "kulit_buah": parse_sprite(SPRITE_KULIT_BUAH),
    "sisa_sayur": parse_sprite(SPRITE_SISA_SAYUR),
    "sisa_makanan": parse_sprite(SPRITE_SISA_MAKANAN),
    "daun_kering": parse_sprite(SPRITE_DAUN_KERING),
    "botol_plastik": parse_sprite(SPRITE_BOTOL_PLASTIK),
    "kardus": parse_sprite(SPRITE_KARDUS),
    "kertas": parse_sprite(SPRITE_KERTAS),
    "kaleng": parse_sprite(SPRITE_KALENG),
    "popok": parse_sprite(SPRITE_POPOK),
    "pembalut": parse_sprite(SPRITE_PEMBALUT),
    "tisu_kotor": parse_sprite(SPRITE_TISU_KOTOR),
    "baterai": parse_sprite(SPRITE_BATERAI),
    "lampu": parse_sprite(SPRITE_LAMPU),
    "pestisida": parse_sprite(SPRITE_PESTISIDA),
    "obat_expired": parse_sprite(SPRITE_OBAT_EXPIRED),
}


# ============================================================
# PROCEDURAL PIXEL ART ENVIRONMENT & CHARACTER HELPERS
# ============================================================

def draw_px_rect(draw: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int, fill, outline=None):
    if w <= 0 or h <= 0:
        return
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=fill, outline=outline)


def draw_pixel_cloud(draw: ImageDraw.ImageDraw, cx: int, cy: int, scale: int = 1):
    blocks = [
        (-10 * scale, 0, 22 * scale, 6 * scale, (226, 245, 255, 255)),
        (-8 * scale, -4 * scale, 16 * scale, 7 * scale, (255, 255, 255, 255)),
        (-4 * scale, -7 * scale, 9 * scale, 5 * scale, (255, 255, 255, 255)),
        (3 * scale, -5 * scale, 7 * scale, 4 * scale, (255, 255, 255, 255)),
    ]
    for dx, dy, bw, bh, col in blocks:
        draw_px_rect(draw, cx + dx, cy + dy, bw, bh, col)


def draw_pixel_tree(draw: ImageDraw.ImageDraw, x: int, y: int, h: int = 48, sway: int = 0):
    # Trunk
    tw = max(4, h // 8)
    th = h // 2
    draw_px_rect(draw, x - tw // 2, y - th, tw, th, (120, 72, 36, 255))
    draw_px_rect(draw, x - tw // 2, y - th, 2, th, (152, 95, 52, 255))
    # Canopy layers
    cx = x + sway
    cy = y - th - h // 4
    r1 = int(h * 0.36)
    draw_px_rect(draw, cx - r1, cy - r1 // 2, r1 * 2, r1, (22, 101, 52, 255))
    draw_px_rect(draw, cx - r1 + 2, cy - r1 + 2, r1 * 2 - 4, r1, (34, 167, 74, 255))
    draw_px_rect(draw, cx - r1 // 2, cy - r1 - 2, r1 + 2, r1 // 2, (74, 222, 128, 255))


def draw_indonesian_house(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int = 96,
    h: int = 62,
    wall_col=(255, 243, 214, 255),
    roof_col=(214, 82, 48, 255),
    roof_dark=(166, 52, 28, 255),
    has_garden: bool = True,
):
    # Main wall
    wall_y = y - h
    draw_px_rect(draw, x, wall_y, w, h, wall_col, outline=(56, 46, 40, 255))
    # Wall lower skirting
    draw_px_rect(draw, x + 1, y - 9, w - 2, 8, (215, 200, 175, 255))

    # Terracotta pitched roof (stepped pixel triangle + eaves)
    roof_h = 26
    for row in range(roof_h):
        inset = int((roof_h - 1 - row) * 0.7)
        rx = x - 6 + inset
        rw = w + 12 - inset * 2
        if rw > 0:
            col = roof_col if (row % 4 != 0) else roof_dark
            draw_px_rect(draw, rx, wall_y - roof_h + row, rw, 1, col)
    # Roof outline edge
    draw_px_rect(draw, x - 7, wall_y, w + 14, 3, roof_dark)

    # Porch overhang / teras
    draw_px_rect(draw, x + 8, wall_y + 18, 28, 4, roof_dark)
    # Porch pillar
    draw_px_rect(draw, x + 10, wall_y + 22, 3, h - 22, (235, 225, 205, 255))

    # Door
    dx = x + 16
    dy = y - 34
    draw_px_rect(draw, dx, dy, 15, 33, (140, 82, 42, 255), outline=(56, 46, 40, 255))
    draw_px_rect(draw, dx + 3, dy + 4, 9, 10, (186, 118, 66, 255))
    draw_px_rect(draw, dx + 11, dy + 17, 2, 2, (250, 204, 21, 255))

    # Windows (2 panes with sky reflection)
    for wx in (x + 44, x + 68):
        wy = y - 38
        draw_px_rect(draw, wx, wy, 16, 18, (120, 72, 40, 255), outline=(56, 46, 40, 255))
        draw_px_rect(draw, wx + 2, wy + 2, 5, 14, (147, 220, 255, 255))
        draw_px_rect(draw, wx + 9, wy + 2, 5, 14, (147, 220, 255, 255))
        # Window highlight
        draw_px_rect(draw, wx + 3, wy + 3, 2, 5, (235, 249, 255, 255))

    if has_garden:
        # Low white fence + colorful potted plants
        draw_px_rect(draw, x - 12, y - 10, 12, 10, (240, 245, 248, 255))
        draw_px_rect(draw, x + w, y - 10, 14, 10, (240, 245, 248, 255))
        for fx in range(x - 11, x, 4):
            draw_px_rect(draw, fx, y - 13, 2, 13, (255, 255, 255, 255))
        for fx in range(x + w + 2, x + w + 13, 4):
            draw_px_rect(draw, fx, y - 13, 2, 13, (255, 255, 255, 255))
        # Flower pot
        draw_px_rect(draw, x + 36, y - 8, 7, 7, (180, 83, 40, 255))
        draw_px_rect(draw, x + 35, y - 13, 9, 5, (34, 197, 94, 255))
        draw_px_rect(draw, x + 37, y - 14, 2, 2, (244, 63, 94, 255))
        draw_px_rect(draw, x + 41, y - 13, 2, 2, (250, 204, 21, 255))


def draw_character(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    role: str = "ibu",
    t: float = 0.0,
    facing: int = 1,
    walking: bool = False,
    talking: bool = False,
    holding: str | None = None,
    scale: int = 2,
):
    """
    Draws an expressive Indonesian pixel-art family/worker character anchored at bottom-center (x, y).
    scale=2 yields ~24x44px at 480x270 (tall, expressive cartoon proportions!).
    """
    s = scale
    bob = int(abs(math.sin(t * 7.5)) * s) if walking else (int(math.sin(t * 2.5) > 0.7) * (s // 2))
    leg_swing = int(math.sin(t * 8.0) * 2 * s) if walking else 0
    arm_wave = int(math.sin(t * 5.0) * 2 * s) if (talking or walking) else 0

    def r(dx, dy, w, h, col):
        rx = x + (dx * facing if facing == 1 else -dx - w) * s
        ry = y + dy * s - bob
        draw_px_rect(draw, rx, ry, w * s, h * s, col)

    # Palette by role
    if role == "ibu":
        shirt = (20, 184, 166, 255)      # Teal tunic
        shirt_dark = (15, 118, 110, 255)
        pants = (51, 65, 85, 255)
        hijab = (225, 29, 72, 255)       # Warm rose-red hijab
        hijab_dark = (159, 18, 57, 255)
        h_offset = 0
    elif role == "bapak":
        shirt = (37, 99, 235, 255)       # Blue shirt
        shirt_dark = (29, 78, 216, 255)
        pants = (30, 41, 59, 255)
        hijab = None
        h_offset = 0
    elif role == "anak_p":
        shirt = (245, 158, 11, 255)      # Sunny amber tee
        shirt_dark = (217, 119, 6, 255)
        pants = (30, 64, 175, 255)
        hijab = None
        h_offset = 3  # Shorter
    elif role == "anak_l":
        shirt = (34, 197, 94, 255)       # Fresh green tee
        shirt_dark = (21, 128, 61, 255)
        pants = (51, 65, 85, 255)
        hijab = None
        h_offset = 3
    else:  # petugas
        shirt = (249, 115, 22, 255)      # Orange vest
        shirt_dark = (194, 65, 12, 255)
        pants = (30, 58, 138, 255)
        hijab = None
        h_offset = 0

    skin = (229, 169, 126, 255)
    skin_dark = (196, 134, 92, 255)
    hair = (38, 28, 26, 255)
    outline = (28, 34, 46, 255)

    # Legs (walking stride)
    ly_top = -7 + h_offset // 2
    draw_px_rect(draw, x - 3 * s + leg_swing // 2, y + ly_top * s, 2 * s, (7 - h_offset // 2) * s, pants)
    draw_px_rect(draw, x + 1 * s - leg_swing // 2, y + ly_top * s, 2 * s, (7 - h_offset // 2) * s, pants)
    # Shoes
    draw_px_rect(draw, x - 3 * s + leg_swing // 2, y - 2 * s, 3 * s, 2 * s, outline)
    draw_px_rect(draw, x + 1 * s - leg_swing // 2, y - 2 * s, 3 * s, 2 * s, outline)

    # Torso
    ty = -14 + h_offset
    th = 8 - h_offset // 2
    r(-4, ty, 8, th, shirt)
    r(-4, ty + th - 2, 8, 2, shirt_dark)
    if role == "ibu":
        # Apron accent
        r(-2, ty + 2, 5, th - 2, (254, 243, 199, 255))
    elif role == "petugas":
        # Reflective stripe on vest
        r(-4, ty + 3, 8, 1, (250, 204, 21, 255))

    # Back arm
    r(-5, ty + 1, 2, 5, skin)
    # Front arm (raised when holding or gesturing)
    front_arm_dy = ty + 1 - (2 if (holding or arm_wave > s // 2) else 0)
    r(3, front_arm_dy, 2, 5, skin)

    # Head
    hy = ty - 8
    r(-4, hy, 8, 8, skin)
    r(-4, hy + 6, 8, 2, skin_dark)

    # Hair / Hijab / Cap
    if hijab:
        r(-5, hy - 1, 10, 4, hijab)
        r(-5, hy + 2, 2, 7, hijab)
        r(-4, hy + 7, 8, 2, hijab_dark)
    elif role == "petugas":
        r(-4, hy - 2, 8, 3, (30, 58, 138, 255))
        r(-2, hy, 7, 1, (23, 37, 84, 255))
    elif role == "anak_p":
        r(-5, hy - 1, 10, 3, hair)
        r(-5, hy + 2, 2, 5, hair)
        r(-5, hy + 1, 2, 2, (244, 114, 182, 255))  # Hair clip
    else:
        r(-4, hy - 1, 8, 3, hair)
        r(-4, hy + 1, 2, 2, hair)

    # Eyes (blink occasionally)
    blinking = (int(t * 2.2) % 9 == 0) and ((t * 2.2) % 1.0 < 0.14)
    if blinking:
        r(0, hy + 4, 1, 1, outline)
        r(2, hy + 4, 1, 1, outline)
    else:
        r(0, hy + 3, 1, 2, outline)
        r(2, hy + 3, 1, 2, outline)

    # Mouth (animated when talking)
    if talking and int(t * 9) % 2 == 0:
        r(1, hy + 6, 2, 1, (185, 28, 28, 255))
    else:
        r(1, hy + 6, 2, 1, (150, 75, 60, 255))

    # Optional held waste item
    if holding and holding in WASTE_SPRITES:
        spr = WASTE_SPRITES[holding]
        hx = x + (5 * facing) * s - spr.width // 2
        hy_pos = y + (front_arm_dy - 4) * s - bob
        # Note: caller pastes onto base image if needed; handled cleanly in scene renderer!


def draw_pixel_bin(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    h: int,
    category: str,
    lid_open: float = 0.0,
    label_text: str | None = None,
):
    """Draw a bright color-coded pixel waste bin anchored at bottom-center (x, y)."""
    colors = {
        "organik": ((34, 197, 94, 255), (21, 128, 61, 255), (134, 239, 172, 255)),
        "anorganik": ((14, 165, 233, 255), (3, 105, 161, 255), (125, 211, 252, 255)),
        "residu": ((100, 116, 139, 255), (71, 85, 105, 255), (203, 213, 225, 255)),
        "b3": ((239, 68, 68, 255), (185, 28, 28, 255), (254, 202, 202, 255)),
        "mixed": ((120, 113, 108, 255), (87, 83, 78, 255), (214, 211, 209, 255)),
    }
    main_c, dark_c, hi_c = colors.get(category, colors["mixed"])
    bx = x - w // 2
    by = y - h

    # Body
    draw_px_rect(draw, bx + 2, by + 6, w - 4, h - 6, main_c, outline=(28, 34, 46, 255))
    # Shading & highlight
    draw_px_rect(draw, bx + 4, by + 8, 3, h - 10, hi_c)
    draw_px_rect(draw, bx + w - 6, by + 8, 3, h - 10, dark_c)

    # Category emblem on bin center
    cx, cy = x, by + h // 2 + 2
    draw_px_rect(draw, cx - 5, cy - 5, 10, 10, (255, 255, 255, 235))
    if category == "organik":
        # Leaf icon
        draw_px_rect(draw, cx - 3, cy - 2, 6, 4, dark_c)
        draw_px_rect(draw, cx - 1, cy - 4, 3, 2, main_c)
    elif category == "anorganik":
        # Recycle square arrows
        draw_px_rect(draw, cx - 3, cy - 3, 6, 2, main_c)
        draw_px_rect(draw, cx - 3, cy + 1, 6, 2, dark_c)
        draw_px_rect(draw, cx - 3, cy - 1, 2, 2, main_c)
        draw_px_rect(draw, cx + 1, cy - 1, 2, 2, dark_c)
    elif category == "residu":
        # Trash bag / X icon
        draw_px_rect(draw, cx - 3, cy - 1, 6, 4, dark_c)
        draw_px_rect(draw, cx - 2, cy - 3, 4, 2, main_c)
    elif category == "b3":
        # Warning exclamation
        draw_px_rect(draw, cx - 1, cy - 4, 2, 5, dark_c)
        draw_px_rect(draw, cx - 1, cy + 2, 2, 2, dark_c)

    # Lid (animated lift if lid_open > 0)
    lift = int(lid_open * 6)
    draw_px_rect(draw, bx, by + 2 - lift, w, 5, dark_c, outline=(28, 34, 46, 255))
    draw_px_rect(draw, x - 4, by - lift, 8, 2, (28, 34, 46, 255))
    # Wheels at bottom
    draw_px_rect(draw, bx + 2, y - 3, 4, 4, (28, 34, 46, 255))
    draw_px_rect(draw, bx + w - 6, y - 3, 4, 4, (28, 34, 46, 255))


def draw_gerobak_sampah(draw: ImageDraw.ImageDraw, x: int, y: int, full_level: float = 1.0):
    """Draw a friendly pixel-art neighborhood waste cart (gerobak sampah) at (x, y)."""
    # Cart body
    draw_px_rect(draw, x, y - 30, 48, 22, (59, 130, 246, 255), outline=(28, 34, 46, 255))
    draw_px_rect(draw, x + 2, y - 28, 44, 4, (147, 197, 253, 255))
    draw_px_rect(draw, x + 2, y - 14, 44, 4, (30, 64, 175, 255))
    # Handlebar
    draw_px_rect(draw, x - 10, y - 26, 10, 3, (71, 85, 105, 255))
    draw_px_rect(draw, x - 11, y - 28, 3, 6, (28, 34, 46, 255))
    # Wheels
    for wx in (x + 10, x + 38):
        draw_px_rect(draw, wx - 6, y - 10, 12, 12, (28, 34, 46, 255))
        draw_px_rect(draw, wx - 3, y - 7, 6, 6, (148, 163, 184, 255))
        draw_px_rect(draw, wx - 1, y - 5, 2, 2, (28, 34, 46, 255))
    # Trash pile inside cart if full_level > 0
    if full_level > 0.1:
        pile_h = int(10 * full_level)
        draw_px_rect(draw, x + 4, y - 30 - pile_h, 40, pile_h, (120, 113, 108, 255))
        draw_px_rect(draw, x + 8, y - 32 - pile_h, 12, 4, (56, 189, 248, 255))
        draw_px_rect(draw, x + 24, y - 31 - pile_h, 10, 4, (250, 204, 21, 255))
        draw_px_rect(draw, x + 16, y - 33 - pile_h, 8, 4, (248, 113, 113, 255))


def draw_composter_bin(draw: ImageDraw.ImageDraw, x: int, y: int, progress: float = 0.0):
    """Draw a neighborhood barrel composter transforming organic waste into rich compost."""
    # Barrel body
    draw_px_rect(draw, x - 20, y - 42, 40, 42, (22, 163, 74, 255), outline=(28, 34, 46, 255))
    draw_px_rect(draw, x - 18, y - 40, 6, 38, (74, 222, 128, 255))
    draw_px_rect(draw, x + 12, y - 40, 6, 38, (21, 128, 61, 255))
    # Ventilation slats
    for sy in (y - 32, y - 24, y - 16):
        draw_px_rect(draw, x - 8, sy, 16, 3, (20, 83, 45, 255))
    # Lid
    draw_px_rect(draw, x - 22, y - 46, 44, 5, (21, 128, 61, 255), outline=(28, 34, 46, 255))
    # Bottom hatch showing rich dark compost coming out when progress > 0.5
    if progress > 0.45:
        draw_px_rect(draw, x - 8, y - 10, 16, 9, (69, 39, 18, 255))
        mound_w = int(16 + 18 * min(1.0, (progress - 0.45) * 2.0))
        draw_px_rect(draw, x - mound_w // 2, y - 5, mound_w, 6, (92, 53, 24, 255))
        draw_px_rect(draw, x - mound_w // 3, y - 7, mound_w * 2 // 3, 3, (120, 72, 36, 255))
        if progress > 0.7:
            # Cute sprouting plant on the compost mound!
            draw_px_rect(draw, x - 1, y - 14, 2, 7, (22, 163, 74, 255))
            draw_px_rect(draw, x - 5, y - 16, 4, 3, (74, 222, 128, 255))
            draw_px_rect(draw, x + 1, y - 17, 4, 3, (34, 197, 94, 255))


def draw_bank_sampah_kiosk(draw: ImageDraw.ImageDraw, x: int, y: int):
    """Draw a cute pixel Bank Sampah booth with sign & weighing scale."""
    # Booth
    draw_px_rect(draw, x - 34, y - 48, 68, 48, (224, 242, 254, 255), outline=(28, 34, 46, 255))
    # Striped awning
    for i in range(0, 68, 8):
        col = (14, 165, 233, 255) if (i // 8) % 2 == 0 else (255, 255, 255, 255)
        draw_px_rect(draw, x - 34 + i, y - 52, 8, 8, col)
    draw_px_rect(draw, x - 36, y - 54, 72, 3, (3, 105, 161, 255))
    # Counter window
    draw_px_rect(draw, x - 24, y - 36, 48, 18, (186, 230, 253, 255), outline=(28, 34, 46, 255))
    draw_px_rect(draw, x - 26, y - 18, 52, 4, (168, 107, 50, 255))
    # Scale & coin icon on counter
    draw_px_rect(draw, x - 10, y - 28, 12, 10, (51, 65, 85, 255))
    draw_px_rect(draw, x - 8, y - 26, 8, 5, (255, 255, 255, 255))
    draw_px_rect(draw, x - 4, y - 25, 2, 3, (239, 68, 68, 255))
    # Gold coin / savings book
    draw_px_rect(draw, x + 10, y - 26, 9, 8, (250, 204, 21, 255), outline=(161, 98, 7, 255))


def draw_b3_safe_container(draw: ImageDraw.ImageDraw, x: int, y: int, lid_open: float = 0.0, compact: bool = False):
    """Draw a sturdy red-and-yellow labeled hazardous waste (B3) safe storage box."""
    w = 24 if compact else 44
    h = 24 if compact else 30
    hw = w // 2
    draw_px_rect(draw, x - hw, y - h, w, h, (220, 38, 38, 255), outline=(28, 34, 46, 255))
    draw_px_rect(draw, x - hw + 2, y - h + 2, w - 4, 3, (248, 113, 113, 255))
    # Yellow hazard band & exclamation
    band_h = 8 if compact else 10
    band_y = y - h // 2 - 2
    draw_px_rect(draw, x - hw + 3, band_y, w - 6, band_h, (250, 204, 21, 255))
    draw_px_rect(draw, x - 1, band_y + 1, 2, band_h - 4, (28, 34, 46, 255))
    draw_px_rect(draw, x - 1, band_y + band_h - 2, 2, 2, (28, 34, 46, 255))
    # Heavy-duty lid
    lift = int(lid_open * 5)
    draw_px_rect(draw, x - hw - 2, y - h - 4 - lift, w + 4, 5, (153, 27, 27, 255), outline=(28, 34, 46, 255))
    draw_px_rect(draw, x - 4, y - h - 6 - lift, 8, 2, (250, 204, 21, 255))


def draw_pixel_hills(draw: ImageDraw.ImageDraw, cam_x: int = 0, base_y: int = 166, vw: int = 480):
    """Draws soft stepped pixel-art tropical hills across the horizon."""
    # Back silhouette hill ridge
    for x in range(0, vw, 4):
        wx = x + int(cam_x * 0.25)
        h1 = 18 + int(12 * math.sin(wx * 0.025) + 6 * math.cos(wx * 0.06))
        draw_px_rect(draw, x, base_y - h1, 4, h1, (108, 196, 132, 255))
    # Front lush hedge/hill ridge
    for x in range(0, vw, 4):
        wx = x + int(cam_x * 0.45)
        h2 = 10 + int(6 * math.sin(wx * 0.04 + 1.2) + 4 * math.cos(wx * 0.08))
        draw_px_rect(draw, x, base_y - h2, 4, h2, (74, 174, 96, 255))


def draw_tps_bunker(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int = 96,
    fill_level: float = 0.85,
    pole_sign: bool = True,
):
    """
    Draws a grounded concrete TPS collection bay anchored at bottom-left (x, y)
    with stepped pixel trash mound and optional elevated pole sign.
    """
    wall_h = 26
    # Concrete bunker back wall & side curbs
    draw_px_rect(draw, x, y - wall_h, w, wall_h, (176, 186, 198, 255), outline=(51, 65, 85, 255))
    draw_px_rect(draw, x + 2, y - wall_h + 2, w - 4, 3, (226, 232, 240, 255))
    draw_px_rect(draw, x, y - 5, w, 5, (100, 116, 139, 255), outline=(51, 65, 85, 255))

    # Stepped waste mound inside bunker
    if fill_level > 0.05:
        mw = int((w - 14) * min(1.0, 0.45 + fill_level * 0.55))
        mh = int(10 + 36 * fill_level)
        mx = x + (w - mw) // 2
        # Main mound body (stepped layers)
        draw_px_rect(draw, mx, y - 4 - mh // 2, mw, mh // 2, (120, 113, 108, 255), outline=(42, 38, 36, 255))
        if mh > 14:
            draw_px_rect(draw, mx + 8, y - 4 - int(mh * 0.82), max(12, mw - 16), mh // 2, (142, 133, 126, 255), outline=(42, 38, 36, 255))
        if fill_level > 0.5:
            draw_px_rect(draw, mx + 18, y - 4 - mh, max(10, mw - 36), max(6, mh // 4), (168, 158, 148, 255), outline=(42, 38, 36, 255))
        # Recognizable waste flecks peeking out when mixed
        if fill_level > 0.45:
            draw_px_rect(draw, mx + 10, y - 12, 8, 4, (56, 189, 248, 255))
            draw_px_rect(draw, mx + mw - 20, y - 16, 8, 4, (250, 204, 21, 255))
            draw_px_rect(draw, mx + mw // 2 - 4, y - 22, 7, 4, (239, 68, 68, 255))

    # Tall elevated pole sign on left edge so sign never collides with trash pile
    if pole_sign:
        px = x + 6
        draw_px_rect(draw, px, y - 68, 3, 44, (71, 85, 105, 255))
        draw_px_rect(draw, px - 2, y - 82, 48, 15, (220, 38, 38, 255) if fill_level > 0.5 else (71, 85, 105, 255), outline=(28, 34, 46, 255))

