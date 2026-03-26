@echo off
echo Building llm-bench...

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo Error: python is not installed
    exit /b 1
)

if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)

call .venv\Scripts\activate.bat

echo Installing dependencies...
pip install -e ".[dev]"

echo Running tests...
python -m pytest tests/ -v

echo.
echo Build successful!
echo.
echo Usage:
echo   .venv\Scripts\activate.bat
echo   llm-bench run examples\coding.yaml
