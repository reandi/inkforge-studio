# Panduan Lengkap Instalasi & Penggunaan InkForge Studio (Pemula)

**InkForge Studio** adalah plugin Inkscape sekaligus Studio Pabrik Vektor Prosedural Massal yang berjalan **100% Lokal, 100% Offline, dan 100% Tanpa AI**. Seluruh karya dihasilkan dari algoritma matematika, simulasi alam/fisika, dan tata bahasa desain editorial, serta siap untuk kebutuhan microstock komersial (Shutterstock, Adobe Stock, Freepik, Vecteezy, iStock/Getty, Dreamstime).

Arsitektur **Isolated Python Venv + Thin Wrapper** membuat InkForge Studio **tidak pernah membentrokkan library Python bawaan Inkscape** dan **tetap aman saat Inkscape Anda diperbarui (update)**.

---

## 1. Syarat Awal & Cara Mengeceknya

Pastikan komputer Anda sudah memiliki 2 aplikasi gratis berikut:

1. **Inkscape (versi 1.2 ke atas)** — Unduh dari `https://inkscape.org`
2. **Python (versi 3.10 ke atas)** — Unduh dari `https://www.python.org/downloads/`
   - *Penting untuk pengguna Windows:* saat menginstal Python, wajib centang kotak **"Add Python to PATH"** di bagian bawah jendela installer.

### Cara Mengecek Apakah Python Sudah Terpasang
- **Windows:** Tekan `Win + R`, ketik `cmd`, tekan Enter, lalu ketik:
  ```cmd
  python --version
  ```
- **Linux / macOS:** Buka Terminal, lalu ketik:
  ```bash
  python3 --version
  ```
Jika muncul versi seperti `Python 3.12.x`, berarti komputer Anda sudah siap!

---

## 2. Cara Instalasi Otomatis 1-Klik (Disarankan)

### Pengguna Windows
1. Letakkan folder **`inkforge-studio`** di lokasi permanen (misalnya `C:\Tools\inkforge-studio` atau `D:\inkforge-studio`). *Jangan diletakkan di folder sementara/Downloads lalu dipindah setelah instalasi.*
2. Buka folder `inkforge-studio`, lalu **klik ganda** file **`install_inkscape.bat`**.
3. Tunggu proses otomatis selesai (membuat `venv/`, memasang semua library, menulis konfigurasi path, dan menyalin 5 file wrapper tipis ke `%APPDATA%\inkscape\extensions`).
4. Tutup Inkscape (jika sedang terbuka), lalu buka kembali Inkscape.

### Pengguna Linux / macOS
1. Buka Terminal di dalam folder `inkforge-studio`.
2. Jalankan perintah berikut:
   ```bash
   chmod +x install_inkscape.sh
   ./install_inkscape.sh
   ```
3. Tutup dan buka kembali Inkscape.

---

## 3. Cara Instalasi Manual (Jika Installer Otomatis Diblokir Antivirus / Izin Sistem)

Jika skrip otomatis terblokir oleh antivirus atau kebijakan izin komputer, Anda dapat memasangnya secara manual dalam 3 menit:

1. **Buat Virtual Environment & Instal Library** di dalam folder `inkforge-studio`:
   - Windows (Command Prompt di folder `inkforge-studio`):
     ```cmd
     python -m venv venv
     venv\Scripts\pip install -r requirements.txt
     ```
   - Linux/macOS:
     ```bash
     python3 -m venv venv
     venv/bin/pip install -r requirements.txt
     ```
2. **Edit File `inkscape_extensions/inkforge_config.json`** dengan Notepad / Text Editor, sesuaikan alamat folder Anda:
   - Contoh Windows (gunakan garis miring ganda `\\`):
     ```json
     {
       "project_dir": "C:\\Tools\\inkforge-studio",
       "venv_python": "C:\\Tools\\inkforge-studio\\venv\\Scripts\\python.exe"
     }
     ```
   - Contoh Linux/macOS:
     ```json
     {
       "project_dir": "/home/nama_anda/inkforge-studio",
       "venv_python": "/home/nama_anda/inkforge-studio/venv/bin/python"
     }
     ```
3. **Cari Folder User Extensions Inkscape:**
   - Buka **Inkscape**.
   - Klik menu **`Edit > Preferences`** (atau `Inkscape > Preferences` di macOS).
   - Di panel kiri, pilih **`System`**.
   - Lihat baris **`User extensions`** — klik tombol **"Open"** di sebelah kanannya untuk langsung membuka foldernya.
4. **Salin 5 File Wrapper Tipis** dari `inkforge-studio/inkscape_extensions/` ke folder `User extensions` tersebut:
   - `inkforge_studio.inx`
   - `inkforge_studio.py`
   - `inkforge_quick_canvas.inx`
   - `inkforge_quick_canvas.py`
   - `inkforge_config.json`
5. **Restart Inkscape** (tutup total lalu buka ulang).

---

## 4. Cara Mengecek Menu di Inkscape & Melakukan Ekspor Batch Pertama

1. Buka Inkscape, lalu klik menu **`Extensions > InkForge Studio`**.
2. Anda akan melihat 2 mode kerja:
   - **`Buka InkForge Studio`**: Membuka antarmuka Studio penuh di browser (`http://127.0.0.1:8765`) tanpa membekukan Inkscape. Cocok untuk pratinjau cepat, kurasi visual, uji seamless 2x2/3x3, dan ekspor massal 10–500 file.
   - **`Generate Cepat ke Kanvas`**: Langsung menyisipkan 1 karya vektor ber-layer rapi (`01_Background`, `02_Main_Artwork`, `03_Accents`, `04_Placeholder`) ke dokumen Inkscape yang sedang aktif.

### Ekspor Batch Pertama Anda (Lewat InkForge Studio)
1. Klik **`Extensions > InkForge Studio > Buka InkForge Studio`** (atau jalankan langsung `venv/bin/python run_studio.py` tanpa perlu membuka Inkscape).
2. Di sidebar kiri:
   - Pilih **Mode Pemilihan** (misal: *Campur Merata Anti-Similars (Round-Robin)*, atau pilih Pilar / Kategori / Sub-Konsep / 32 Resep Fusion).
   - Pilih **Stylizer** (5 gaya) dan **Keluarga Palet OKLCH**.
   - Pilih **Profil Agensi Microstock** (misal: *Universal Multi-Agency* atau *Freepik* yang otomatis menjaga EPS >= 550 KB dengan detail tekstur vektor sah).
   - Pilih **Ukuran Batch** (10 / 25 / 50 / 100 / 250 / 500) dan **Mode Kinerja CPU** (*Mode Hemat* agar laptop tetap adem).
3. Klik **`Buat Pratinjau Galeri (8 Desain)`**:
   - Klik kartu untuk **Zoom Inspeksi** atau **Uji Seamless 2x2 / 3x3**.
   - Klik **`Buka di Inkscape`** jika ingin mengedit file SVG langsung di Inkscape.
   - Klik **`Hapus & Ganti`** jika ada desain yang kurang cocok — desain tersebut otomatis dikunci `BANNED` permanen di SQLite dan diganti desain unik baru.
4. Klik **`Ekspor Galeri Terkurasi Ini`** atau **`Ekspor Batch Massal`**.
   - Anda bisa menekan **Pause** kapan saja dan klik **Resume** nanti.
   - Hasil ekspor tersimpan rapi di folder `inkforge-studio/output/batch_YYYYMMDD_HHMMSS/` lengkap dengan pasangan file `.svg`, `.eps`, `.jpg`, `manifest.csv`, `manifest.jsonl`, dan `registry_backup_batch_*.json`.

---

## 5. Cara Menambah File Konsep Baru di `/concepts/` (Plug-and-Play)

Folder `inkforge/concepts/` mendukung **auto-discovery plug-and-play**. Anda tidak perlu mengubah file inti apa pun untuk menambah algoritma konsep baru!

1. Buat file Python baru di dalam `inkforge/concepts/`, misalnya `inkforge/concepts/custom_ornamen.py`.
2. Daftarkan fungsi generator Anda dengan dekorator `@REGISTRY.register(...)`:
   ```python
   from .base import GenerationContext, REGISTRY

   @REGISTRY.register(
       id="custom_01",
       name="Ornamen Bintang Kustom",
       pillar="Pilar 1: Visual & Presentasi",
       category="Mandala, Guilloche & Ornamen Non-Seamless",
       slug="custom-star-ornament",
       is_seamless=False,
   )
   def gen_custom_star(ctx: GenerationContext) -> None:
       doc, pal = ctx.doc, ctx.palette
       doc.add_background(pal.bg)
       ctx.record_structure("custom_01", {"seed": ctx.seed % 997})
       doc.add_circle(doc.width * 0.5, doc.height * 0.5, min(doc.width, doc.height) * 0.3, fill=pal.primary)
   ```
3. Restart server InkForge Studio — konsep baru Anda **otomatis muncul di UI dan siap masuk produksi batch**!

---

## 6. Cara Backup & Pindah Laptop Agar Database SQLite Anti-Duplikat Tetap Aman

Database anti-duplikat permanen Anda tersimpan di:
- **`inkforge-studio/data/registry.sqlite`**

Selain itu, setiap kali selesai mengekspor batch, InkForge Studio otomatis membuat file cadangan **`registry_backup_batch_XXXX.json`** di folder output.

### Cara Aman Pindah Laptop
1. Di laptop lama, buka tab **`Registry SQLite & Self-Test`** lalu klik **`Ekspor Backup JSON`** (simpan file `inkforge_registry_backup.json` ke flashdisk/cloud), atau salin langsung file `data/registry.sqlite`.
2. Di laptop baru, jalankan `install_inkscape.bat` / `install_inkscape.sh`.
3. Buka tab **`Registry SQLite & Self-Test`**, klik **`Impor Backup JSON`**, pilih file cadangan Anda, lalu klik **`Verifikasi Integritas`**.
4. Seluruh riwayat ID `EXPORTED`, `BANNED`, kunci struktur buta-warna, dan sidik jari visual dHash 5-simetri Anda langsung aktif kembali 100% utuh!
