from __future__ import annotations

import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA_DIR = PROJECT_ROOT / "wordnetx_data" / "wn_data"
WORKSPACE_DB = PROJECT_ROOT / "wordnetx_data" / "workspace.sqlite3"


def wordnet_data_dir() -> Path:
    raw = os.getenv("WORDNETX_DATA_DIR", "").strip()
    path = Path(raw).expanduser() if raw else DEFAULT_DATA_DIR
    return path.resolve()


def host() -> str:
    return os.getenv("WORDNETX_HOST", "127.0.0.1")


def port() -> int:
    return int(os.getenv("WORDNETX_PORT", "8787"))
