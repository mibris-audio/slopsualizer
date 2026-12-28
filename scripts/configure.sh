#!/bin/sh
cd "$(dirname "$0")/.."
if command -v python3 >/dev/null 2>&1; then
    python3 -m slopsualizer --configure "$@"
elif command -v python >/dev/null 2>&1; then
    python -m slopsualizer --configure "$@"
else
    echo "Python 3 not found. Install it from https://www.python.org/downloads/ first."
    exit 1
fi
