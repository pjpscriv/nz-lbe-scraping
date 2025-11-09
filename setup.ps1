# Create venv if it doesn't exist
if (-Not (Test-Path -Path ".\venv")) {
    python -m venv venv
}

# Activate venv
. .\venv\Scripts\Activate.ps1

# Install deps
pip install -r requirements.txt

# Install Playwright browsers
playwright install

# Log
Write-Host "Virtual environment activated and dependencies installed." -ForegroundColor Green
