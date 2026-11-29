<#
.SYNOPSIS
    Automated Virtual Environment Setup Script for GrammAI
.DESCRIPTION
    Creates Python virtual environment (.venv), upgrades pip, installs required dependencies,
    and downloads the spaCy English NLP model.
#>

[CmdletBinding()]
param (
    [string]$VenvPath = ".venv",
    [switch]$ForceRecreate = $false
)

$ErrorActionPreference = "Stop"

Write-Host "=====================================================================" -ForegroundColor Cyan
Write-Host "          GrammAI - PowerShell Virtual Environment Setup Script      " -ForegroundColor Cyan
Write-Host "=====================================================================" -ForegroundColor Cyan
Write-Host ""

# 1. Check Python
try {
    $pythonCmd = Get-Command python -ErrorAction Stop
    $pyVer = & python --version 2>&1
    Write-Host "[*] Detected Python: $pyVer ($($pythonCmd.Source))" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Python was not found in PATH." -ForegroundColor Red
    Write-Host "Please install Python 3.10+ and ensure 'Add Python to PATH' is checked." -ForegroundColor Yellow
    exit 1
}

# 2. Check if recreating
if ($ForceRecreate -and (Test-Path $VenvPath)) {
    Write-Host "[*] Removing existing virtual environment at '$VenvPath'..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force $VenvPath
}

# 3. Create .venv if not present
if (-not (Test-Path $VenvPath)) {
    Write-Host "[*] Creating virtual environment at '$VenvPath'..." -ForegroundColor Cyan
    & python -m venv $VenvPath
    Write-Host "[SUCCESS] Virtual environment created." -ForegroundColor Green
} else {
    Write-Host "[*] Virtual environment already exists at '$VenvPath'." -ForegroundColor Yellow
}

# 4. Activate in current session
$activateScript = Join-Path $VenvPath "Scripts\Activate.ps1"
if (Test-Path $activateScript) {
    Write-Host "[*] Activating virtual environment..." -ForegroundColor Cyan
    & $activateScript
}

$venvPython = Join-Path $VenvPath "Scripts\python.exe"

# 5. Upgrade pip
Write-Host "[*] Upgrading pip..." -ForegroundColor Cyan
& $venvPython -m pip install --upgrade pip --quiet

# 6. Install dependencies
Write-Host "[*] Installing project requirements from requirements.txt..." -ForegroundColor Cyan
& $venvPython -m pip install -r requirements.txt

# 7. Download spaCy model
Write-Host "[*] Downloading spaCy model 'en_core_web_sm'..." -ForegroundColor Cyan
& $venvPython -m spacy download en_core_web_sm

Write-Host ""
Write-Host "=====================================================================" -ForegroundColor Green
Write-Host " [SUCCESS] GrammAI Virtual Environment Setup Completed Successfully! " -ForegroundColor Green
Write-Host "=====================================================================" -ForegroundColor Green
Write-Host ""
Write-Host "To activate this environment:" -ForegroundColor Yellow
Write-Host "  $activateScript" -ForegroundColor White
Write-Host ""
Write-Host "To launch the GrammAI Web App:" -ForegroundColor Yellow
Write-Host "  streamlit run app.py" -ForegroundColor White
Write-Host ""
