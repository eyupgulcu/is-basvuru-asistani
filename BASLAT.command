#!/bin/bash
set -eu
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
cd "$HOME/Library/Application Support/eyupgulcu-is"
.venv/bin/python is-basvuru/scripts/mac.py --start
