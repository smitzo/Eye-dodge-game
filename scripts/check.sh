#!/usr/bin/env bash
set -euo pipefail

python -m compileall -q src game1.py
python -m pytest
