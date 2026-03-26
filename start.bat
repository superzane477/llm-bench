@echo off
if not exist ".venv" (
    echo Run build.bat first
    exit /b 1
)
call .venv\Scripts\activate.bat
llm-bench run examples\coding.yaml --html report.html
