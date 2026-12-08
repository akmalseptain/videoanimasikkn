"""
Renders the complete 1920x1080 @ 30 FPS 2D pixel-art educational MP4 video
using parallel frame workers piped directly into ffmpeg with the mastered
Indonesian narration + ducked cheerful BGM audio track.
"""
from __future__ import annotations
import multiprocessing as mp
import os
import subprocess
import sys
import time
from pathlib import Path
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from pixel_ui import FontPack
from scenes import (
    H,
    W,
    render_scene1,
    render_scene2,
    render_scene3,
    render_scene4,
    render_scene5,
)

FPS = 30
TRANSITION_SEC = 0.50

SEGMENTS = [
    ("scene1", 0.0, 25.0, render_scene1),
    ("scene2", 25.0, 32.5, render_scene2),
    ("scene3", 57.5, 24.5, render_scene3),
    ("scene4", 82.0, 14.5, render_scene4),
    ("scene5", 96.5, 16.0, render_scene5),
]
TOTAL_SEC = 112.5
TOTAL_FRAMES = int(round(TOTAL_SEC * FPS))

_WORKER_FONTS: FontPack | None = None


def _init_worker():
    global _WORKER_FONTS
    _WORKER_FONTS = FontPack()


def _pixel_wipe_blend(img_a: Image.Image, img_b: Image.Image, p: float) -> Image.Image:
    """
    Smooth pixel-art transition: horizontal stepped pixel curtain + gentle crossfade.
    p goes 0.0 -> 1.0 across TRANSITION_SEC.
    """
    p = max(0.0, min(1.0, p))
    # Soft ease
    ep = p * p * (3.0 - 2.0 * p)
    arr_a = np.asarray(img_a.convert("RGB"), dtype=np.float32)
    arr_b = np.asarray(img_b.convert("RGB"), dtype=np.float32)

    # Stepped 32px-tall horizontal blinds + crossfade for clean retro pixel feel
    out = arr_a * (1.0 - ep) + arr_b * ep
    # Subtle stepped pixel curtain wave across rows
    wipe_x = int(ep * (W + 192))
    row_block = 32
    for row in range(0, H, row_block):
        stagger = ((row // row_block) % 4) * 48
        x_cut = max(0, min(W, wipe_x - stagger))
        if x_cut > 0:
            # Blend curtain edge smoothly
            out[row : row + row_block, :x_cut] = (
                0.15 * out[row : row + row_block, :x_cut]
                + 0.85 * arr_b[row : row + row_block, :x_cut]
            )
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), mode="RGB")


def _render_frame_bytes(frame_idx: int) -> bytes:
    assert _WORKER_FONTS is not None
    t = frame_idx / FPS

    # Find active segment
    seg_idx = 0
    for i, (_, start, dur, _) in enumerate(SEGMENTS):
        if t >= start:
            seg_idx = i

    _, start, dur, fn = SEGMENTS[seg_idx]
    local_t = max(0.0, min(dur, t - start))

    # Check if we are in transition into the next segment (last TRANSITION_SEC of current segment)
    if seg_idx < len(SEGMENTS) - 1 and (start + dur - t) <= TRANSITION_SEC:
        p = 1.0 - (start + dur - t) / TRANSITION_SEC
        _, n_start, n_dur, n_fn = SEGMENTS[seg_idx + 1]
        img_a = fn(local_t, dur, _WORKER_FONTS)
        img_b = n_fn(0.0, n_dur, _WORKER_FONTS)
        rgb_img = _pixel_wipe_blend(img_a, img_b, p)
    else:
        rgb_img = fn(local_t, dur, _WORKER_FONTS).convert("RGB")

    # Gentle intro fade-in (first 0.4s) & outro fade-to-soft-white/dark (last 0.9s)
    if t < 0.4:
        alpha = t / 0.4
        arr = np.asarray(rgb_img, dtype=np.float32) * alpha
        rgb_img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")
    elif t > TOTAL_SEC - 0.9:
        alpha = max(0.0, (TOTAL_SEC - t) / 0.9)
        arr = np.asarray(rgb_img, dtype=np.float32) * alpha + 255.0 * (1.0 - alpha) * 0.08
        rgb_img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")

    return rgb_img.tobytes()


def render_video(out_mp4: Path = Path("pilah_sampah_dari_rumah.mp4")):
    audio_path = Path("assets/audio/master_mix.wav")
    if not audio_path.exists():
        raise FileNotFoundError(f"Missing mixed audio: {audio_path}")

    n_workers = max(2, min(8, os.cpu_count() or 4))
    print(f"Rendering {TOTAL_FRAMES} frames ({TOTAL_SEC:.1f}s @ {FPS}fps, {W}x{H}) using {n_workers} workers...")
    t0 = time.time()

    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "warning",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W}x{H}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-i",
        str(audio_path),
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-shortest",
        "-movflags",
        "+faststart",
        str(out_mp4),
    ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    with mp.Pool(processes=n_workers, initializer=_init_worker) as pool:
        for idx, frame_bytes in enumerate(pool.imap(_render_frame_bytes, range(TOTAL_FRAMES), chunksize=12)):
            proc.stdin.write(frame_bytes)
            if (idx + 1) % 300 == 0 or (idx + 1) == TOTAL_FRAMES:
                elapsed = time.time() - t0
                pct = 100.0 * (idx + 1) / TOTAL_FRAMES
                print(f"  Progress: {idx + 1}/{TOTAL_FRAMES} frames ({pct:.1f}%) in {elapsed:.1f}s", flush=True)

    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg exited with code {ret}")

    elapsed = time.time() - t0
    size_mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"Done! Rendered {out_mp4} ({size_mb:.2f} MB) in {elapsed:.1f}s")


if __name__ == "__main__":
    render_video()
