#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
if [ ! -f .venv/bin/python ]; then
  python3 -m venv .venv
  .venv/bin/python -m pip install Flask==3.1.3 SQLAlchemy==2.0.45
fi
.venv/bin/python -m flask --app app init-db
printf '%s\n' 'Open http://127.0.0.1:5055. Press Ctrl+C to stop.'
exec .venv/bin/python app.py
