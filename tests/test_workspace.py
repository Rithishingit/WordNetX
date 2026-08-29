from wordnetx.core import workspace


def test_notes_are_parameterized_and_persist(monkeypatch, tmp_path):
    db = tmp_path / "workspace.sqlite3"
    monkeypatch.setattr(workspace, "WORKSPACE_DB", db)

    workspace.init()
    note = workspace.create_note("A note", "Keep canonical data separate.")
    notes = workspace.list_notes()

    assert note["title"] == "A note"
    assert notes[0]["body"] == "Keep canonical data separate."
