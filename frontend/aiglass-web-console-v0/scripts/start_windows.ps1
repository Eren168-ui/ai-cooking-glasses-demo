$ErrorActionPreference = "Stop"

Set-Location (Split-Path -Parent $PSScriptRoot)

if (!(Test-Path ".venv")) {
  python -m venv .venv
}

.\.venv\Scripts\activate
pip install -r requirements.txt
python server.py --mode offline --port 8791
