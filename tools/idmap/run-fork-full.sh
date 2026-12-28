#!/bin/sh
# Full-fork run: every id literal of the CommonLib fork (+ MFO/APMF own ids) mapped to 1.7.104. One process, low priority; needs >=16 GB free.
# Run run.sh first (this uses its ids.json and cache). Same variables as run.sh. FORK_TIP = the fork commit to scan.
set -e
OUT=${IDMAP_OUT:?set IDMAP_OUT to the folder for the results}
: "${COMMONLIB_FORK_DIR:?set COMMONLIB_FORK_DIR to a checkout of the CommonLibSSE-NG fork}" "${MFO_DIR:?set MFO_DIR}" "${APMF_DIR:?set APMF_DIR}"
RUN=${RUN:-nice -n 10}
HERE=$(cd "$(dirname "$0")" && pwd)
FORK_TIP=${FORK_TIP:-fde0f3ae}
mkdir -p "$OUT/cache" "$OUT/forksrc"
git -C "$COMMONLIB_FORK_DIR" archive "$FORK_TIP" | tar -x -C "$OUT/forksrc"
python3 "$HERE/collect_fork_ids.py" --fork "$OUT/forksrc" --own "$MFO_DIR/native" "$APMF_DIR/native" \
    --merge "$OUT/ids.json" -o "$OUT/ids-fork-full.json"
$RUN python3 "$HERE/idmap.py" --ids "$OUT/ids-fork-full.json" --out-dir "$OUT" --cache "$OUT/cache" --tag 1.7.104-fork-full
$RUN python3 "$HERE/se_bridge.py" --out-dir "$OUT" --idmap-csv "$OUT/idmap-1.7.104-fork-full.csv" --cache "$OUT/cache"
