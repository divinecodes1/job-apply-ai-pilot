$ErrorActionPreference = "Stop"

$pythonHome = Join-Path $env:LOCALAPPDATA "Programs\Python\Python314"
$env:PYTHONHOME = $pythonHome

Set-Location $PSScriptRoot
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
