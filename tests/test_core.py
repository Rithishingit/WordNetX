from pathlib import Path

from wordnetx import config


def test_default_data_dir_is_inside_project(monkeypatch):
    monkeypatch.delenv("WORDNETX_DATA_DIR", raising=False)
    path = config.wordnet_data_dir()
    assert path.name == "wn_data"
    assert path.parent.name == "wordnetx_data"


def test_custom_data_dir(monkeypatch, tmp_path):
    monkeypatch.setenv("WORDNETX_DATA_DIR", str(tmp_path / "data"))
    assert config.wordnet_data_dir() == (tmp_path / "data").resolve()
