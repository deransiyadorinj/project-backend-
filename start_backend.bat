@echo off
REM ============================================================
REM  Tamil Ji Holidays - Start MariaDB + Flask Backend
REM  Run this script from the Tamiljiholidays-Backend folder
REM ============================================================

SET BASE=C:\Users\acer\Downloads\Tamiljiholidays-Backend
SET MARIADB_BIN=%BASE%\mariadb_server\bin
SET MARIADB_DATA=%BASE%\mariadb_server\data
SET MARIADB_INI=%BASE%\mariadb_server\my.ini
SET FLASK_DIR=%BASE%\backend
SET PYTHON=%FLASK_DIR%\venv\Scripts\python.exe

echo ============================================================
echo  Tamil Ji Holidays - Backend Startup
echo ============================================================

REM --- Step 1: Check if MariaDB is already running on port 3306 ---
netstat -ano | findstr ":3306" >nul 2>&1
IF %ERRORLEVEL% EQU 0 (
    echo [OK] MariaDB already running on port 3306
) ELSE (
    echo [*] Starting MariaDB server...
    start "" /B "%MARIADB_BIN%\mysqld.exe" --defaults-file="%MARIADB_INI%"
    timeout /t 5 /nobreak >nul
    netstat -ano | findstr ":3306" >nul 2>&1
    IF %ERRORLEVEL% EQU 0 (
        echo [OK] MariaDB started successfully on port 3306
    ) ELSE (
        echo [ERROR] MariaDB failed to start! Check the error log at:
        echo         %MARIADB_DATA%\*.err
        pause
        exit /b 1
    )
)

echo.
echo [*] Starting Flask Backend on http://127.0.0.1:5000 ...
echo [*] Press Ctrl+C to stop Flask.
echo ============================================================
echo.

cd /d "%FLASK_DIR%"
"%PYTHON%" app.py
