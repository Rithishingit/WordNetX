# WordNetX

> **Semantic intelligence, locally.**

WordNetX is a local-first English lexical and semantic exploration app built
around the Open English WordNet. Search a word, inspect its senses, follow
real lexical relations, explore a bounded semantic graph, and analyze text
without sending the text to a hosted AI service.

![WordNetX](docs/assets/wordnetx-brand-source.png)

## Why WordNetX is different

WordNetX is deliberately **not** a chatbot pretending to be a dictionary.

The core result comes from a real lexical resource:

- **Open English WordNet 2025** is installed locally by the setup command.
- Search, senses, synsets, definitions, examples, and relations come from
  the installed WordNet data.
- User workspace data is kept separately from the canonical lexical resource.
- No API key is required.
- No large language model is required.
- The canonical WordNet data is treated as read-only by WordNetX.
- The web UI is backed by a small FastAPI application and vanilla JavaScript,
  keeping the runtime light and inspectable.

## What is included

- Semantic Explorer
- Sense and synset inspection
- Bounded relationship graph
- Text analyzer using real WordNet lookups
- Private workspace for notes and imports
- CSV, JSON, TXT and Markdown import storage
- Command palette
- Dark / light / system appearance
- Keyboard-first navigation
- Local health and data-status endpoint
- Automated tests

## Requirements

- Python 3.11, 3.12 or 3.13
- Internet access for the first OEWN download
- After the dataset is installed, normal lookup is local

## Windows: fastest setup

Open PowerShell:

```powershell
cd C:\Developer\WordNetX
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -e ".[dev]"
python -m wordnetx.cli.main setup
python -m pytest
python -m wordnetx.cli.main run
```

Then open:

```text
http://127.0.0.1:8787
```

### If Python is already installed in your environment

You can skip the virtual-environment creation and start at:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

## CLI

```powershell
wordnetx setup
wordnetx run
```

The module form works too:

```powershell
python -m wordnetx.cli.main setup
python -m wordnetx.cli.main run
```

## Data model

WordNetX keeps two worlds separate:

```text
Open English WordNet
        │
        ▼
      Wn / SQLite
        │
        ▼
  Read-only query layer
        │
        ├── Explore
        └── Analyze

User imports / notes
        │
        ▼
workspace.sqlite3
```

The canonical lexical data is never used as a writable user workspace.

## API

Useful local endpoints:

```text
GET  /api/health
GET  /api/search?q=language
GET  /api/concept/{synset_id}
GET  /api/graph/{synset_id}?depth=1&limit=24
POST /api/analyze
POST /api/workspace/notes
GET  /api/workspace/notes
```

The API intentionally returns source-backed values rather than generated
facts.

## Project layout

```text
WordNetX/
├── .github/
│   └── workflows/
│       └── ci.yml
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DATA_MODEL.md
│   ├── DESIGN.md
│   ├── INSTALL.md
│   └── RELEASE.md
├── scripts/
│   ├── check.ps1
│   └── check.sh
├── tests/
│   ├── test_api.py
│   ├── test_core.py
│   └── test_workspace.py
├── wordnetx/
│   ├── api/
│   ├── cli/
│   ├── core/
│   ├── static/
│   └── templates/
├── .env.example
├── .gitignore
├── CHANGELOG.md
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── LICENSE
├── NOTICE
├── pyproject.toml
├── README.md
├── SECURITY.md
└── THIRD_PARTY_NOTICES.md
```

## GitHub

After the local build passes:

```powershell
git init
git add .
git commit -m "Build WordNetX local semantic explorer"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/WordNetX.git
git push -u origin main
```

Do not commit `.venv/`, `wordnetx_data/`, or your local workspace database.

## Status

This repository is the initial production-oriented foundation. The goal is
to keep the core small, observable and trustworthy while leaving room for
future multilingual lexicons, richer NLP pipelines and optional integrations.

## Windows shortcuts

After creating `.venv`, `SETUP-WORDNETX.bat` runs the dataset setup and `START-WORDNETX.bat` starts the local server.
