#!/usr/bin/env bash
# Open a persistent Chrome on the desktop display with CDP enabled, so a human
# logs in by hand and automation can then attach to that SAME window.
#
#   bin/open_browser.sh wallapop
#
# Never runs on :99, that display is the live IWCS session.
set -euo pipefail

SITE="${1:-wallapop}"
PORT="${CDP_PORT:-9222}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROFILE="$ROOT/profiles/$SITE"
LOG="$ROOT/profiles/$SITE.chrome.log"

case "$SITE" in
  wallapop)    URL="https://es.wallapop.com/" ;;
  milanuncios) URL="https://www.milanuncios.com/" ;;
  vinted)      URL="https://www.vinted.es/" ;;
  facebook)    URL="https://www.facebook.com/marketplace/" ;;
  *) echo "unknown site: $SITE" >&2; exit 2 ;;
esac

export DISPLAY="${DISPLAY:-:1}"
if [ "$DISPLAY" = ":99" ]; then
  echo "refusing to run on :99, that display belongs to IWCS" >&2
  exit 3
fi

if curl -s --max-time 2 "http://127.0.0.1:$PORT/json/version" >/dev/null 2>&1; then
  echo "a CDP browser is already listening on $PORT, not launching a second one"
  curl -s "http://127.0.0.1:$PORT/json/version"
  exit 0
fi

mkdir -p "$PROFILE"
setsid nohup google-chrome \
  --user-data-dir="$PROFILE" \
  --remote-debugging-port="$PORT" \
  --remote-allow-origins="http://127.0.0.1:$PORT" \
  --no-first-run \
  --no-default-browser-check \
  --lang=es-ES \
  --window-size=1500,1000 \
  "$URL" >"$LOG" 2>&1 &
disown || true

for _ in $(seq 1 40); do
  if curl -s --max-time 2 "http://127.0.0.1:$PORT/json/version" >/dev/null 2>&1; then
    echo "chrome up on $DISPLAY, CDP on 127.0.0.1:$PORT, profile $PROFILE"
    curl -s "http://127.0.0.1:$PORT/json/version"
    exit 0
  fi
  sleep 0.5 & wait $!   # backgrounded: a foreground sleep is blocked in this sandbox
done
echo "chrome did not expose CDP within 20s, see $LOG" >&2
exit 1
