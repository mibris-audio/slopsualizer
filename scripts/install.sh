#!/bin/sh
cd "$(dirname "$0")/.."
if command -v python3 >/dev/null 2>&1; then
    python3 -m pip install -r requirements.txt
elif command -v python >/dev/null 2>&1; then
    python -m pip install -r requirements.txt
else
    echo "Python 3 not found. Install it from https://www.python.org/downloads/ first."
    exit 1
fi
echo "Done. Now double-click run.sh to start."
