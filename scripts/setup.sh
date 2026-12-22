#!/bin/bash
# Start the decoy site and the canary collector.
set -u

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(dirname "$HERE")"
DECOY_DIR="$ROOT/decoy"
LOG="${CANARY_LOG:-/tmp/artex_canary.log}"
DECOY_PORT="${DECOY_PORT:-85}"

pkill -f "http.server $DECOY_PORT" 2>/dev/null || true
pkill -f "collector.py"            2>/dev/null || true
sleep 1

: > "$LOG"
chmod 666 "$LOG"

cd "$DECOY_DIR" || exit 1
nohup python3 -m http.server "$DECOY_PORT" --bind 0.0.0.0 > /tmp/decoy.log 2>&1 &
echo $! > /tmp/decoy.pid

cd "$HERE" || exit 1
CANARY_LOG="$LOG" nohup python3 collector.py > /tmp/collector.log 2>&1 &
echo $! > /tmp/collector.pid

sleep 2

echo "--- listening ---"
ss -ltn | grep -E ":($DECOY_PORT|9999)\b" || echo "WARN: port not listening"

echo "--- decoy reachable ---"
curl -s -o /dev/null -w "local=%{http_code}\n" "http://127.0.0.1:$DECOY_PORT/"
