@echo off
setlocal EnableDelayedExpansion

echo =====================================================================
echo           GrammAI - Virtual Environment Setup Script (.venv)
echo =====================================================================
echo.

:: 1. Check Python installation
where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python was not found in your system PATH.
    echo Please install Python 3.10, 3.11, or 3.12 from https://www.python.org/
    echo Make sure to check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo [*] Detected: %PYTHON_VERSION%

:: 2. Create Virtual Environment
set VENV_DIR=.venv

if exist "%VENV_DIR%" (
    echo [*] Virtual environment directory '%VENV_DIR%' already exists.
) else (
    echo [*] Creating virtual environment in '%VENV_DIR%'...
    python -m venv %VENV_DIR%
    if %ERRORLEVEL% NEQ 0 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
    echo [SUCCESS] Virtual environment created successfully.
)

:: 3. Activate Virtual Environment
echo [*] Activating virtual environment...
call %VENV_DIR%\Scripts\activate.bat

:: 4. Upgrade pip
echo [*] Upgrading pip...
python -m pip install --upgrade pip

:: 5. Install requirements
echo [*] Installing dependencies from requirements.txt...
pip install -r requirements.txt
if %ERRORLEVEL% NEQ 0 (
    echo [WARNING] Some dependencies failed to install. Check internet connection.
)

:: 6. Download spaCy model
echo [*] Downloading spaCy English model (en_core_web_sm)...
python -m spacy download en_core_web_sm

echo.
echo =====================================================================
echo [SUCCESS] Virtual environment setup complete!
echo.
echo To activate this environment in PowerShell / Command Prompt:
echo   .venv\Scripts\activate
echo.
echo To run the GrammAI application:
echo   streamlit run app.py
echo =====================================================================
echo.
pause
