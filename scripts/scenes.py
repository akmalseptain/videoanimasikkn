"""
Scene choreographers for the 5 educational 2D pixel-art scenes.
Renders 480x270 pixel art canvas, upscales 4x NEAREST to 1920x1080,
and composites crisp pixel-bordered Indonesian UI cards and labels.
"""
from __future__ import annotations
import math
from PIL import Image, ImageDraw

from pixel_sprites import (
    WASTE_SPRITES,
    draw_b3_safe_container,
    draw_bank_sampah_kiosk,
    draw_character,
    draw_composter_bin,
    draw_gerobak_sampah,
    draw_indonesian_house,
    draw_pixel_bin,
    draw_pixel_cloud,
    draw_pixel_hills,
    draw_pixel_tree,
    draw_px_rect,
    draw_tps_bunker,
)
from pixel_ui import (
    FontPack,
    draw_centered_text,
    draw_emphasis_banner,
    draw_pixel_panel,
    draw_scene_pill,
)

VW, VH = 480, 270
W, H = 1920, 1080


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def ease_in_out(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return x * x * (3.0 - 2.0 * x)


def paste_sprite(canvas: Image.Image, key: str, cx: int, cy: int, scale: int = 1):
    spr = WASTE_SPRITES[key]
    if scale != 1:
        spr = spr.resize((spr.width * scale, spr.height * scale), Image.Resampling.NEAREST)
    canvas.alpha_composite(spr, (int(cx - spr.width // 2), int(cy - spr.height // 2)))


def draw_sky_backdrop(
    px_img: Image.Image,
    t: float,
    polluted: float = 0.0,
    cloud_offset: float = 0.0,
    horizon_y: int = 180,
):
    draw = ImageDraw.Draw(px_img)
    # Stepped pixel sky bands down to horizon_y
    bands = [
        (0, 48, (94, 200, 242, 255), (148, 163, 184, 255)),
        (48, 96, (132, 218, 250, 255), (176, 186, 198, 255)),
        (96, 148, (176, 236, 255, 255), (203, 213, 225, 255)),
        (148, horizon_y, (212, 246, 255, 255), (222, 226, 232, 255)),
    ]
    for y0, y1, clean_c, dirty_c in bands:
        if y1 <= y0:
            continue
        col = tuple(int(clean_c[i] * (1 - polluted) + dirty_c[i] * polluted) for i in range(4))
        draw_px_rect(draw, 0, y0, VW, y1 - y0, col)

    # Pixel sun (top right)
    if polluted < 0.7:
        sun_x, sun_y = 420, 34
        draw_px_rect(draw, sun_x - 10, sun_y - 10, 20, 20, (254, 240, 138, 255))
        draw_px_rect(draw, sun_x - 7, sun_y - 7, 14, 14, (250, 204, 21, 255))

    # Drifting clouds
    for bx, by, sc in [(70, 36, 2), (210, 52, 1), (340, 28, 2), (460, 58, 1)]:
        cx = int((bx - t * 4.5 - cloud_offset) % (VW + 80)) - 40
        draw_pixel_cloud(draw, cx, by, scale=sc)


def draw_stink_and_flies(draw: ImageDraw.ImageDraw, x: int, y: int, t: float, count: int = 3):
    for i in range(count):
        ox = x + (i - count // 2) * 14
        oy = y - int((t * 14 + i * 7) % 16)
        wave = int(math.sin(t * 7 + i) * 2)
        draw_px_rect(draw, ox + wave, oy, 2, 3, (132, 204, 22, 220))
        draw_px_rect(draw, ox - wave, oy - 3, 2, 2, (101, 163, 13, 200))
        fx = x + int(math.sin(t * 5.3 + i * 2.1) * 16)
        fy = y - 10 + int(math.cos(t * 6.7 + i * 1.7) * 6)
        draw_px_rect(draw, fx, fy, 2, 1, (28, 34, 46, 255))


def draw_sparkle(draw: ImageDraw.ImageDraw, x: int, y: int, t: float, color=(250, 204, 21, 255)):
    phase = (t * 3.0) % 1.0
    if phase < 0.7:
        arm = 2 if phase < 0.35 else 3
        draw_px_rect(draw, x - arm, y, arm * 2 + 1, 1, color)
        draw_px_rect(draw, x, y - arm, 1, arm * 2 + 1, color)


# ============================================================
# SCENE 1: PEMBUKA — MASALAH SAMPAH (00:00 - 00:19.5)
# ============================================================
def render_scene1(t: float, dur: float, fonts: FontPack) -> Image.Image:
    px_img = Image.new("RGBA", (VW, VH), (0, 0, 0, 255))

    # Camera pan: clean Lebakgede neighborhood (0..6.5s) -> family house (6.5..16.2s) -> TPS (16.2..25.0s)
    if t < 6.5:
        cam_x = int(90 * ease_in_out(t / 6.5))
    elif t < 16.2:
        cam_x = 90
    else:
        cam_x = 90 + int(235 * ease_in_out((t - 16.2) / 5.8))

    polluted = max(0.0, min(0.42, (cam_x - 160) / 340.0))
    draw_sky_backdrop(px_img, t, polluted=polluted, cloud_offset=cam_x * 0.2, horizon_y=172)
    draw = ImageDraw.Draw(px_img)

    # Stepped organic pixel hills
    draw_pixel_hills(draw, cam_x=cam_x, base_y=168, vw=VW)

    # Ground: lawn + sidewalk + asphalt street
    draw_px_rect(draw, 0, 166, VW, 40, (104, 198, 76, 255))
    draw_px_rect(draw, 0, 166, VW, 4, (134, 224, 96, 255))
    draw_px_rect(draw, 0, 204, VW, 10, (203, 213, 225, 255))
    draw_px_rect(draw, 0, 214, VW, 56, (78, 86, 100, 255))
    for dx in range(-40, 880, 36):
        rx = dx - (cam_x % 36)
        draw_px_rect(draw, rx, 240, 18, 3, (241, 245, 249, 255))

    sway = int(round(math.sin(t * 2.0) * 1.2))
    # Neighbor house 1 (clean)
    draw_indonesian_house(
        draw,
        22 - cam_x,
        196,
        w=92,
        h=58,
        wall_col=(242, 249, 255, 255),
        roof_col=(59, 130, 246, 255),
        roof_dark=(30, 64, 175, 255),
    )
    draw_pixel_tree(draw, 146 - cam_x, 194, h=52, sway=sway)

    # Main family house
    house_x = 205 - cam_x
    draw_indonesian_house(draw, house_x, 196, w=104, h=64)
    draw_pixel_tree(draw, house_x - 24, 195, h=46, sway=-sway)

    # Family characters outside house
    draw_character(draw, house_x + 42, 204, role="ibu", t=t, facing=1, talking=(6.2 < t < 16.2), scale=2)
    draw_character(draw, house_x + 68, 204, role="bapak", t=t + 0.5, facing=-1, scale=2)

    # Mixed bin near gate overflowing as waste generates
    bin_x = house_x + 124
    bin_y = 206
    draw_pixel_bin(draw, bin_x, bin_y, 24, 30, "mixed", lid_open=0.5 if 11.2 < t < 16.5 else 0.15)
    if t > 12.2:
        draw_px_rect(draw, bin_x + 14, bin_y - 11, 11, 11, (71, 85, 105, 255), outline=(28, 34, 46, 255))
        draw_px_rect(draw, bin_x - 22, bin_y - 9, 10, 9, (51, 65, 85, 255), outline=(28, 34, 46, 255))
        draw_stink_and_flies(draw, bin_x, bin_y - 34, t, count=2)

    # Animated floating waste popping from house into mixed bin synced to 1b (11.25..16.06s)
    pop_items = [
        (11.3, 12.8, "sisa_makanan"),
        (12.6, 14.0, "botol_plastik"),
        (13.8, 15.2, "kardus"),
        (14.9, 16.3, "kulit_buah"),
    ]
    for t0, t1, spr_key in pop_items:
        if t0 <= t <= t1:
            p = (t - t0) / (t1 - t0)
            sx = house_x + 48 + int((bin_x - (house_x + 48)) * p)
            sy = 164 - int(math.sin(p * math.pi) * 32) + int(p * 14)
            paste_sprite(px_img, spr_key, sx, sy, scale=1)

    # Sanitation worker enters from right-of-house starting at t=15.8s and pushes gerobak toward TPS
    if t >= 15.8:
        move_p = ease_in_out(max(0.0, (t - 16.0) / 5.8))
        cart_world_x = 345 + int(move_p * 198)
        cart_sx = cart_world_x - cam_x
        draw_character(draw, cart_sx - 16, 224, role="petugas", t=t, facing=1, walking=(16.0 < t < 21.8), scale=2)
        draw_gerobak_sampah(draw, cart_sx, 224, full_level=1.0)

    # Grounded TPS / TPA bunker on the right
    tps_x = 610 - cam_x
    if tps_x < VW + 80:
        growth = 0.55 + 0.45 * ease_out_cubic(max(0.0, (t - 19.0) / 4.8))
        draw_tps_bunker(draw, tps_x, 206, w=126, fill_level=growth, pole_sign=True)
        draw_stink_and_flies(draw, tps_x + 82, 152, t, count=4)

    out = px_img.resize((W, H), Image.Resampling.NEAREST)
    ui_draw = ImageDraw.Draw(out)

    # TPS / TPA pole sign label
    if tps_x < VW + 40:
        draw_centered_text(ui_draw, (tps_x + 28) * 4, (206 - 75) * 4, "TPS / TPA", fonts.badge, fill=(255, 255, 255, 255))

    draw_scene_pill(out, "KKN LEBAKGEDE · RW 08 – 11", fonts, accent=(21, 128, 61, 255))

    # Opening Title Card (0.0s..6.6s)
    if t < 6.6:
        fade = 1.0 if t < 5.6 else max(0.0, 1.0 - (t - 5.6) / 1.0)
        card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw_pixel_panel(
            card,
            (220, 114, 1700, 344),
            fill=(255, 253, 242, 248),
            accent_top=(21, 128, 61, 255),
        )
        cd = ImageDraw.Draw(card)
        draw_centered_text(cd, 960, 180, "PILAH SAMPAH DARI RUMAH", fonts.title_lg, fill=(21, 128, 61, 255))
        draw_centered_text(cd, 960, 252, "LINGKUNGAN BERSIH DIMULAI DARI KITA", fonts.card_head, fill=(28, 34, 46, 255))
        draw_centered_text(cd, 960, 304, "Kelurahan Lebakgede · RW 08, RW 09, RW 10 & RW 11", fonts.label_sm, fill=(21, 128, 61, 255))
        if fade < 0.99:
            r, g, b, a = card.split()
            a = a.point(lambda v: int(v * fade))
            card = Image.merge("RGBA", (r, g, b, a))
        out.alpha_composite(card)

    if t > 16.2:
        a = min(1.0, (t - 16.2) / 0.5)
        draw_emphasis_banner(out, "Semua berawal dari rumah.", fonts, y_center=992, accent_color=(234, 88, 12, 255), alpha_scale=a)

    return out


# ============================================================
# SCENE 2: MENGENAL JENIS SAMPAH (dur=29.2s)
# ============================================================
SCENE2_CARDS = [
    {
        "id": "organik",
        "title": "1. SAMPAH ORGANIK",
        "subtitle": "Sisa makhluk hidup (mudah terurai)",
        "box": (72, 148, 932, 568),
        "bg": (240, 253, 244, 248),
        "accent": (22, 163, 74, 255),
        "title_col": (20, 83, 45, 255),
        "active_window": (5.2, 11.2),
        "items": [
            ("kulit_buah", "Kulit buah", 5.5),
            ("sisa_sayur", "Sisa sayuran", 6.5),
            ("sisa_makanan", "Sisa makanan", 7.4),
            ("daun_kering", "Daun kering", 8.3),
        ],
    },
    {
        "id": "anorganik",
        "title": "2. SAMPAH ANORGANIK",
        "subtitle": "Dapat dimanfaatkan & didaur ulang",
        "box": (988, 148, 1848, 568),
        "bg": (240, 249, 255, 248),
        "accent": (2, 132, 199, 255),
        "title_col": (12, 74, 110, 255),
        "active_window": (11.2, 17.9),
        "items": [
            ("botol_plastik", "Botol plastik", 10.6),
            ("kardus", "Kardus", 11.7),
            ("kertas", "Kertas", 12.7),
            ("kaleng", "Kaleng", 13.7),
        ],
    },
    {
        "id": "residu",
        "title": "3. SAMPAH RESIDU",
        "subtitle": "Sulit didaur ulang oleh fasilitas umum",
        "box": (72, 600, 932, 1020),
        "bg": (248, 250, 252, 248),
        "accent": (71, 85, 105, 255),
        "title_col": (30, 41, 59, 255),
        "active_window": (17.9, 24.5),
        "items": [
            ("popok", "Popok bekas", 17.2),
            ("pembalut", "Pembalut bekas", 18.4),
            ("tisu_kotor", "Tisu kotor", 19.6),
        ],
    },
    {
        "id": "b3",
        "title": "4. SAMPAH B3 (BERBAHAYA)",
        "subtitle": "Wajib dipisah — penanganan khusus!",
        "box": (988, 600, 1848, 1020),
        "bg": (254, 242, 242, 248),
        "accent": (220, 38, 38, 255),
        "title_col": (127, 29, 29, 255),
        "active_window": (24.5, 32.5),
        "items": [
            ("baterai", "Baterai bekas", 23.2),
            ("lampu", "Lampu tertentu", 24.3),
            ("pestisida", "Kemasan pestisida", 25.4),
            ("obat_expired", "Obat kedaluwarsa", 26.5),
        ],
    },
]


def render_scene2(t: float, dur: float, fonts: FontPack) -> Image.Image:
    px_img = Image.new("RGBA", (VW, VH), (0, 0, 0, 255))
    # Extend sky seamlessly down to grass at y=224 (no black band!)
    draw_sky_backdrop(px_img, t, polluted=0.0, horizon_y=224)
    draw = ImageDraw.Draw(px_img)
    draw_pixel_hills(draw, cam_x=int(t * 2), base_y=224, vw=VW)
    draw_px_rect(draw, 0, 224, VW, 46, (104, 198, 76, 255))
    draw_px_rect(draw, 0, 224, VW, 4, (134, 224, 96, 255))

    out = px_img.resize((W, H), Image.Resampling.NEAREST)

    draw_emphasis_banner(
        out,
        "Kenali jenisnya, pilah sampahnya!",
        fonts,
        y_center=76,
        bg_color=(255, 253, 240, 250),
        accent_color=(21, 128, 61, 255),
    )

    for idx, card in enumerate(SCENE2_CARDS):
        appear_t = 0.35 + idx * 0.45
        if t < appear_t:
            continue
        pop_p = ease_out_cubic((t - appear_t) / 0.5)
        x1, y1, x2, y2 = card["box"]
        y_off = int((1.0 - pop_p) * 32)
        box = (x1, y1 + y_off, x2, y2 + y_off)

        w0, w1 = card["active_window"]
        is_active = w0 <= t <= w1

        border_col = (234, 179, 8, 255) if is_active else (28, 34, 46, 255)
        draw_pixel_panel(
            out,
            box,
            fill=card["bg"],
            border=border_col,
            accent_top=card["accent"],
        )

        d = ImageDraw.Draw(out)
        draw_centered_text(d, (x1 + x2) // 2, y1 + y_off + 54, card["title"], fonts.card_head, fill=card["title_col"])
        draw_centered_text(d, (x1 + x2) // 2, y1 + y_off + 96, card["subtitle"], fonts.label_sm, fill=(71, 85, 105, 255))

        if is_active:
            badge_x = x2 - 140
            badge_y = y1 + y_off + 36
            draw_pixel_panel(out, (badge_x, badge_y, x2 - 20, badge_y + 36), fill=card["accent"], shadow=(0, 0, 0, 0))
            d = ImageDraw.Draw(out)
            draw_centered_text(d, (badge_x + x2 - 20) // 2, badge_y + 18, "FOKUS", fonts.badge, fill=(255, 255, 255, 255))

        items = card["items"]
        n_items = len(items)
        card_w = x2 - x1 - 48
        slot_w = card_w // n_items
        for i_idx, (spr_key, item_label, _item_t) in enumerate(items):
            cx = x1 + 24 + slot_w * i_idx + slot_w // 2
            cy = y1 + y_off + 232

            if t < appear_t + 0.3:
                continue
            item_t = w0 + 0.6 + i_idx * ((w1 - w0 - 1.5) / max(1, n_items))
            item_active = is_active and (t >= item_t)
            bounce = int(abs(math.sin((t - item_t) * 5.0)) * 14) if (item_active and t < item_t + 2.0) else 0
            scale = 6 if item_active else 5

            ped_col = (255, 255, 255, 236) if not item_active else (254, 249, 195, 248)
            draw_pixel_panel(
                out,
                (cx - 84, cy - 72, cx + 84, cy + 72),
                fill=ped_col,
                border=card["accent"] if item_active else (148, 163, 184, 255),
                shadow=(0, 0, 0, 0),
            )

            spr = WASTE_SPRITES[spr_key]
            spr_big = spr.resize((spr.width * scale, spr.height * scale), Image.Resampling.NEAREST)
            out.alpha_composite(spr_big, (cx - spr_big.width // 2, cy - spr_big.height // 2 - bounce))

            d = ImageDraw.Draw(out)
            if len(item_label) > 14 and " " in item_label:
                parts = item_label.split(" ", 1)
                draw_centered_text(d, cx, y1 + y_off + 338, parts[0], fonts.label_md, fill=(28, 34, 46, 255))
                draw_centered_text(d, cx, y1 + y_off + 368, parts[1], fonts.label_md, fill=(28, 34, 46, 255))
            else:
                draw_centered_text(d, cx, y1 + y_off + 348, item_label, fonts.label_md, fill=(28, 34, 46, 255))

    return out


# ============================================================
# SCENE 3: CARA MENGELOLA SAMPAH (dur=24.5s)
# ============================================================
def render_scene3(t: float, dur: float, fonts: FontPack) -> Image.Image:
    px_img = Image.new("RGBA", (VW, VH), (236, 253, 245, 255))
    draw = ImageDraw.Draw(px_img)
    draw_px_rect(draw, 0, 0, VW, 32, (132, 218, 250, 255))

    quads = [
        ("organik", 6, 34, 237, 148, (4.6, 7.8), (220, 252, 231, 255), (22, 163, 74, 255)),
        ("anorganik", 243, 34, 474, 148, (7.8, 14.4), (224, 242, 254, 255), (2, 132, 199, 255)),
        ("residu", 6, 152, 237, 266, (14.4, 19.0), (241, 245, 249, 255), (71, 85, 105, 255)),
        ("b3", 243, 152, 474, 266, (19.0, 24.5), (254, 226, 226, 255), (220, 38, 38, 255)),
    ]

    for qname, x1, y1, x2, y2, (w0, w1), sky_col, accent_col in quads:
        qw, qh = x2 - x1, y2 - y1
        draw_px_rect(draw, x1, y1, qw, qh, sky_col)
        ground_y = y2 - 30
        if qname in ("organik", "anorganik"):
            draw_px_rect(draw, x1, ground_y, qw, 30, (116, 212, 92, 255))
        elif qname == "residu":
            draw_px_rect(draw, x1, ground_y, qw, 30, (148, 163, 184, 255))
        else:
            draw_px_rect(draw, x1, ground_y, qw, 30, (203, 213, 225, 255))

        is_active = w0 <= t <= w1
        prog = max(0.0, min(1.0, (t - w0) / max(1.0, (w1 - w0)))) if t >= w0 else 0.0

        if qname == "organik":
            draw_character(draw, x1 + 48, ground_y + 4, role="ibu", t=t, facing=1, talking=is_active, scale=2)
            draw_composter_bin(draw, x1 + 154, ground_y + 4, progress=prog)
            if 0.05 < prog < 0.5:
                p = (prog - 0.05) / 0.45
                ix = x1 + 60 + int(94 * p)
                iy = ground_y - 24 - int(math.sin(p * math.pi) * 24)
                paste_sprite(px_img, "kulit_buah", ix, iy, scale=1)
                paste_sprite(px_img, "sisa_sayur", ix - 14, iy + 4, scale=1)
            if prog > 0.65:
                draw_sparkle(draw, x1 + 154, ground_y - 24, t, (34, 197, 94, 255))
                draw_sparkle(draw, x1 + 174, ground_y - 12, t + 0.4, (250, 204, 21, 255))

        elif qname == "anorganik":
            walk_p = min(1.0, prog * 1.5)
            bx = x1 + 42 + int(walk_p * 42)
            draw_character(draw, bx, ground_y + 4, role="bapak", t=t, facing=1, walking=(is_active and walk_p < 1.0), talking=is_active, scale=2)
            draw_bank_sampah_kiosk(draw, x1 + 168, ground_y + 4)
            if prog < 0.7:
                paste_sprite(px_img, "botol_plastik", bx + 16, ground_y - 18, scale=1)
                paste_sprite(px_img, "kardus", bx + 28, ground_y - 12, scale=1)
            else:
                draw_sparkle(draw, x1 + 178, ground_y - 36, t, (250, 204, 21, 255))
                draw_sparkle(draw, x1 + 152, ground_y - 42, t + 0.3, (56, 189, 248, 255))

        elif qname == "residu":
            draw_pixel_bin(draw, x1 + 66, ground_y + 4, 24, 30, "residu", lid_open=0.4 if 0.1 < prog < 0.5 else 0.0)
            if 0.08 < prog < 0.48:
                p = (prog - 0.08) / 0.4
                paste_sprite(px_img, "popok", x1 + 40 + int(26 * p), ground_y - 32 - int(math.sin(p * math.pi) * 16), scale=1)
            cart_x = x1 + 126 + int(max(0.0, prog - 0.35) * 48)
            draw_character(draw, cart_x - 14, ground_y + 4, role="petugas", t=t, facing=1, walking=(is_active and prog > 0.35), scale=2)
            draw_gerobak_sampah(draw, min(x2 - 52, cart_x), ground_y + 4, full_level=0.35)

        elif qname == "b3":
            draw_character(draw, x1 + 48, ground_y + 4, role="anak_p", t=t, facing=1, talking=is_active, scale=2)
            lid_o = 0.6 if 0.1 < prog < 0.55 else 0.0
            draw_b3_safe_container(draw, x1 + 150, ground_y + 4, lid_open=lid_o)
            if 0.08 < prog < 0.55:
                p = (prog - 0.08) / 0.47
                ix = x1 + 64 + int(86 * p)
                iy = ground_y - 26 - int(math.sin(p * math.pi) * 20)
                paste_sprite(px_img, "baterai", ix, iy, scale=1)
                paste_sprite(px_img, "pestisida", ix - 14, iy + 2, scale=1)
            if prog >= 0.55:
                draw_sparkle(draw, x1 + 150, ground_y - 42, t, (250, 204, 21, 255))

        b_col = (234, 179, 8, 255) if is_active else (28, 34, 46, 255)
        draw.rectangle([x1, y1, x2, y2], outline=b_col, width=2 if is_active else 1)

    out = px_img.resize((W, H), Image.Resampling.NEAREST)

    draw_emphasis_banner(
        out,
        "PILAH  —  OLAH  —  MANFAATKAN",
        fonts,
        y_center=68,
        bg_color=(255, 253, 240, 250),
        accent_color=(21, 128, 61, 255),
    )

    q_labels = [
        ("1. ORGANIK", "Diolah menjadi Kompos", 48, 154, (22, 163, 74, 255), (4.6, 7.8)),
        ("2. ANORGANIK", "Bersih & kering ke Bank Sampah / Pengepul", 996, 154, (2, 132, 199, 255), (7.8, 14.4)),
        ("3. RESIDU", "Diangkut Layanan Persampahan", 48, 626, (71, 85, 105, 255), (14.4, 19.0)),
        ("4. B3 (TERPISAH)", "Wadah Aman ke Fasilitas Khusus", 996, 626, (220, 38, 38, 255), (19.0, 24.5)),
    ]
    for title, desc, qx, qy, accent, (w0, w1) in q_labels:
        active = w0 <= t <= w1
        draw_pixel_panel(out, (qx, qy, qx + 250, qy + 42), fill=accent, shadow=(0, 0, 0, 80))
        d = ImageDraw.Draw(out)
        draw_centered_text(d, qx + 125, qy + 21, title, fonts.badge, fill=(255, 255, 255, 255))

        by = qy + 372
        draw_pixel_panel(
            out,
            (qx + 16, by, qx + 868, by + 56),
            fill=(255, 255, 255, 245) if not active else (254, 249, 195, 250),
            border=accent if active else (28, 34, 46, 255),
            shadow=(0, 0, 0, 70),
        )
        d = ImageDraw.Draw(out)
        draw_centered_text(d, qx + 442, by + 28, desc, fonts.label_lg, fill=(28, 34, 46, 255))

    return out


# ============================================================
# SCENE 4: MANFAAT MENGURANGI SAMPAH KE TPS/TPA (dur=16.0s)
# ============================================================
def render_scene4(t: float, dur: float, fonts: FontPack) -> Image.Image:
    px_img = Image.new("RGBA", (VW, VH), (0, 0, 0, 255))
    draw = ImageDraw.Draw(px_img)

    # Left half: BEFORE (mixed -> huge TPS load)
    draw_px_rect(draw, 0, 0, 239, 180, (198, 206, 214, 255))
    draw_px_rect(draw, 0, 180, 239, 90, (132, 138, 128, 255))

    # Right half: AFTER (sorted -> small neat TPS load + clean green home)
    draw_px_rect(draw, 241, 0, 239, 180, (132, 218, 250, 255))
    draw_pixel_cloud(draw, 310, 46, scale=1)
    draw_pixel_cloud(draw, 420, 36, scale=2)
    # Right stepped green hill
    for x in range(241, 480, 4):
        h_val = 10 + int(6 * math.sin(x * 0.04) + 3 * math.cos(x * 0.08))
        draw_px_rect(draw, x, 180 - h_val, 4, h_val, (84, 184, 102, 255))
    draw_px_rect(draw, 241, 180, 239, 90, (104, 198, 76, 255))
    draw_px_rect(draw, 241, 180, 239, 4, (134, 224, 96, 255))

    # Divider
    draw_px_rect(draw, 238, 0, 4, VH, (28, 34, 46, 255))

    # LEFT: House + overflowing mixed bin + massive TPS bunker
    draw_indonesian_house(
        draw,
        12,
        184,
        w=74,
        h=48,
        wall_col=(224, 222, 214, 255),
        roof_col=(168, 92, 74, 255),
        roof_dark=(120, 62, 52, 255),
        has_garden=False,
    )
    draw_pixel_bin(draw, 104, 192, 20, 26, "mixed", lid_open=0.6)
    paste_sprite(px_img, "botol_plastik", 94, 160, scale=1)
    paste_sprite(px_img, "kulit_buah", 114, 158, scale=1)

    draw_tps_bunker(draw, 134, 194, w=94, fill_level=0.95, pole_sign=True)
    draw_stink_and_flies(draw, 196, 138, t, count=3)

    # RIGHT: Clean home + smiling Ibu & Anak + Compost + Bank Sampah bin + Small Residu TPS bunker
    sway = int(round(math.sin(t * 2.2) * 1.2))
    draw_pixel_tree(draw, 258, 184, h=42, sway=sway)
    draw_indonesian_house(draw, 272, 184, w=76, h=50)
    draw_character(draw, 356, 192, role="ibu", t=t, facing=1, talking=(t > 7.5), scale=2)

    draw_composter_bin(draw, 392, 194, progress=0.85)
    draw_pixel_bin(draw, 424, 194, 16, 22, "anorganik", lid_open=0.0)
    # Grounded small TPS bunker on far right for Residu only!
    draw_tps_bunker(draw, 438, 194, w=36, fill_level=0.22, pole_sign=False)
    if t > 7.5:
        draw_sparkle(draw, 312, 126, t, (250, 204, 21, 255))
        draw_sparkle(draw, 392, 142, t + 0.5, (74, 222, 128, 255))

    out = px_img.resize((W, H), Image.Resampling.NEAREST)
    d_world = ImageDraw.Draw(out)
    # TPS labels on bunkers
    draw_centered_text(d_world, (134 + 28) * 4, (194 - 75) * 4, "TPS PENUH", fonts.badge, fill=(255, 255, 255, 255))
    draw_centered_text(d_world, 456 * 4, 154 * 4, "TPS", fonts.badge, fill=(51, 65, 85, 255))

    # Top labels SEBELUM vs SESUDAH
    draw_pixel_panel(out, (200, 40, 760, 114), fill=(254, 226, 226, 248), accent_top=(220, 38, 38, 255))
    draw_pixel_panel(out, (1160, 40, 1720, 114), fill=(220, 252, 231, 248), accent_top=(22, 163, 74, 255))
    d = ImageDraw.Draw(out)
    draw_centered_text(d, 480, 80, "SEBELUM — Tercampur", fonts.card_head, fill=(153, 27, 27, 255))
    draw_centered_text(d, 1440, 80, "SESUDAH — Dipilah dari Rumah", fonts.card_head, fill=(20, 83, 45, 255))

    # Volume comparison gauges
    draw_pixel_panel(out, (80, 808, 880, 912), fill=(255, 255, 255, 244))
    d = ImageDraw.Draw(out)
    d.text((110, 824), "Volume Sampah ke TPS / TPA:", font=fonts.label_md, fill=(28, 34, 46, 255))
    d.rectangle([110, 864, 840, 892], fill=(226, 232, 240, 255), outline=(28, 34, 46, 255), width=3)
    d.rectangle([113, 867, 810, 889], fill=(239, 68, 68, 255))

    red_p = ease_in_out(max(0.0, min(1.0, (t - 2.0) / 5.5)))
    fill_frac = 0.85 - 0.60 * red_p
    draw_pixel_panel(out, (1040, 808, 1840, 912), fill=(255, 255, 255, 244))
    d = ImageDraw.Draw(out)
    d.text((1070, 824), "Hanya Residu ke TPS (Berkurang Drastis!):", font=fonts.label_md, fill=(20, 83, 45, 255))
    d.rectangle([1070, 864, 1800, 892], fill=(226, 232, 240, 255), outline=(28, 34, 46, 255), width=3)
    bar_w = int((1800 - 1076) * fill_frac)
    d.rectangle([1073, 867, 1073 + bar_w, 889], fill=(34, 197, 94, 255))

    draw_emphasis_banner(out, "Kurangi sampah, jaga lingkungan!", fonts, y_center=992, accent_color=(21, 128, 61, 255))
    return out


# ============================================================
# SCENE 5: PENUTUP DAN AJAKAN (01:36.5 - 01:52.5, dur=16.0s)
# ============================================================
def render_scene5(t: float, dur: float, fonts: FontPack) -> Image.Image:
    px_img = Image.new("RGBA", (VW, VH), (0, 0, 0, 255))
    draw_sky_backdrop(px_img, t, polluted=0.0, horizon_y=172)
    draw = ImageDraw.Draw(px_img)

    draw_pixel_hills(draw, cam_x=int(t * 1.5), base_y=168, vw=VW)

    draw_px_rect(draw, 0, 166, VW, 52, (104, 198, 76, 255))
    draw_px_rect(draw, 0, 166, VW, 4, (134, 224, 96, 255))
    draw_px_rect(draw, 0, 214, VW, 8, (203, 213, 225, 255))
    draw_px_rect(draw, 0, 222, VW, 48, (78, 86, 100, 255))
    for dx in range(12, VW, 36):
        draw_px_rect(draw, dx, 244, 18, 3, (241, 245, 249, 255))

    sway = int(round(math.sin(t * 2.2) * 1.2))
    draw_pixel_tree(draw, 32, 192, h=50, sway=sway)
    draw_indonesian_house(draw, 54, 194, w=94, h=58)
    draw_pixel_tree(draw, 178, 188, h=44, sway=-sway)
    draw_indonesian_house(
        draw,
        356,
        194,
        w=92,
        h=58,
        wall_col=(242, 249, 255, 255),
        roof_col=(59, 130, 246, 255),
        roof_dark=(30, 64, 175, 255),
    )
    draw_pixel_tree(draw, 464, 192, h=48, sway=sway)

    # Whole family sorting together in center yard
    draw_character(draw, 194, 210, role="bapak", t=t, facing=1, talking=(t > 0.4), scale=2)
    draw_character(draw, 226, 210, role="ibu", t=t + 0.3, facing=1, talking=(t > 0.4), scale=2)
    draw_character(draw, 256, 210, role="anak_p", t=t + 0.6, facing=-1, scale=2)
    draw_character(draw, 282, 210, role="anak_l", t=t + 0.9, facing=-1, scale=2)

    # 3 normal bins + compact separated safe B3 box
    draw_pixel_bin(draw, 168, 214, 18, 24, "organik", lid_open=0.4 if 4.6 < t < 6.4 else 0.0)
    draw_pixel_bin(draw, 308, 214, 18, 24, "anorganik", lid_open=0.4 if 6.4 < t < 8.2 else 0.0)
    draw_pixel_bin(draw, 334, 214, 18, 24, "residu", lid_open=0.4 if 8.2 < t < 10.1 else 0.0)
    draw_b3_safe_container(draw, 134, 214, lid_open=0.0, compact=True)

    if 4.6 < t < 6.4:
        p = (t - 4.6) / 1.8
        paste_sprite(px_img, "kulit_buah", 220 - int(52 * p), 184 - int(math.sin(p * math.pi) * 20), scale=1)
    if 6.4 < t < 8.2:
        p = (t - 6.4) / 1.8
        paste_sprite(px_img, "botol_plastik", 268 + int(40 * p), 184 - int(math.sin(p * math.pi) * 20), scale=1)
    if 8.2 < t < 10.1:
        p = (t - 8.2) / 1.9
        paste_sprite(px_img, "tisu_kotor", 290 + int(44 * p), 186 - int(math.sin(p * math.pi) * 18), scale=1)

    for bi in range(2):
        bx = 110 + bi * 220 + int(math.sin(t * 2.1 + bi * 2) * 24)
        by = 128 + int(math.cos(t * 3.4 + bi) * 10)
        wing = 2 if int(t * 10 + bi) % 2 == 0 else 1
        draw_px_rect(draw, bx - wing, by, wing, 2, (250, 204, 21, 255))
        draw_px_rect(draw, bx + 1, by, wing, 2, (244, 114, 182, 255))

    if t > 10.3:
        draw_sparkle(draw, 194, 144, t, (250, 204, 21, 255))
        draw_sparkle(draw, 254, 138, t + 0.4, (74, 222, 128, 255))
        draw_sparkle(draw, 316, 152, t + 0.8, (56, 189, 248, 255))

    out = px_img.resize((W, H), Image.Resampling.NEAREST)

    draw_scene_pill(out, "KELURAHAN LEBAKGEDE · RW 08 – 11", fonts, accent=(21, 128, 61, 255))

    if t > 1.2:
        pop = ease_out_cubic((t - 1.2) / 0.8)
        cy = 240 - int((1.0 - pop) * 40)
        draw_pixel_panel(
            out,
            (260, cy - 110, 1660, cy + 96),
            fill=(255, 253, 242, 248),
            accent_top=(21, 128, 61, 255),
        )
        d = ImageDraw.Draw(out)
        draw_centered_text(d, 960, cy - 36, "PILAH SAMPAH DARI RUMAH!", fonts.title_lg, fill=(21, 128, 61, 255))
        draw_centered_text(d, 960, cy + 40, "Mulai dari diri sendiri, mulai dari sekarang.", fonts.card_head, fill=(28, 34, 46, 255))

    # Crisp opaque footer badge
    if t > 9.2:
        draw_pixel_panel(out, (440, 956, 1480, 1028), fill=(255, 253, 242, 255), shadow=(20, 25, 36, 120))
        d = ImageDraw.Draw(out)
        draw_centered_text(d, 960, 992, "Edukasi Sosialisasi KKN Lebakgede (RW 08–11) · Pilah, Olah, Manfaatkan", fonts.label_sm, fill=(21, 128, 61, 255))

    return out
