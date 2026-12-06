#!/bin/bash
# Pendamping Konversi Media untuk Mac/Linux. Klik dua kali (Mac) atau jalankan: bash Jalankan-Mac-Linux.command
cd "$(dirname "$0")" || exit 1
echo "===== Pendamping Konversi Media ====="
if [ ! -x .venv/bin/python ]; then
  PY=$(command -v python3 || true)
  if [ -z "$PY" ]; then
    echo "Python 3 belum terpasang. Pasang dari https://www.python.org/downloads/ lalu jalankan file ini lagi."
    read -r -p "Tekan Enter untuk keluar"; exit 1
  fi
  echo "Persiapan pertama kali (butuh internet, beberapa menit)..."
  "$PY" -m venv .venv || { echo "Gagal membuat lingkungan Python."; read -r; exit 1; }
  .venv/bin/python -m pip install --disable-pip-version-check -q --upgrade pip
  .venv/bin/python -m pip install --disable-pip-version-check -q "yt-dlp[default]" imageio-ffmpeg deno \
    || { echo "Gagal memasang komponen. Periksa internet."; rm -rf .venv; read -r; exit 1; }
else
  echo "Memeriksa pembaruan yt-dlp..."
  .venv/bin/python -m pip install --disable-pip-version-check -q --upgrade "yt-dlp[default]" >/dev/null 2>&1
fi
exec .venv/bin/python pendamping.py
