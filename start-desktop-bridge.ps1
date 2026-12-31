$python = Join-Path $PSScriptRoot ".venv-desktop\Scripts\python.exe"

if (-not (Test-Path $python)) {
    throw "Desktop virtual environment not found at $python"
}

& $python -m desktop_app.bridge
