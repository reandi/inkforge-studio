# InkForge Studio

**InkForge Studio** adalah plugin Inkscape sekaligus Studio Pabrik Vektor Prosedural Massal yang berjalan **100% Lokal, 100% Offline, dan 100% Tanpa AI** — murni rumus matematika, simulasi alam/fisika, dan tata bahasa desain editorial.

## Fitur Utama
- **128 Sub-Konsep Unik (Auto-Discovery `/concepts/`):**
  - Pilar 1: 60 Visual & Background Presentasi (Abstrak Fluid/Marmer, Botani, Mandala/Guilloche, Arsitektur/Bauhaus/Isometrik, Teknologi/Topografi/HUD, Presentasi Corporate + Mode Copy-Space 65–75% & Slide Set 4 Variasi).
  - Pilar 2: 40 Template Grid 12 Kolom (Infografis, Sertifikat, Stationery/Kartu Nama, Poster/Banner/Sosmed, Undangan — mendukung *Mode Blank Dummy Bars* & *Mode Placeholder Outlined* 0 `<text>`).
  - Pilar 3: 28 Pattern Seamless × 5 Sistem Drop Tekstil (`Full-Drop`, `Half-Drop`, `Half-Brick`, `Hexagonal/Diamond`, `Mirror/Kaleidoscope`) dengan Toroidal Wrap 3×3.
- **5 Stylizer Terpisah:** Editorial Flat, 3D Papercut, Woodcut Engraving, Risograph Halftone, Luxury Gold Foil.
- **32 Resep Cross-Category Fusion** (16 Visual×Visual + 16 Visual/Pattern→Template).
- **42 Palet Editorial OKLCH (60-30-10)** + pre-blending solid (0 opacity, 0 filter/mask/clipPath/text).
- **Single Scene Graph → SVG + EPSF-3.0 (1:1 pt) + JPG (`resvg-py`)** dengan **7 Profil Agensi Microstock** (termasuk handler Freepik >= 550 KB).
- **Database SQLite Anti-Duplikat Permanen** (`EXPORTED`/`BANNED`, kunci struktur buta-warna, dHash 5-simetri + inversi, Round-Robin anti-similars, backup JSON, & pemulihan arsip ID manual).
- **Isolated Python Venv + Thin Wrapper Inkscape** (aman dari bentrok Python internal & update Inkscape).

---

## Instalasi Super Cepat via Terminal Lubuntu / Ubuntu

Buka terminal (`Ctrl + Alt + T`) lalu jalankan:

```bash
sudo apt update && sudo apt install -y git python3 python3-venv python3-pip inkscape ghostscript
git clone https://github.com/reandi/inkforge-studio.git ~/inkforge-studio
cd ~/inkforge-studio && chmod +x install_inkscape.sh && ./install_inkscape.sh
```

### Uji Mandiri (Self-Test)
```bash
~/inkforge-studio/venv/bin/python ~/inkforge-studio/tests/run_selftest.py
```

### Menjalankan InkForge Studio
- **Dari Inkscape:** Tutup & buka kembali Inkscape, lalu klik **`Extensions > InkForge Studio > Buka InkForge Studio`** atau **`Generate Cepat ke Kanvas`**.
- **Langsung dari Terminal (paling ringan):**
  ```bash
  ~/inkforge-studio/venv/bin/python ~/inkforge-studio/run_studio.py
  ```

Panduan lengkap untuk pemula tersedia di [`PANDUAN_INSTALASI_INKSCAPE.md`](PANDUAN_INSTALASI_INKSCAPE.md).
