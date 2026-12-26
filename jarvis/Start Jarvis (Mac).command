#!/bin/sh
# Double-click to start Jarvis. The first time, this installs uv
# (https://docs.astral.sh/uv), which fetches Python and everything Jarvis needs.
cd "$(dirname "$0")" || exit 1
PATH="$HOME/.local/bin:$PATH"
if ! command -v uv >/dev/null 2>&1; then
  echo "First start: getting Jarvis ready. This takes a few minutes."
  curl -LsSf https://astral.sh/uv/install.sh | sh
fi
if ! command -v uv >/dev/null 2>&1; then
  echo "Setup did not finish. Check your internet connection and try again."
  exit 1
fi
exec uv run --no-project --python 3.13 --with-requirements requirements.txt jarvis.py "$@"
