#!/bin/bash
set -eu
bash setup.sh
makefilm(){
 python film.py "$@" && python qa.py "$1" || { python film.py "$@"; python qa.py "$1"; }
}
if [ "${1:-arena}" = arena ]; then
 python arena.py
 python select_game.py
 python voice.py
 makefilm Arena AI
else
 python engine.py --pika --nodes 600000 --out out/pikafish.json
 python classic.py
 python samples.py
 makefilm DanhTran study
 makefilm Shorts study portrait
fi
