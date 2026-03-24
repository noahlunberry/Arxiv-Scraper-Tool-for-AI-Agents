@echo off
REM ============================================================
REM  ArXiv Research Idea Generator — One-Shot Runner
REM  Usage:  run.bat "your search query"
REM          run.bat "diffusion models" 3 google
REM ============================================================

title ArXiv Research Agent

REM --- Check Python is installed ---
python --version >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo         Download from https://www.python.org/downloads/
    pause
    exit /b 1
)

REM --- Install dependencies if needed ---
if not exist "venv" (
    echo [SETUP] Creating virtual environment...
    python -m venv venv
    call venv\Scripts\activate.bat
    echo [SETUP] Installing dependencies...
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate.bat
)

REM --- Load .env file if it exists ---
if exist ".env" (
    for /f "usebackq tokens=1,* delims==" %%a in (".env") do (
        REM Skip lines starting with #
        echo %%a | findstr /b "#" >nul || set "%%a=%%b"
    )
)

REM --- Parse arguments ---
set QUERY=%~1
set PAPERS=%~2
set PROVIDER=%~3

if "%QUERY%"=="" (
    set /p QUERY="Enter your arXiv search query: "
)
if "%PAPERS%"=="" set PAPERS=1
if "%PROVIDER%"=="" set PROVIDER=openai

REM --- Run the agent ---
echo.
echo ============================================================
echo   Running ArXiv Research Agent
echo   Query   : %QUERY%
echo   Papers  : %PAPERS%
echo   Provider: %PROVIDER%
echo ============================================================
echo.

python agent.py "%QUERY%" --papers %PAPERS% --provider %PROVIDER%

echo.
echo Done! Check the 'output' folder for your generated research ideas.
pause
