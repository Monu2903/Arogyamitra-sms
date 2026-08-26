<#
Usage: .\run_backend.ps1
This script activates a venv (if present), loads .env into the process, and starts Flask.
#>
param()

Set-StrictMode -Version Latest

$here = Split-Path -Path $MyInvocation.MyCommand.Path -Parent
Push-Location $here

# Activate venv if present
if (Test-Path .venv\Scripts\Activate.ps1) {
    Write-Host "Activating .venv..."
    . .venv\Scripts\Activate.ps1
}

# Load .env file
if (Test-Path .env) {
    Get-Content .env | ForEach-Object {
        if ($_ -match '^\s*#') { return }
        $parts = $_ -split '=', 2
        if ($parts.Length -eq 2) {
            $name = $parts[0].Trim()
            $value = $parts[1].Trim()
            if ($name) { Set-Item -Path Env:$name -Value $value }
        }
    }
    Write-Host "Loaded .env"
} else {
    Write-Host "No .env file found. Using environment variables if set."
}

$env:FLASK_APP = "app.py"
$env:FLASK_ENV = "development"

Write-Host "Starting Flask on port $($env:FLASK_PORT)"
python -m flask run --host=0.0.0.0 --port $env:FLASK_PORT

Pop-Location
