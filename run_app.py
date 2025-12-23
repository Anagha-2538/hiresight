"""
Startup script for HireSight application.

This script provides a simple way to launch the Streamlit app
with proper error handling and setup verification.
"""

import sys
import subprocess
import os


def check_dependencies():
    """Check if required dependencies are installed."""
    required_packages = [
        'streamlit',
        'pandas',
        'numpy',
        'sklearn',
        'sentence_transformers',
        'spacy',
        'psycopg2',
        'plotly',
        'PyPDF2'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n💡 Install missing packages with:")
        print("   pip install -r requirements.txt")
        return False
    
    return True


def check_spacy_model():
    """Check if spaCy model is downloaded."""
    try:
        import spacy
        spacy.load("en_core_web_sm")
        return True
    except OSError:
        print("❌ spaCy model 'en_core_web_sm' not found")
        print("\n💡 Download the model with:")
        print("   python -m spacy download en_core_web_sm")
        return False


def check_database():
    """Check if database connection is configured."""
    db_host = os.getenv("DB_HOST", "localhost")
    db_name = os.getenv("DB_NAME", "hiresight")
    
    print(f"📊 Database configuration:")
    print(f"   Host: {db_host}")
    print(f"   Database: {db_name}")
    print()
    
    return True


def main():
    """Main startup function."""
    print("🎯 HireSight - Starting Application")
    print("=" * 50)
    print()
    
    # Check dependencies
    print("🔍 Checking dependencies...")
    if not check_dependencies():
        sys.exit(1)
    print("✅ All dependencies installed")
    print()
    
    # Check spaCy model
    print("🔍 Checking spaCy model...")
    if not check_spacy_model():
        sys.exit(1)
    print("✅ spaCy model available")
    print()
    
    # Check database configuration
    check_database()
    
    # Launch Streamlit app
    print("🚀 Launching Streamlit application...")
    print("=" * 50)
    print()
    
    try:
        subprocess.run([
            "streamlit", "run", "app.py",
            "--server.headless", "true",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n\n👋 Application stopped by user")
    except Exception as e:
        print(f"\n❌ Error launching application: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
