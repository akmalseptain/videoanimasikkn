"""
Generates warm, engaging Indonesian human-sounding narration with natural
Bandung Sundanese accent (logat Sunda) using kyutai/pocket-tts Indonesian
(anak10thn/pocket-tts-indonesian) cloned from a studio native Sundanese
speaker (OpenSLR SLR44 suf_04190) and verified per phrase via Whisper ASR.
"""
from __future__ import annotations
import argparse
import difflib
import json
import re
import subprocess
from pathlib import Path
import numpy as np
import soundfile as sf
import torch
from faster_whisper import WhisperModel
from huggingface_hub import hf_hub_download
from pocket_tts import TTSModel

SUNDA_PROMPT_CLIPS = [
    "wavs/SLR44_suf_04190/suf_04190_00037567970.wav",
    "wavs/SLR44_suf_04190/suf_04190_00046461168.wav",
    "wavs/SLR44_suf_04190/suf_04190_00028316703.wav",
]
MODEL_CFG = (
    "hf://anak10thn/pocket-tts-indonesian/"
    "indonesian_6l.yaml@17257664e384561c957b02ac92edd1a24807f0e5"
)

SCENES = [
    {
        "id": "scene1",
        "title": "PEMBUKA: MASALAH SAMPAH",
        "pause_between": 0.30,
        "phrases": [
            {
                "id": "1a1",
                "spoken": (
                    "Sampurasun, wargi Kelurahan Lebak Gede, khususnya di er we delapan sampai er we sebelas. "
                    "Kumaha damang?"
                ),
                "expected": "sampurasun wargi kelurahan lebak gede khususnya di rw 8 sampai rw 11 kumaha damang",
            },
            {
                "id": "1a2",
                "spoken": "Setiap hari teh, kita menghasilkan sampah dari aktivitas rumah tangga.",
                "expected": "setiap hari teh kita menghasilkan sampah dari aktivitas rumah tangga",
            },
            {
                "id": "1b",
                "spoken": "Mulai dari sisa makanan, plastik kemasan, hingga barang yang sudah tidak terpakai.",
                "expected": "mulai dari sisa makanan plastik kemasan hingga barang yang sudah tidak terpakai",
            },
            {
                "id": "1c",
                "spoken": (
                    "Nah, kalau semuanya langsung dibuang tanpa dipilah mah, jumlah sampah yang masuk "
                    "ke te pe es dan te pe a bakal terus bertambah, atuh."
                ),
                "expected": "nah kalau semuanya langsung dibuang tanpa dipilah mah jumlah sampah yang masuk ke tps dan tpa bakal terus bertambah atuh",
            },
        ],
    },
    {
        "id": "scene2",
        "title": "MENGENAL JENIS SAMPAH",
        "pause_between": 0.30,
        "phrases": [
            {
                "id": "2a",
                "spoken": "Biar gampang mah, sampah rumah tangga teh dapat kita bagi menjadi empat jenis.",
                "expected": "biar gampang mah sampah rumah tangga teh dapat kita bagi menjadi 4 jenis",
            },
            {
                "id": "2b",
                "spoken": "Pertama, sampah organik, dari sisa makhluk hidup, seperti kulit buah dan sisa sayuran.",
                "expected": "pertama sampah organik dari sisa makhluk hidup seperti kulit buah dan sisa sayuran",
            },
            {
                "id": "2c",
                "spoken": (
                    "Kedua, sampah anorganik, seperti botol plastik, kardus, dan kaleng, "
                    "masih bisa dimanfaatkan atau didaur ulang."
                ),
                "expected": "kedua sampah anorganik seperti botol plastik kardus dan kaleng masih bisa dimanfaatkan atau didaur ulang",
            },
            {
                "id": "2d",
                "spoken": (
                    "Ketiga, sampah residu, seperti popok bekas dan tisu kotor, "
                    "umumnya tidak dapat didaur ulang di fasilitas yang ada."
                ),
                "expected": "ketiga sampah residu seperti popok bekas dan tisu kotor umumnya tidak dapat didaur ulang di fasilitas yang ada",
            },
            {
                "id": "2e",
                "spoken": (
                    "Keempat, sampah be tiga, seperti baterai dan bahan kimia tertentu, "
                    "harus dipisah ya wargi, karena butuh penanganan khusus."
                ),
                "expected": "keempat sampah b3 seperti baterai dan bahan kimia tertentu harus dipisah ya wargi karena butuh penanganan khusus",
            },
        ],
    },
    {
        "id": "scene3",
        "title": "CARA MENGELOLA SAMPAH",
        "pause_between": 0.30,
        "phrases": [
            {
                "id": "3a",
                "spoken": "Nah, setelah dipilah teh, setiap sampah punya cara pengelolaan yang berbeda.",
                "expected": "nah setelah dipilah teh setiap sampah punya cara pengelolaan yang berbeda",
            },
            {
                "id": "3b",
                "spoken": "Sampah organik dapat diolah menjadi kompos.",
                "expected": "sampah organik dapat diolah menjadi kompos",
            },
            {
                "id": "3c",
                "spoken": (
                    "Sampah anorganik yang masih bernilai, dikumpulkan bersih dan kering, "
                    "lalu disalurkan ke bank sampah atau pengepul."
                ),
                "expected": "sampah anorganik yang masih bernilai dikumpulkan bersih dan kering lalu disalurkan ke bank sampah atau pengepul",
            },
            {
                "id": "3d",
                "spoken": "Sampah residu mah dibuang melalui layanan pengangkutan sampah.",
                "expected": "sampah residu mah dibuang melalui layanan pengangkutan sampah",
            },
            {
                "id": "3e",
                "spoken": "Sedangkan sampah be tiga wajib disimpan terpisah dan ditangani secara khusus.",
                "expected": "sedangkan sampah b3 wajib disimpan terpisah dan ditangani secara khusus",
            },
        ],
    },
    {
        "id": "scene4",
        "title": "MANFAAT MENGURANGI SAMPAH KE TPS/TPA",
        "pause_between": 0.30,
        "phrases": [
            {
                "id": "4a",
                "spoken": (
                    "Dengan memilah dan mengolah sampah dari rumah, kita teh dapat mengurangi "
                    "jumlah sampah yang harus diangkut ke te pe es maupun te pe a."
                ),
                "expected": "dengan memilah dan mengolah sampah dari rumah kita teh dapat mengurangi jumlah sampah yang harus diangkut ke tps maupun tpa",
            },
            {
                "id": "4b",
                "spoken": "Selain lingkungan bersih dan asri, sampah yang bermanfaat juga tidak terbuang sia-sia.",
                "expected": "selain lingkungan bersih dan asri sampah yang bermanfaat juga tidak terbuang sia sia",
            },
        ],
    },
    {
        "id": "scene5",
        "title": "PENUTUP DAN AJAKAN",
        "pause_between": 0.30,
        "phrases": [
            {
                "id": "5a",
                "spoken": "Hayu ah, wargi Lebak Gede, kita mulai dari kebiasaan sederhana.",
                "expected": "hayu ah wargi lebak gede kita mulai dari kebiasaan sederhana",
            },
            {
                "id": "5b",
                "spoken": (
                    "Pilah sampah dari rumah, olah yang bisa diolah, manfaatkan yang bernilai, "
                    "dan buang residu dengan benar."
                ),
                "expected": "pilah sampah dari rumah olah yang bisa diolah manfaatkan yang bernilai dan buang residu dengan benar",
            },
            {
                "id": "5c",
                "spoken": "Karena lingkungan bersih teh adalah tanggung jawab kita bersama.",
                "expected": "karena lingkungan bersih teh adalah tanggung jawab kita bersama",
            },
        ],
    },
]


def norm_text(s: str) -> str:
    s = s.lower()
    s = s.replace("delapan", "8").replace("sebelas", "11").replace("empat", "4")
    s = s.replace("rw ", "rw").replace("er we ", "rw")
    s = s.replace("te pe es", "tps").replace("te pe a", "tpa").replace("be tiga", "b3")
    s = re.sub(r"\bteh\b|\bte\b", "teh", s)
    s = re.sub(r"\bmah\b|\bma\b", "mah", s)
    s = re.sub(r"\batuh\b|\batu\b", "atuh", s)
    s = re.sub(r"\bhayu\b|\bayo\b", "hayu", s)
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def prepare_clean_prompt(out_dir: Path) -> Path:
    raw_22k = out_dir / "prompt_sunda_teteh_22k.wav"
    clean_48k = out_dir / "prompt_sunda_teteh_48k.wav"
    parts = []
    sr_out = 22050
    for rel in SUNDA_PROMPT_CLIPS:
        p = hf_hub_download(
            "flywzen/jalak-slr44-sundanese-tts",
            rel,
            repo_type="dataset",
        )
        y, sr = sf.read(p, dtype="float32")
        sr_out = sr
        act = np.where(np.abs(y) > 0.01)[0]
        if len(act) > 0:
            y = y[max(0, int(act[0]) - int(0.03 * sr)) : min(len(y), int(act[-1]) + int(0.05 * sr))]
        fade = min(int(0.02 * sr), len(y) // 6)
        if fade > 0:
            y[:fade] *= np.linspace(0.0, 1.0, fade)
            y[-fade:] *= np.linspace(1.0, 0.0, fade)
        parts.append(y)
        parts.append(np.zeros(int(0.18 * sr), dtype="float32"))
    full = np.concatenate(parts[:-1])[: int(9.5 * sr_out)]
    sf.write(str(raw_22k), full, sr_out)
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_22k), "-ar", "48000", "-ac", "1", str(clean_48k)],
        check=True,
    )
    return clean_48k


def has_leading_filler(audio: np.ndarray, sr: int) -> bool:
    """Detect sustained hallucinated 'Aaa...' vowel before a short silence near start."""
    win = int(0.04 * sr)
    if len(audio) < int(1.0 * sr):
        return False
    rms = [float(np.sqrt(np.mean(audio[i : i + win] ** 2))) for i in range(0, int(1.0 * sr), win)]
    p_mean = float(np.mean(rms[2:13])) + 1e-6
    if p_mean >= 0.06 and min(rms[2:13]) >= 0.58 * p_mean and min(rms[14:24]) <= 0.25 * p_mean:
        return True
    return False


def trim_and_polish_phrase(audio: np.ndarray, sr: int) -> np.ndarray:
    win = max(1, int(0.02 * sr))
    n_blocks = len(audio) // win
    if n_blocks > 0:
        blocks = audio[: n_blocks * win].reshape(n_blocks, win)
        blk_rms = np.sqrt(np.mean(blocks ** 2, axis=1))
        act = np.where(blk_rms > 0.012)[0]
        if len(act) > 0:
            start_blk = int(act[0])
            # Strip tiny isolated <=60ms leading pop before >=40ms silence within first 160ms
            for k in range(start_blk + 1, min(start_blk + 4, len(blk_rms) - 2)):
                if blk_rms[k] <= 0.009 and blk_rms[k + 1] <= 0.009:
                    nxt = np.where(blk_rms[k + 2 :] > 0.014)[0]
                    if len(nxt) > 0:
                        start_blk = k + 2 + int(nxt[0])
                    break
            s0 = max(0, start_blk * win - int(0.020 * sr))
            s1 = min(len(audio), int(act[-1] + 1) * win + int(0.07 * sr))
            audio = audio[s0:s1]
    fi = min(int(0.015 * sr), len(audio) // 4)
    fo = min(int(0.025 * sr), len(audio) // 4)
    if fi > 0:
        audio[:fi] *= np.linspace(0.0, 1.0, fi)
    if fo > 0:
        audio[-fo:] *= np.linspace(1.0, 0.0, fo)
    return audio.astype(np.float32)


def transcribe_16k(wmodel: WhisperModel, wav_24k: np.ndarray, sr: int) -> str:
    tmp_in = Path("/tmp/phr_check_24k.wav")
    tmp_16 = Path("/tmp/phr_check_16k.wav")
    sf.write(str(tmp_in), wav_24k, sr)
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp_in), "-ar", "16000", "-ac", "1", str(tmp_16)],
        check=True,
    )
    y16, _ = sf.read(str(tmp_16), dtype="float32")
    segs, _ = wmodel.transcribe(y16, language="id")
    return " ".join(s.text.strip() for s in segs)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="*", default=[], help="Regenerate only specific phrase IDs (e.g. 1a 1b)")
    args = parser.parse_args()
    only_ids = set(args.only)

    out_dir = Path("assets/audio")
    out_dir.mkdir(parents=True, exist_ok=True)
    meta_path = out_dir / "narration_meta.json"
    prev_meta_by_id: dict[str, dict] = {}
    if meta_path.exists():
        for sc in json.loads(meta_path.read_text(encoding="utf-8")):
            for ph in sc.get("phrases", []):
                prev_meta_by_id[ph["id"]] = ph

    prompt_wav = prepare_clean_prompt(out_dir)

    print("Loading pocket-tts-indonesian (eos_threshold=-2.0, temp=0.38) + Whisper verifier...")
    model = TTSModel.load_model(
        config=MODEL_CFG,
        temp=0.38,
        sampler_decode_steps=6,
        eos_threshold=-2.0,
    )
    voice_state = model.get_state_for_audio_prompt(str(prompt_wav))
    sr = model.sample_rate
    wmodel = WhisperModel("small", device="cpu", compute_type="int8")

    metadata = []
    total_audio_dur = 0.0
    seeds = [202, 101, 303, 404, 505, 606, 707, 808, 909, 1010]

    for scene in SCENES:
        pause_len = int(scene["pause_between"] * sr)
        pause_zeros = np.zeros(pause_len, dtype=np.float32)
        chunks = []
        phrase_events = []
        cursor_sec = 0.0

        for idx, phr in enumerate(scene["phrases"]):
            phrase_wav = out_dir / f"{scene['id']}_{phr['id']}.wav"
            if only_ids and phr["id"] not in only_ids and phrase_wav.exists():
                best_wav, f_sr = sf.read(str(phrase_wav), dtype="float32")
                assert f_sr == sr
                prev = prev_meta_by_id.get(phr["id"], {})
                best_asr = prev.get("asr", "")
                best_score = float(prev.get("match_score", 1.0))
                if not best_asr:
                    best_asr = transcribe_16k(wmodel, best_wav, sr)
                    best_score = difflib.SequenceMatcher(None, norm_text(phr["expected"]), norm_text(best_asr)).ratio()
                print(f"  {phr['id']} (reused {len(best_wav)/sr:.2f}s, match={best_score:.2f}): {best_asr}", flush=True)
            else:
                exp_norm = norm_text(phr["expected"])
                exp_words = len(exp_norm.split())
                best_wav = None
                best_key = (-1, -1.0)
                best_score = -1.0
                best_asr = ""

                for seed in seeds:
                    torch.manual_seed(seed)
                    raw_tensor = model.generate_audio(voice_state, phr["spoken"])
                    cand = trim_and_polish_phrase(raw_tensor.numpy(), sr)
                    dur = len(cand) / sr
                    if dur < 1.3:
                        continue
                    filler = has_leading_filler(cand, sr)
                    asr_raw = transcribe_16k(wmodel, cand, sr)
                    asr_norm = norm_text(asr_raw)
                    score = difflib.SequenceMatcher(None, exp_norm, asr_norm).ratio()
                    rep_ok = len(asr_norm.split()) <= exp_words + 1
                    key = (1 if (not filler and rep_ok) else 0, score)
                    if key > best_key:
                        best_key = key
                        best_score = score
                        best_wav = cand
                        best_asr = asr_raw
                    if not filler and rep_ok and score >= 0.93:
                        break

                assert best_wav is not None
                sf.write(str(phrase_wav), best_wav, sr)
                print(f"  {phr['id']} ({len(best_wav)/sr:.2f}s, filler={has_leading_filler(best_wav, sr)}, match={best_score:.2f}): {best_asr}", flush=True)

            phr_dur = len(best_wav) / sr

            phrase_events.append(
                {
                    "id": phr["id"],
                    "offset_sec": round(cursor_sec, 3),
                    "duration_sec": round(phr_dur, 3),
                    "end_sec": round(cursor_sec + phr_dur, 3),
                    "spoken": phr["spoken"],
                    "asr": best_asr,
                    "match_score": round(best_score, 3),
                    "wav": str(phrase_wav),
                }
            )
            chunks.append(best_wav)
            cursor_sec += phr_dur
            if idx < len(scene["phrases"]) - 1:
                chunks.append(pause_zeros)
                cursor_sec += scene["pause_between"]

        full_mono = np.concatenate(chunks)
        raw_24k = out_dir / f"{scene['id']}_24k.wav"
        sf.write(str(raw_24k), full_mono, sr)

        final_wav = out_dir / f"{scene['id']}.wav"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-loglevel",
                "error",
                "-i",
                str(raw_24k),
                "-af",
                "highpass=f=85,equalizer=f=280:t=q:w=1.2:g=-1.5,equalizer=f=3200:t=q:w=1.4:g=2.5,acompressor=threshold=-20dB:ratio=2.2:attack=15:release=120",
                "-ar",
                "44100",
                "-ac",
                "2",
                str(final_wav),
            ],
            check=True,
        )
        scene_dur = len(full_mono) / sr
        total_audio_dur += scene_dur
        print(f"=> {scene['id']}: speech_dur={scene_dur:.2f}s")

        metadata.append(
            {
                "id": scene["id"],
                "title": scene["title"],
                "audio_duration": round(scene_dur, 3),
                "wav": str(final_wav),
                "phrases": phrase_events,
            }
        )

    (out_dir / "narration_meta.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"TOTAL net speech across 5 scenes: {total_audio_dur:.2f}s")


if __name__ == "__main__":
    main()
