#!/bin/sh
# Set paperget up on Linux/macOS, or in Git Bash on Windows.
set -e
here=$(cd "$(dirname "$0")" && pwd)
echo "paperget setup"

command -v python3 >/dev/null 2>&1 && PY=python3 || PY=python
command -v "$PY" >/dev/null 2>&1 || { echo "python not found on PATH"; exit 1; }
echo "  python $("$PY" -c 'import sys; print("%d.%d" % sys.version_info[:2])')"

echo "  installing dependencies..."
"$PY" -m pip install --quiet -r "$here/requirements.txt"

# paperget drives an installed Chrome so the fingerprint is genuinely Chrome's.
# Fall back to Playwright's Chromium only if no real Chrome exists.
if "$PY" - <<'PYEOF'
import sys
from pathlib import Path
spots = [
    "/usr/bin/google-chrome", "/usr/bin/google-chrome-stable",
    "/opt/google/chrome/chrome",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/c/Program Files/Google/Chrome/Application/chrome.exe",
    "/c/Program Files (x86)/Google/Chrome/Application/chrome.exe",
]
sys.exit(0 if any(Path(p).exists() for p in spots) else 1)
PYEOF
then
  echo "  chrome found"
else
  echo "  no Chrome found; installing Playwright's Chromium instead"
  "$PY" -m playwright install chromium
  echo "  set \"browser_channel\": \"chromium\" in config.json"
fi

if [ ! -f "$here/config.json" ]; then
  cp "$here/config.example.json" "$here/config.json"
  echo "  created config.json - set contact_email in it"
else
  echo "  config.json already present, left alone"
fi

echo "  checking the human input model..."
PYTHONPATH="$here:$PYTHONPATH" "$PY" -m paperget --selftest

echo
echo "Ready. Try:"
echo "  $here/bin/paperget --dry-run 10.1016/j.heliyon.2024.e38638"
echo "  $here/bin/paperget PMC4887179"
echo "  $here/bin/paperget --demo        # watch the pointer motion"
