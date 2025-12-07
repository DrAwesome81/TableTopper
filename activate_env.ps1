# PowerShell script to activate the TableTopper virtual environment
# Run this script or source it in your PowerShell profile

Write-Host "Activating TableTopper virtual environment..." -ForegroundColor Green

# Check if virtual environment exists
if (Test-Path ".\venv_312\Scripts\Activate.ps1") {
    # Activate the virtual environment
    & ".\venv_312\Scripts\Activate.ps1"
    
    # Verify activation
    if ($env:VIRTUAL_ENV) {
        Write-Host "✓ Virtual environment activated successfully!" -ForegroundColor Green
        Write-Host "Python path: $env:VIRTUAL_ENV\Scripts\python.exe" -ForegroundColor Cyan
        Write-Host "Pip path: $env:VIRTUAL_ENV\Scripts\pip.exe" -ForegroundColor Cyan
    } else {
        Write-Host "✗ Failed to activate virtual environment" -ForegroundColor Red
    }
} else {
    Write-Host "✗ Virtual environment not found at .\venv_312\" -ForegroundColor Red
    Write-Host "Please install Python 3.12 and run: python -m venv venv_312" -ForegroundColor Yellow
}

