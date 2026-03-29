@echo off
REM Quick Start Script for Odoo - AI Employee Gold Tier
REM This script starts Odoo and waits for it to be ready

echo ============================================
echo   Odoo Quick Start - AI Employee Gold Tier
echo ============================================
echo.

cd /d "%~dp0"

echo [1/4] Starting Odoo and PostgreSQL containers...
docker-compose up -d

echo.
echo [2/4] Waiting for containers to initialize...
timeout /t 5 /nobreak >nul

echo.
echo [3/4] Checking container status...
docker-compose ps

echo.
echo [4/4] Odoo is starting up. This takes 2-3 minutes.
echo.
echo ============================================
echo   Access Odoo at: http://localhost:8069
echo   Default credentials: admin / admin
echo.
echo   IMPORTANT: Change password immediately!
echo ============================================
echo.
echo To view logs: docker-compose logs -f
echo To stop Odoo: docker-compose down
echo.
