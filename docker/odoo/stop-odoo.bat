@echo off
REM Stop Script for Odoo - AI Employee Gold Tier
REM This script stops Odoo and PostgreSQL containers

echo ============================================
echo   Stopping Odoo - AI Employee Gold Tier
echo ============================================
echo.

cd /d "%~dp0"

echo [1/2] Stopping containers...
docker-compose down

echo.
echo [2/2] Odoo stopped successfully.
echo.
echo To start Odoo again: docker-compose up -d
echo Or use: start-odoo.bat
echo.
