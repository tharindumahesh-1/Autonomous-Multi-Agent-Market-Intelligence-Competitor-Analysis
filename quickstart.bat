@echo off
REM CompetiScout Quick Start Script for Windows
REM This script helps you set up and run CompetiScout quickly

echo ========================================
echo  CompetiScout Quick Start
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
echo.

REM Check if requirements are installed
echo Checking dependencies...
python -c "import streamlit" 2>nul
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
    echo.
) else (
    echo Dependencies already installed.
    echo.
)

REM Check if .env file exists
if not exist ".env" (
    echo.
    echo WARNING: .env file not found!
    echo Please create .env from .env.example and add your API keys.
    echo.
    pause
    exit /b 1
)

REM Run setup verification
echo Running setup verification...
python verify_setup.py
echo.

REM Ask user what to do
echo.
echo What would you like to do?
echo 1. Run Streamlit UI (Recommended)
echo 2. Run Examples
echo 3. Run Tests
echo 4. Exit
echo.

set /p choice="Enter your choice (1-4): "

if "%choice%"=="1" (
    echo.
    echo Starting Streamlit app...
    echo.
    streamlit run app.py
) else if "%choice%"=="2" (
    echo.
    echo Running examples...
    echo.
    python examples.py
    pause
) else if "%choice%"=="3" (
    echo.
    echo Running tests...
    echo.
    pytest test_agents.py -v
    pause
) else if "%choice%"=="4" (
    echo.
    echo Goodbye!
    exit /b 0
) else (
    echo Invalid choice. Exiting.
    pause
    exit /b 1
)
