#!/bin/bash
set -euo pipefail
mkdir -p cache/model/onnx_int8 cache/codec out
python -m pip install -r requirements.txt opencv-python-headless
python -m venv --system-site-packages cache/neu
cache/neu/bin/python -m pip install vieneu==3.8.7
cache/neu/bin/pip install --no-deps tokenizers==0.22.2
fetch(){
 if ! test -s "$1"; then
  curl --retry 2 -fLsS "https://huggingface.co/$2/resolve/$3/$4" -o "$1.part"
  mv "$1.part" "$1"
 fi
}
for f in config.json tokenizer.json onnx_int8/{config.json,tokenizer.json,vieneu_acoustic_cached.onnx,vieneu_backbone_shared.data,vieneu_decode_step.onnx,vieneu_prefill.onnx,vieneu_v3_heads.npz}; do
 fetch cache/model/$f pnnbao-ump/VieNeu-TTS-v3-Turbo b5daee790bf7f94da74232259b4d8388dd2b80a7 "$f"
done
for f in moss_audio_tokenizer_decode_{full.onnx,shared.data,step.onnx} codec_browser_onnx_meta.json; do
 fetch cache/codec/$f OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX main "$f"
done
sha256sum -c storm.sha256
if [ ! -x cache/pika/Pikafish-Linux-x86-64-universal ];then
 curl -fLsS --retry 2 https://github.com/official-pikafish/Pikafish/releases/download/Pikafish-2026-09-06/Pikafish.2026-09-06.7z -o cache/pika.7z
 grep 'pika.7z' checksums | sha256sum -c -
 python -c "import py7zr;py7zr.SevenZipFile('cache/pika.7z').extractall('cache/pika')"
 chmod +x cache/pika/Pikafish-Linux*
fi
python engine.py data/pilot.pgn --pika --nodes 45000 --out out/AI.json
curl -fsSL https://github.com/fairy-stockfish/Fairy-Stockfish/releases/download/fairy_sf_14/fairy-stockfish-largeboard_x86-64 -o cache/fairy
grep 'cache/fairy' checksums | sha256sum -c -
chmod +x cache/fairy
python analyze3.py
for n in 0 1 2; do OPENBLAS_NUM_THREADS=1 cache/neu/bin/python mc3.py "$n" & done
wait
python sound3.py
python master.py
bash limit.sh
python v3.py test
python v3.py
python finish3.py
python qa3.py
