#!/usr/bin/env bash
set -eu -o pipefail
mkdir -p cache/v5 out/v5
python3 -m venv cache/v5/env
cache/v5/env/bin/python -m pip install pyffish==0.0.91 openpyxl av==19.1.0 numpy scipy Pillow opencv-python-headless
src=cache/v5/fairy-src
revision=4779441312a5ddfbee5e340ce46a6b95d23cd421
if ! test -d "$src"; then
    git clone https://github.com/fairy-stockfish/Fairy-Stockfish.git "$src"
    git -C "$src" checkout --detach "$revision"
fi
test "$(git -C "$src" rev-parse HEAD)" = "$revision"
git -C "$src" diff --quiet HEAD
# Không nhúng mạng. Xác minh mạng ngoài trên từng lần go.
make -C "$src/src" -j4 build ARCH="${ARCH:-x86-64-vnni256}" largeboards=yes nnue=no load_net= EXE=fs5
cp "$src/src/fs5" cache/v5/fs5
file=xiangqi-c07e94a5c7cb.nnue
curl -fsSL "https://raw.githubusercontent.com/fairy-stockfish/Fairy-Stockfish-NNUE/5fbbb9e15fd882cec18a2a5c3d4bfa25dc07169b/$file" -o "cache/v5/$file.part"
echo "c07e94a5c7cbeae443ed79a8fa412875d833a7f8e04333815e39729c59d52e11  cache/v5/$file.part" | sha256sum -c -
mv "cache/v5/$file.part" "cache/v5/$file"
if test "${PIKA_RESEARCH:-0}" = 1; then
    cache/v5/env/bin/python -m pip install py7zr
    curl -fsSL https://github.com/official-pikafish/Pikafish/releases/download/Pikafish-2026-09-06/Pikafish.2026-09-06.7z -o cache/v5/pika.7z
    grep 'cache/pika.7z' checksums | sed 's|cache/pika|cache/v5/pika|' | sha256sum -c -
    cache/v5/env/bin/python -c "import py7zr;py7zr.SevenZipFile('cache/v5/pika.7z').extract(path='cache/v5',targets=['Pikafish-Linux-x86-64-universal','pikafish.nnue'])"
    chmod +x cache/v5/Pikafish-Linux-x86-64-universal
fi
