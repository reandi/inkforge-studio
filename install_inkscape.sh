#!/usr/bin/env bash
set -euo pipefail

echo "===================================================================="
echo "  InkForge Studio - Installer 1-Klik untuk Inkscape (Linux / Lubuntu)"
echo "===================================================================="

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if ! command -v python3 >/dev/null 2>&1; then
  echo "[ERROR] python3 tidak ditemukan! Instal dengan:"
  echo "  sudo apt update && sudo apt install -y python3 python3-venv python3-pip"
  exit 1
fi

echo "[1/4] Membuat isolated virtual environment (venv)..."
if [ ! -x "$PROJECT_DIR/venv/bin/python" ]; then
  if ! python3 -m venv "$PROJECT_DIR/venv"; then
    echo ""
    echo "[ERROR] Gagal membuat venv (biasanya paket python3-venv belum terpasang di Lubuntu)."
    echo "Jalankan perintah ini di terminal lalu ulangi ./install_inkscape.sh:"
    echo "  sudo apt update && sudo apt install -y python3-venv python3-pip"
    exit 1
  fi
fi

echo "[2/4] Menginstal library dependency ke dalam venv terisolasi..."
"$PROJECT_DIR/venv/bin/python" -m pip install --upgrade pip >/dev/null
"$PROJECT_DIR/venv/bin/pip" install -r "$PROJECT_DIR/requirements.txt"

echo "[3/4] Menulis konfigurasi path otomatis (inkforge_config.json)..."
"$PROJECT_DIR/venv/bin/python" -c "
import json, pathlib
p = pathlib.Path('$PROJECT_DIR')
cfg = {
    'project_dir': str(p),
    'venv_python': str(p / 'venv' / 'bin' / 'python'),
}
(p / 'inkscape_extensions' / 'inkforge_config.json').write_text(json.dumps(cfg, indent=2), encoding='utf-8')
"

echo "[4/4] Memasang wrapper tipis ke folder User Extensions Inkscape..."
TARGETS=()
if [[ "$(uname -s)" == "Darwin" ]]; then
  TARGETS+=("$HOME/Library/Application Support/org.inkscape.Inkscape/config/inkscape/extensions")
else
  # Default APT / AppImage Inkscape path (Ubuntu / Lubuntu)
  TARGETS+=("$HOME/.config/inkscape/extensions")
  # Snap Inkscape path (jika Inkscape diinstal lewat Snap)
  if [ -d "$HOME/snap/inkscape/current" ]; then
    TARGETS+=("$HOME/snap/inkscape/current/.config/inkscape/extensions")
  fi
  # Flatpak Inkscape path (jika Inkscape diinstal lewat Flatpak)
  if [ -d "$HOME/.var/app/org.inkscape.Inkscape" ]; then
    TARGETS+=("$HOME/.var/app/org.inkscape.Inkscape/config/inkscape/extensions")
  fi
fi

for INK_EXT in "${TARGETS[@]}"; do
  mkdir -p "$INK_EXT"
  cp -f "$PROJECT_DIR/inkscape_extensions/inkforge_studio.inx" "$INK_EXT/"
  cp -f "$PROJECT_DIR/inkscape_extensions/inkforge_studio.py" "$INK_EXT/"
  cp -f "$PROJECT_DIR/inkscape_extensions/inkforge_quick_canvas.inx" "$INK_EXT/"
  cp -f "$PROJECT_DIR/inkscape_extensions/inkforge_quick_canvas.py" "$INK_EXT/"
  cp -f "$PROJECT_DIR/inkscape_extensions/inkforge_batch_zip.inx" "$INK_EXT/"
  cp -f "$PROJECT_DIR/inkscape_extensions/inkforge_batch_zip.py" "$INK_EXT/"
  cp -f "$PROJECT_DIR/inkscape_extensions/inkforge_config.json" "$INK_EXT/"
  chmod +x "$INK_EXT/inkforge_studio.py" "$INK_EXT/inkforge_quick_canvas.py" "$INK_EXT/inkforge_batch_zip.py"
  echo "  -> Terpasang di: $INK_EXT"
done

echo ""
echo "===================================================================="
echo "  INSTALASI BERHASIL 100%!"
echo "===================================================================="
echo "Folder proyek : $PROJECT_DIR"
echo ""
echo "Langkah selanjutnya:"
echo "  1. Tutup dan buka kembali Inkscape."
echo "  2. Klik menu: Extensions > InkForge Studio:"
echo "     - Buka InkForge Studio"
echo "     - Generate Cepat ke Kanvas (Artboard 1:1 sesuai agensi)"
echo "     - Ekspor Batch Massal (EPS, JPG, SVG + ZIP)"
echo ""
echo "Atau jalankan Studio langsung dari terminal tanpa membuka Inkscape:"
echo "  $PROJECT_DIR/venv/bin/python $PROJECT_DIR/run_studio.py"
echo ""
