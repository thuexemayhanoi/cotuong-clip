#!/usr/bin/env bash
set -eu -o pipefail
mkdir -p cache/v5/model/onnx_int8 cache/v5/codec
python3 -m venv cache/v5/tts
cache/v5/tts/bin/python -m pip install vieneu==3.8.7 soundfile
cache/v5/tts/bin/python -m pip install --no-deps tokenizers==0.22.2
fetch(){
 if ! test -s "$1"; then
  curl --retry 2 -fLsS "https://huggingface.co/$2/resolve/$3/$4" -o "$1.part"
  mv "$1.part" "$1"
 fi
}
for f in config.json tokenizer.json onnx_int8/{config.json,tokenizer.json,vieneu_acoustic_cached.onnx,vieneu_backbone_shared.data,vieneu_decode_step.onnx,vieneu_prefill.onnx,vieneu_v3_heads.npz}; do
 fetch cache/v5/model/$f pnnbao-ump/VieNeu-TTS-v3-Turbo b5daee790bf7f94da74232259b4d8388dd2b80a7 "$f"
done
for f in moss_audio_tokenizer_decode_{full.onnx,shared.data,step.onnx} codec_browser_onnx_meta.json; do
 fetch cache/v5/codec/$f OpenMOSS-Team/MOSS-Audio-Tokenizer-Nano-ONNX main "$f"
done
sed "s#cache/#cache/v5/#g" storm.sha256 | sha256sum -c -
