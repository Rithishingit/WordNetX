#!/usr/bin/env sh
set -eu
python -m compileall -q wordnetx
python -m pytest
