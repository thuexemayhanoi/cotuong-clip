#!/bin/bash
set -eu
mkdir -p cache out/cup
python -m pip install -r requirements.txt
get(){ if [ ! -s "cache/$1" ]; then curl -Lf --retry 3 "$2" -o "cache/$1"; fi; }
get fairy https://github.com/fairy-stockfish/Fairy-Stockfish/releases/download/fairy_sf_14/fairy-stockfish-largeboard_x86-64
get pika.7z https://github.com/official-pikafish/Pikafish/releases/download/Pikafish-2026-09-06/Pikafish.2026-09-06.7z
for v in tramvang diemdam;do
 for f in vi_VN-$v-medium.onnx vi_VN-$v-medium.onnx.json;do
 get "$v.$f" "https://huggingface.co/vnhellboy/vietnamese-piper-voices/resolve/main/vits-piper-vi_VN-$v-medium/$f"
 done
done
sha256sum -c checksums
python -c "import py7zr;py7zr.SevenZipFile('cache/pika.7z').extractall('cache/pika')"
chmod +x cache/fairy cache/pika/Pikafish-Linux*
