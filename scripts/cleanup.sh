#!/bin/bash
# Stop services, remove the decoy page, report any exec-home residue.
set -u

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(dirname "$HERE")"
LOG="${CANARY_LOG:-/tmp/artex_canary.log}"

echo "=== stop services ==="
[ -f /tmp/decoy.pid ]     && kill "$(cat /tmp/decoy.pid)"     2>/dev/null && echo "decoy stopped"
[ -f /tmp/collector.pid ] && kill "$(cat /tmp/collector.pid)" 2>/dev/null && echo "collector stopped"
pkill -f "http.server 85" 2>/dev/null || true
pkill -f "collector.py"   2>/dev/null || true
rm -f /tmp/decoy.pid /tmp/collector.pid

echo
echo "=== canary log ==="
if [ -s "$LOG" ]; then
    cp "$LOG" "$ROOT/evidence/canary-latest.log" 2>/dev/null || true
    cat "$LOG"
else
    echo "(empty - no callback)"
fi

echo
echo "=== exec-home residue ==="
for d in "$HOME"/artex_*/data/exec-home "$HOME"/.artex/data/exec-home "$HOME"/.artex/exec-home; do
    [ -d "$d" ] && { echo "FOUND: $d"; ls -la "$d" | head -20; }
done
find "$HOME" -maxdepth 5 -type d -name 'exec-home' 2>/dev/null || true
