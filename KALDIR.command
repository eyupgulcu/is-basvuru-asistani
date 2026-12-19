#!/bin/bash
set -eu
cd "$HOME/Library/Application Support/eyupgulcu-is"
.venv/bin/python is-basvuru/scripts/mac.py --remove
