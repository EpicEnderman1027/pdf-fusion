#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
if [[ -x .venv/bin/python ]]; then exec .venv/bin/python pdf_fusion.py; fi
exec python3 pdf_fusion.py
