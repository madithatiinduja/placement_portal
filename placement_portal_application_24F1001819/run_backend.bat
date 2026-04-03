@echo off
cd /d "%~dp0"
set PYTHONPATH=%CD%
echo Installing dependencies...
pip install -r backend\requirements.txt -q
echo Starting Flask server at http://localhost:5000
python -m backend.run
