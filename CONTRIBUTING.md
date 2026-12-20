# Contributing

Use Windows x64 and Python 3.11 with Tk. In PowerShell, from the repository root, run

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python dictation.py
```

Before opening a pull request, run

```powershell
ruff check .
ruff format --check .
python -m unittest discover -s tests -v
```

Tests use synthetic data and mocked HTTP requests. Never include API keys, transcripts, recordings or identifying screenshots. Describe the behavior change and how you tested it.

## Packaging

Install Inno Setup 6 and put its compiler on PATH. Run

```powershell
python -m PyInstaller --clean --onefile --windowed --name NaN-Dictation dictation.py
iscc setup.iss
```

Find both executables in `dist`. Use a clean Windows runner for public releases. Check startup, shortcut registration, clipboard and exit before publishing.
