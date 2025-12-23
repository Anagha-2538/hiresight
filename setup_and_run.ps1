# HireSight - Setup and Run Script (PowerShell)
# This script sets environment variables and runs the application

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "HireSight Platform - Setup and Run" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Set database environment variables
Write-Host "Setting up database connection..." -ForegroundColor Yellow
$env:DB_HOST = "localhost"
$env:DB_PORT = "5432"
$env:DB_NAME = "hiresight"
$env:DB_USER = "postgres"
$env:DB_PASSWORD = "12345"

Write-Host "Database configured:" -ForegroundColor Green
Write-Host "  Host: $env:DB_HOST"
Write-Host "  Port: $env:DB_PORT"
Write-Host "  Database: $env:DB_NAME"
Write-Host "  User: $env:DB_USER"
Write-Host ""

# Ask user what to do
Write-Host "What would you like to do?" -ForegroundColor Yellow
Write-Host "  1. Run data ingestion (load jobs into database)"
Write-Host "  2. Run the application (start Streamlit app)"
Write-Host "  3. Both (ingestion then app)"
Write-Host ""
$choice = Read-Host "Enter your choice (1, 2, or 3)"

switch ($choice) {
    "1" {
        Write-Host ""
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host "Running Data Ingestion..." -ForegroundColor Cyan
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host "This will take 2-3 minutes to load ML models and process jobs." -ForegroundColor Yellow
        Write-Host ""
        
        python run_ingestion.py
        
        if ($LASTEXITCODE -ne 0) {
            Write-Host ""
            Write-Host "ERROR: Ingestion failed!" -ForegroundColor Red
            Write-Host "Please check:" -ForegroundColor Yellow
            Write-Host "  - PostgreSQL is running"
            Write-Host "  - Database 'hiresight' exists"
            Write-Host "  - Credentials are correct"
            pause
        } else {
            Write-Host ""
            Write-Host "Ingestion completed successfully!" -ForegroundColor Green
            pause
        }
    }
    
    "2" {
        Write-Host ""
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host "Starting HireSight Application..." -ForegroundColor Cyan
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host "The app will open in your browser at http://localhost:8501" -ForegroundColor Green
        Write-Host "Press Ctrl+C to stop the application." -ForegroundColor Yellow
        Write-Host ""
        
        streamlit run app.py
    }
    
    "3" {
        Write-Host ""
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host "Running Data Ingestion..." -ForegroundColor Cyan
        Write-Host "========================================" -ForegroundColor Cyan
        Write-Host "This will take 2-3 minutes..." -ForegroundColor Yellow
        Write-Host ""
        
        python run_ingestion.py
        
        if ($LASTEXITCODE -ne 0) {
            Write-Host ""
            Write-Host "ERROR: Ingestion failed!" -ForegroundColor Red
            pause
        } else {
            Write-Host ""
            Write-Host "Ingestion completed! Starting application..." -ForegroundColor Green
            Start-Sleep -Seconds 3
            Write-Host ""
            Write-Host "========================================" -ForegroundColor Cyan
            Write-Host "Starting HireSight Application..." -ForegroundColor Cyan
            Write-Host "========================================" -ForegroundColor Cyan
            Write-Host ""
            
            streamlit run app.py
        }
    }
    
    default {
        Write-Host "Invalid choice. Exiting." -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Script finished" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
