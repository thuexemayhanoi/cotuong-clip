set -eu
ffmpeg -v error -y -i cache/master.m4a -af 'volume=0.45dB,alimiter=limit=0.70:attack=5:release=90:level=false:latency=true' -ar 48000 -c:a aac -b:a 192k cache/final.m4a
mv cache/final.m4a cache/master.m4a
