# Pilah Sampah dari Rumah, Lingkungan Bersih Dimulai dari Kita

Video animasi 2D bergaya **pixel art edukatif** berdurasi **1 menit 52,5 detik** (`112,5 detik`, Full HD `1920×1080`, 16:9, `30 FPS`) untuk sosialisasi KKN kepada masyarakat **Kelurahan Lebakgede (RW 08, RW 09, RW 10, dan RW 11)**.

## Output Video

- [`pilah_sampah_dari_rumah.mp4`](./pilah_sampah_dari_rumah.mp4) — Video final siap putar (`1920×1080` H.264 + audio narasi suara manusia bahasa Indonesia berlogat Sunda & musik latar ceria).

## Teknologi Suara Narasi

Narasi menggunakan model *open-source* **`kyutai/pocket-tts`** yang dilatih ulang khusus bahasa Indonesia (`anak10thn/pocket-tts-indonesian`, 502 jam data suara manusia Indonesia LEMAS) dengan kloning referensi suara penutur asli Sunda Bandung (`OpenSLR SLR44` · `SLR44_suf_04190` dari `flywzen/jalak-slr44-sundanese-tts`) sehingga menghasilkan suara manusia berlogat Sunda yang hangat dan komunikatif, diverifikasi per kalimat menggunakan `faster-whisper`.

## Struktur Adegan (112,5 detik)

1. **00:00.0 – 00:25.0 · Pembuka: Masalah Sampah** — Sapaan hangat warga Kelurahan Lebakgede RW 08–11 (*Sampurasun, kumaha damang*), aktivitas rumah tangga yang menghasilkan sampah tercampur, hingga pengangkutan sampah ke TPS/TPA (*"Semua berawal dari rumah."*).
2. **00:25.0 – 00:57.5 · Mengenal Jenis Sampah** — Pengelompokan 4 kategori sampah beserta contoh lengkapnya: Organik, Anorganik (termasuk botol plastik daur ulang), Residu, dan B3 (*"Kenali jenisnya, pilah sampahnya!"*).
3. **00:57.5 – 01:22.0 · Cara Mengelola Sampah** — Split-screen 4 kuadran pengelolaan terpisah: Kompos (Organik), Bank Sampah/Pengepul (Anorganik), Layanan Persampahan (Residu), dan Wadah Aman Fasilitas Khusus (B3) (*"PILAH — OLAH — MANFAATKAN"*).
4. **01:22.0 – 01:36.5 · Manfaat Mengurangi Sampah ke TPS/TPA** — Perbandingan Sebelum vs Sesudah yang menekankan pengurangan drastis beban sampah ke TPS/TPA dengan hanya residu yang diangkut ke TPS (*"Kurangi sampah, jaga lingkungan!"*).
5. **01:36.5 – 01:52.5 · Penutup dan Ajakan** — Keluarga Indonesia memilah sampah bersama di lingkungan perumahan yang bersih, hijau, dan nyaman (*"PILAH SAMPAH DARI RUMAH! Mulai dari diri sendiri, mulai dari sekarang."*).

## Cara Meregenerasi dari Awal

Pastikan `ffmpeg` dan Python 3.10+ terpasang, lalu jalankan:

```bash
pip install -r requirements.txt
python3 scripts/generate_narration.py   # Narasi suara manusia Indonesia (pocket-tts-indonesian + Whisper check)
python3 scripts/generate_bgm.py         # Musik latar ceria bernuansa pixel/marimba
python3 scripts/mix_audio.py            # Mixing narasi + BGM (auto-ducking) + SFX
python3 scripts/render_video.py         # Render 1920x1080 @ 30fps ke pilah_sampah_dari_rumah.mp4
```
