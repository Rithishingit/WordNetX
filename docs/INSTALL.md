# Installation

## Windows

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -e ".[dev]"
python -m wordnetx.cli.main setup
python -m pytest
python -m wordnetx.cli.main run
```

The first setup downloads Open English WordNet 2025 into the configured
WordNetX data directory. The application does not bundle the dataset in Git.

## Custom data location

Set:

```powershell
$env:WORDNETX_DATA_DIR="D:\WordNetXData\wn_data"
```

before running setup.

## No API key

WordNetX's core features do not require an API key or hosted AI service.
