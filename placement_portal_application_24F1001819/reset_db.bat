@echo off
cd /d "%~dp0"
if exist backend\placement.db (
    del /f backend\placement.db
    echo Database deleted. Start the server with run_backend.bat
) else (
    echo placement.db not found.
)
