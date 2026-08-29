$ErrorActionPreference = "Stop"
python -m compileall -q wordnetx
python -m pytest
