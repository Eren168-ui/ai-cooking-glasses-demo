@echo off
setlocal

cd /d "%~dp0.."

if not exist ".venv" (
  python -m venv .venv
)

call .venv\Scripts\activate
pip install -r requirements.txt
python server.py --mode offline --port 8791
