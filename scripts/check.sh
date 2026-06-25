#!/usr/bin/env bash
set -euo pipefail

python3 -m compileall -q src game1.py
python3 -m pytest
