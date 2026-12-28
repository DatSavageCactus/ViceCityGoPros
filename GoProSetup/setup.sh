#!/bin/sh
# ViceCityGoPros setup for Linux: sh setup.sh [game folder]
command -v python3 >/dev/null || { echo "Install python3 first, then run this again."; exit 1; }
exec python3 -I "$(dirname "$0")/setup.py" "$@"
