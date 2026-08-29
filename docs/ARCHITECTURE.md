# Architecture

```text
Browser
  │
  ▼
FastAPI + Jinja
  │
  ├── Semantic service ──> Wn / SQLite / OEWN 2025
  │
  └── Workspace service ─> workspace.sqlite3
```

The lexical store and user workspace are separate.

### Core rule

The canonical lexical dataset is queried, not mutated, by WordNetX.

The workspace is the only place where user-created notes and imported files
are written.
