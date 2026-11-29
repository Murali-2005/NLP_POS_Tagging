@echo off
setlocal EnableDelayedExpansion

echo ========================================================
echo       Starting GrammAI - Educational NLP System
echo ========================================================
echo.

:: 1. Ensure .venv exists
if not exist ".venv\Scripts\python.exe" (
    echo [*] Creating virtual environment (.venv)...
    python -m venv .venv
)

:: 2. Activate virtual environment
call .venv\Scripts\activate.bat

:: 3. Check if streamlit is installed inside .venv
if not exist ".venv\Scripts\streamlit.exe" (
    echo [*] Dependencies not found in .venv. Installing requirements...
    echo [*] This will take 1-2 minutes on the first run...
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    python -m spacy download en_core_web_sm
)

echo.
echo [*] Launching Streamlit Dashboard at http://localhost:8501 ...
python -m streamlit run app.py

pause
