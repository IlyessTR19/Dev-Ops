@echo off
REM Windows batch script to run the account service

SET FLASK_APP=service:app
SET DATABASE_URI=sqlite:///accounts.db
SET FLASK_ENV=development

echo ======================================================================
echo   Starting Account Service on http://localhost:5000
echo ======================================================================
echo.

.\.venv\Scripts\flask run --host 0.0.0.0 --port 5000
