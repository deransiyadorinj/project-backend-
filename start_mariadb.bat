@echo off
REM ============================================================
REM  Start MariaDB only (for Tamil Ji Holidays)
REM ============================================================
SET MARIADB_BIN=C:\Users\acer\Downloads\Tamiljiholidays-Backend\mariadb_server\bin
SET MARIADB_INI=C:\Users\acer\Downloads\Tamiljiholidays-Backend\mariadb_server\my.ini

netstat -ano | findstr ":3306" >nul 2>&1
IF %ERRORLEVEL% EQU 0 (
    echo [OK] MariaDB already running on port 3306
    pause
    exit /b 0
)

echo [*] Starting MariaDB...
start "" /B "%MARIADB_BIN%\mysqld.exe" --defaults-file="%MARIADB_INI%"
timeout /t 5 /nobreak >nul
netstat -ano | findstr ":3306" >nul 2>&1
IF %ERRORLEVEL% EQU 0 (
    echo [OK] MariaDB running on port 3306
) ELSE (
    echo [ERROR] Failed to start MariaDB
)
pause
