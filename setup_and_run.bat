@echo off
REM HireSight - Setup and Run Script
REM This script sets environment variables and runs the application

echo ========================================
echo HireSight Platform - Setup and Run
echo ========================================
echo.

REM Set database environment variables
echo Setting up database connection...
set DB_HOST=localhost
set DB_PORT=5432
set DB_NAME=hiresight
set DB_USER=postgres
set DB_PASSWORD=12345

echo Database configured:
echo   Host: %DB_HOST%
echo   Port: %DB_PORT%
echo   Database: %DB_NAME%
echo   User: %DB_USER%
echo.

REM Check if user wants to run ingestion or app
echo What would you like to do?
echo   1. Run data ingestion (load jobs into database)
echo   2. Run the application (start Streamlit app)
echo   3. Both (ingestion then app)
echo.
set /p choice="Enter your choice (1, 2, or 3): "

if "%choice%"=="1" goto ingestion
if "%choice%"=="2" goto runapp
if "%choice%"=="3" goto both
echo Invalid choice. Exiting.
goto end

:ingestion
echo.
echo ========================================
echo Running Data Ingestion...
echo ========================================
echo This will take 2-3 minutes to load ML models and process jobs.
echo.
python run_ingestion.py
if errorlevel 1 (
    echo.
    echo ERROR: Ingestion failed!
    echo Please check:
    echo   - PostgreSQL is running
    echo   - Database 'hiresight' exists
    echo   - Credentials are correct
    pause
    goto end
)
echo.
echo Ingestion completed successfully!
pause
goto end

:runapp
echo.
echo ========================================
echo Starting HireSight Application...
echo ========================================
echo The app will open in your browser at http://localhost:8501
echo Press Ctrl+C to stop the application.
echo.
streamlit run app.py
goto end

:both
echo.
echo ========================================
echo Running Data Ingestion...
echo ========================================
echo This will take 2-3 minutes...
echo.
python run_ingestion.py
if errorlevel 1 (
    echo.
    echo ERROR: Ingestion failed!
    pause
    goto end
)
echo.
echo Ingestion completed! Starting application...
timeout /t 3
echo.
echo ========================================
echo Starting HireSight Application...
echo ========================================
echo.
streamlit run app.py
goto end

:end
echo.
echo ========================================
echo Script finished
echo ========================================
