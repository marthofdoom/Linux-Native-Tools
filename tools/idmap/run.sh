#!/bin/sh
# Reproduce the 1.7.104 id map. One process, low priority. Needs >=16 GB free, capstone, pefile, numpy.
# usage: IDMAP_OUT=<output folder> run.sh     paths: ADDRLIB_AE, RTTI_BINARIES_DIR, COMMONLIB_FORK_DIR, MFO_DIR, APMF_DIR (see ../lnt_env.py)
# RUN is the prefix of the heavy steps, for example RUN="taskset -c 0-7 nice -n 10".
set -e
OUT=${IDMAP_OUT:?set IDMAP_OUT to the folder for the results}
RUN=${RUN:-nice -n 10}
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$OUT/cache"
python3 "$HERE/collect_ids.py" -o "$OUT/ids.json"
# build the per-binary function indexes once (about 3 minutes each, cached)
$RUN python3 - "$HERE" "$OUT/cache" <<'PY'
import os, sys
here, cache = sys.argv[1:3]
sys.path[:0] = [here, os.path.join(here, '..')]
import lnt_env, pe_index
for n, ver in (('ae', '1.6.1170'), ('v17', '1.7.104')):
    pe_index.load_or_build(lnt_env.game_exe(ver), os.path.join(cache, n + '.funcs.pkl'), print)
PY
$RUN python3 "$HERE/idmap.py" --ids "$OUT/ids.json" --out-dir "$OUT" | tee "$OUT/run.log"
