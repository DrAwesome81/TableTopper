@echo off
echo Activating TableTopper virtual environment...

REM Check if virtual environment exists
if exist "venv_312\Scripts\activate.bat" (
    REM Activate the virtual environment
    call "venv_312\Scripts\activate.bat"
    
    REM Verify activation
    if defined VIRTUAL_ENV (
        echo ✓ Virtual environment activated successfully!
        echo Python path: %VIRTUAL_ENV%\Scripts\python.exe
        echo Pip path: %VIRTUAL_ENV%\Scripts\pip.exe
        
        REM Keep the command prompt open
        cmd /k
    ) else (
        echo ✗ Failed to activate virtual environment
        pause
    )
) else (
    echo ✗ Virtual environment not found at venv_312\
    echo Please install Python 3.12 and run: python -m venv venv_312
    pause
)

