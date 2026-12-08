"""
Mixes verified Indonesian human narration (pocket-tts-indonesian) + cheerful
pixel BGM with smooth voice-activity ducking + subtle pixel UI sound effects.
"""
from __future__ import annotations
import wave
from pathlib import Path
import numpy as np

SR = 44100

SCENE_TIMELINE = [
    {"id": "scene1", "start": 0.0, "dur": 25.0},
    {"id": "scene2", "start": 25.0, "dur": 32.5},
    {"id": "scene3", "start": 57.5, "dur": 24.5},
    {"id": "scene4", "start": 82.0, "dur": 14.5},
    {"id": "scene5", "start": 96.5, "dur": 16.0},
]
TOTAL_SEC = 112.5


def read_wav_stereo(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        ch = wf.getnchannels()
        sr = wf.getframerate()
        assert sr == SR, f"Expected {SR}Hz, got {sr}"
        raw = wf.readframes(wf.getnframes())
    data = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    if ch == 1:
        data = np.stack([data, data], axis=1)
    else:
        data = data.reshape(-1, ch)[:, :2]
    return data


def make_chime_sfx(freq: float = 880.0, dur: float = 0.22) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.minimum(1.0, t / 0.008) * np.exp(-t * 14.0)
    sig = (0.7 * np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * (freq * 1.5) * t)) * env
    return np.stack([sig, sig], axis=1)


def make_pop_sfx(freq: float = 620.0, dur: float = 0.09) -> np.ndarray:
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = freq * (1.0 + 0.35 * np.exp(-t * 35.0))
    phase = 2 * np.pi * np.cumsum(f) / SR
    env = np.minimum(1.0, t / 0.004) * np.exp(-t * 32.0)
    sig = np.sin(phase) * env
    return np.stack([sig, sig], axis=1)


def place_audio(dst: np.ndarray, src: np.ndarray, start_sec: float, gain: float = 1.0):
    idx = int(start_sec * SR)
    if idx >= len(dst) or idx < 0:
        return
    end = min(len(dst), idx + len(src))
    dst[idx:end] += src[: end - idx] * gain


def mix_all(out_path: Path = Path("assets/audio/master_mix.wav")):
    n_total = int(TOTAL_SEC * SR)
    narration = np.zeros((n_total, 2), dtype=np.float64)
    sfx = np.zeros((n_total, 2), dtype=np.float64)

    for sc in SCENE_TIMELINE:
        wav = read_wav_stereo(Path(f"assets/audio/{sc['id']}.wav"))
        f_len = min(int(0.02 * SR), len(wav))
        wav[-f_len:] *= np.linspace(1.0, 0.0, f_len)[:, None]

        # Normalize per-scene narration RMS consistently
        rms = np.sqrt(np.mean(wav ** 2)) + 1e-8
        wav = wav * (0.14 / rms)
        place_audio(narration, wav, sc["start"] + 0.35, gain=1.0)

        if sc["start"] > 0:
            place_audio(sfx, make_chime_sfx(880.0, 0.24), sc["start"], gain=0.14)
            place_audio(sfx, make_chime_sfx(1174.66, 0.26), sc["start"] + 0.08, gain=0.12)

    # Celebratory accents in Scene 5
    place_audio(sfx, make_pop_sfx(660.0), 102.0, gain=0.07)
    place_audio(sfx, make_pop_sfx(784.0), 103.8, gain=0.07)
    place_audio(sfx, make_pop_sfx(880.0), 105.6, gain=0.07)
    place_audio(sfx, make_chime_sfx(1046.5, 0.35), 110.8, gain=0.14)

    bgm = read_wav_stereo(Path("assets/audio/bgm.wav"))[:n_total]
    lp_kernel = np.array([0.1, 0.2, 0.4, 0.2, 0.1])
    bgm = np.stack([
        np.convolve(bgm[:, 0], lp_kernel, mode="same"),
        np.convolve(bgm[:, 1], lp_kernel, mode="same"),
    ], axis=1)

    mono_vox = np.abs(narration[:, 0])
    win = int(0.06 * SR)
    vox_env = np.convolve(mono_vox, np.ones(win) / win, mode="same")
    speaking = np.clip((vox_env - 0.008) / 0.025, 0.0, 1.0)
    smooth_win = int(0.35 * SR)
    speaking_smooth = np.convolve(speaking, np.ones(smooth_win) / smooth_win, mode="same")
    speaking_smooth = np.clip(speaking_smooth * 1.4, 0.0, 1.0)
    bgm_gain = 0.23 - (0.23 - 0.078) * speaking_smooth

    master = narration + bgm * bgm_gain[:, None] + sfx
    fo = int(1.5 * SR)
    master[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]

    peak = np.max(np.abs(master))
    if peak > 0.92:
        master *= 0.92 / peak

    pcm = np.clip(master * 32767.0, -32767, 32767).astype(np.int16)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    print(f"Mixed master audio: {out_path} ({TOTAL_SEC:.1f}s, peak={np.max(np.abs(master)):.3f})")


if __name__ == "__main__":
    mix_all()
