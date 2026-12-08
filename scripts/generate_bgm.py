import numpy as np
import wave
from pathlib import Path

SR = 44100


def note_freq(midi: int) -> float:
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


def soft_marimba(freq: float, dur: float, sr: int = SR) -> np.ndarray:
    n = int(dur * sr)
    t = np.arange(n, dtype=np.float64) / sr
    # Warm fundamental + gentle 2nd/3rd harmonics with fast harmonic decay (marimba/kalimba feel)
    env = np.minimum(1.0, t / 0.008) * np.exp(-t * 5.5)
    harm2_env = np.minimum(1.0, t / 0.004) * np.exp(-t * 14.0)
    wave_sig = (
        0.78 * np.sin(2 * np.pi * freq * t) * env
        + 0.18 * np.sin(2 * np.pi * (freq * 2.0) * t) * harm2_env
        + 0.04 * np.sin(2 * np.pi * (freq * 4.0) * t) * np.exp(-t * 24.0)
    )
    return wave_sig


def soft_triangle_bass(freq: float, dur: float, sr: int = SR) -> np.ndarray:
    n = int(dur * sr)
    t = np.arange(n, dtype=np.float64) / sr
    # Rounded warm triangle-like bass (fundamental + mild 3rd harmonic)
    env = np.minimum(1.0, t / 0.015) * np.exp(-t * 3.8)
    sig = (0.88 * np.sin(2 * np.pi * freq * t) + 0.12 * np.sin(2 * np.pi * (freq * 3.0) * t) * 0.4) * env
    return sig


def soft_pad_chord(freqs, dur: float, sr: int = SR) -> np.ndarray:
    n = int(dur * sr)
    t = np.arange(n, dtype=np.float64) / sr
    # Gentle warm pixel-organ / electric piano pad
    fade_in = np.minimum(1.0, t / 0.08)
    fade_out = np.minimum(1.0, np.maximum(0.0, (dur - t) / 0.12))
    env = fade_in * fade_out
    sig = np.zeros(n, dtype=np.float64)
    for f in freqs:
        sig += np.sin(2 * np.pi * f * t) * 0.55 + np.sin(2 * np.pi * f * 2.0 * t) * 0.08
    return (sig / max(1, len(freqs))) * env


def soft_kick(dur: float = 0.12, sr: int = SR) -> np.ndarray:
    n = int(dur * sr)
    t = np.arange(n, dtype=np.float64) / sr
    freq = 115.0 * np.exp(-t * 28.0) + 48.0
    phase = 2 * np.pi * np.cumsum(freq) / sr
    env = np.minimum(1.0, t / 0.004) * np.exp(-t * 22.0)
    return np.sin(phase) * env * 0.55


def soft_shaker(dur: float = 0.045, sr: int = SR, seed: int = 1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(dur * sr)
    t = np.arange(n, dtype=np.float64) / sr
    noise = rng.normal(0.0, 1.0, n)
    # Simple high-pass-ish differentiation to keep it light and airy
    hp = np.diff(noise, prepend=noise[0])
    env = np.minimum(1.0, t / 0.005) * np.exp(-t * 48.0)
    return hp * env * 0.07


def add_at(buf_l: np.ndarray, buf_r: np.ndarray, start_sec: float, sig: np.ndarray, gain: float = 1.0, pan: float = 0.0):
    idx = int(start_sec * SR)
    if idx >= len(buf_l):
        return
    end = min(len(buf_l), idx + len(sig))
    chunk = sig[: end - idx] * gain
    # Equal-power-ish panning (-1 left, +1 right)
    angle = (pan + 1.0) * 0.25 * np.pi
    buf_l[idx:end] += chunk * np.cos(angle)
    buf_r[idx:end] += chunk * np.sin(angle)


def generate_bgm(total_sec: float = 122.0, out_path: Path = Path("assets/audio/bgm.wav")):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    n_samples = int(total_sec * SR)
    buf_l = np.zeros(n_samples, dtype=np.float64)
    buf_r = np.zeros(n_samples, dtype=np.float64)

    bpm = 108.0
    beat = 60.0 / bpm  # ~0.5556s
    eighth = beat / 2.0

    # Cheerful, cozy Indonesian neighborhood educational progression in C Major (I - V/7 - vi - IV | I - IV - V - I)
    # MIDI notes: C4=60, D4=62, E4=64, F4=65, G4=67, A4=69, B4=71, C5=72, D5=74, E5=76, F5=77, G5=79
    bars = [
        # Bar 1: C major
        {"bass": [36, 43], "chord": [60, 64, 67], "mel": [(0.0, 72), (1.0, 76), (1.5, 79), (2.5, 76), (3.0, 74)]},
        # Bar 2: G major
        {"bass": [43, 38], "chord": [59, 62, 67], "mel": [(0.0, 74), (1.0, 71), (2.0, 67), (3.0, 71), (3.5, 74)]},
        # Bar 3: A minor
        {"bass": [45, 40], "chord": [60, 64, 69], "mel": [(0.0, 76), (1.0, 72), (2.0, 69), (2.5, 72), (3.0, 76)]},
        # Bar 4: F major -> G
        {"bass": [41, 43], "chord": [60, 65, 69], "mel": [(0.0, 77), (1.0, 76), (2.0, 74), (3.0, 72)]},
        # Bar 5: C major
        {"bass": [36, 43], "chord": [60, 64, 67], "mel": [(0.0, 72), (0.5, 74), (1.0, 76), (2.0, 79), (3.0, 76)]},
        # Bar 6: F major
        {"bass": [41, 45], "chord": [60, 65, 69], "mel": [(0.0, 77), (1.0, 74), (2.0, 72), (3.0, 69)]},
        # Bar 7: G major
        {"bass": [43, 38], "chord": [59, 62, 67], "mel": [(0.0, 71), (1.0, 74), (2.0, 76), (3.0, 74)]},
        # Bar 8: C major resolve
        {"bass": [36, 43], "chord": [60, 64, 67], "mel": [(0.0, 72), (1.5, 67), (2.5, 72)]},
    ]

    bar_dur = 4.0 * beat
    n_bars = int(np.ceil(total_sec / bar_dur))

    kick = soft_kick()
    shaker1 = soft_shaker(seed=11)
    shaker2 = soft_shaker(seed=29)

    for b_idx in range(n_bars):
        bar_start = b_idx * bar_dur
        bar = bars[b_idx % len(bars)]

        # Warm background chord pad
        pad = soft_pad_chord([note_freq(m) for m in bar["chord"]], bar_dur * 0.95)
        add_at(buf_l, buf_r, bar_start, pad, gain=0.14, pan=0.0)

        # Bass on beat 0 and beat 2
        b0 = soft_triangle_bass(note_freq(bar["bass"][0]), beat * 1.6)
        b2 = soft_triangle_bass(note_freq(bar["bass"][1]), beat * 1.6)
        add_at(buf_l, buf_r, bar_start, b0, gain=0.22, pan=0.0)
        add_at(buf_l, buf_r, bar_start + 2.0 * beat, b2, gain=0.20, pan=0.0)

        # Gentle pixel arpeggio on eighth notes (quiet, panned slightly)
        chord_notes = bar["chord"]
        for step in range(8):
            m = chord_notes[step % len(chord_notes)] + 12
            arp = soft_marimba(note_freq(m), eighth * 1.4)
            pan = -0.35 if step % 2 == 0 else 0.35
            add_at(buf_l, buf_r, bar_start + step * eighth, arp, gain=0.065, pan=pan)

        # Gentle lead marimba melody (higher register, soft, not competing with voice)
        # Alternate bars slightly quieter so narration stays effortless
        mel_gain = 0.14 if (b_idx % 2 == 0) else 0.11
        for beat_off, midi_note in bar["mel"]:
            note_sig = soft_marimba(note_freq(midi_note), beat * 1.3)
            add_at(buf_l, buf_r, bar_start + beat_off * beat, note_sig, gain=mel_gain, pan=0.12)

        # Light percussion
        add_at(buf_l, buf_r, bar_start + 0.0 * beat, kick, gain=0.14, pan=0.0)
        add_at(buf_l, buf_r, bar_start + 2.0 * beat, kick, gain=0.11, pan=0.0)
        for step in range(8):
            if step % 2 == 1:
                sh = shaker1 if step % 4 == 1 else shaker2
                add_at(buf_l, buf_r, bar_start + step * eighth, sh, gain=0.10, pan=-0.2)

    # Gentle stereo warmth delay (subtle 22ms Haas + soft feedback tap at 180ms)
    delay_samples = int(0.18 * SR)
    wet_l = np.zeros_like(buf_l)
    wet_r = np.zeros_like(buf_r)
    wet_l[delay_samples:] = buf_r[:-delay_samples] * 0.16
    wet_r[delay_samples:] = buf_l[:-delay_samples] * 0.16
    buf_l += wet_l
    buf_r += wet_r

    # Soft normalize peak to ~0.75
    peak = max(np.max(np.abs(buf_l)), np.max(np.abs(buf_r)), 1e-6)
    scale = 0.75 / peak
    buf_l *= scale
    buf_r *= scale

    # Fade in 0.8s, fade out 2.0s
    fi = int(0.8 * SR)
    fo = int(2.0 * SR)
    buf_l[:fi] *= np.linspace(0.0, 1.0, fi)
    buf_r[:fi] *= np.linspace(0.0, 1.0, fi)
    buf_l[-fo:] *= np.linspace(1.0, 0.0, fo)
    buf_r[-fo:] *= np.linspace(1.0, 0.0, fo)

    stereo = np.stack([buf_l, buf_r], axis=1)
    pcm = np.clip(stereo * 32767.0, -32767, 32767).astype(np.int16)

    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    print(f"Generated BGM: {out_path} ({total_sec:.1f}s)")


if __name__ == "__main__":
    generate_bgm()
