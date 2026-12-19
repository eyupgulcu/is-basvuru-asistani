#!/bin/bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
APP="$HOME/Library/Application Support/eyupgulcu-is"
if [[ "$(uname -s)" != Darwin ]]; then echo "macOS için hazırlanmıştır."; exit 1; fi
if ! command -v uv >/dev/null; then
  if command -v brew >/dev/null; then
    read -rp "Homebrew üzerinden uv kurulsun mu? E/H " yn
    case "$yn" in E|e) brew install uv ;; *) exit 1 ;; esac
  else
    echo "Önce https://docs.astral.sh/uv/getting-started/installation/ üzerinden uv kurun ve tekrar deneyin."
    exit 1
  fi
fi
mkdir -p "$APP"
if [[ "$PWD" != "$APP" ]]; then
  cp -R is-basvuru requirements.txt profil.md "$APP/"
fi
cd "$APP"
if [[ ! -x .venv/bin/python ]]; then uv venv --python 3.12 .venv; fi
uv pip sync --python .venv/bin/python requirements.txt
.venv/bin/python -m playwright install chromium
.venv/bin/python is-basvuru/scripts/mac.py "$@"
