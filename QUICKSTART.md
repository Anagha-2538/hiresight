# HireSight Quick Start Guide

This guide will help you get HireSight up and running in minutes.

## Prerequisites

- Python 3.9 or higher
- PostgreSQL 14 or higher (or use Railway for cloud database)
- 2GB RAM minimum
- Internet connection (for downloading models)

## Quick Setup (5 minutes)

### 1. Install Dependencies

```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install all required packages
pip install -r requirements.txt

# Download spaCy language model
python -m spacy download en_core_web_sm
```

### 2. Set Up Database

**Option A: Local PostgreSQL**
```bash
# Create database
createdb hiresight

# Set environment variables
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=hiresight
export DB_USER=postgres
export DB_PASSWORD=your_password
```

**Option B: Railway (Cloud)**
```bash
# Create PostgreSQL database on Railway
# Copy connection details and set environment variables
export DB_HOST=your-railway-host.railway.app
export DB_PORT=5432
export DB_NAME=railway
export DB_USER=postgres
export DB_PASSWORD=your_railway_password
```

### 3. Initialize Database and Load Sample Data

```bash
# The ingestion script will create tables automatically
python run_ingestion.py
```

This will:
- Create the database schema (jobs and job_embeddings tables)
- Load 73 sample job listings
- Extract skills from each job
- Generate and store embeddings

Expected output:
```
✅ Database tables created successfully
📊 Processing 73 jobs...
✅ Successfully ingested 73 jobs
```

### 4. Launch the Application

```bash
# Using the startup script (recommended)
python run_app.py

# Or directly with Streamlit
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

## First Steps

### 1. Browse Job Listings
- Navigate to the **Job Listings** tab
- Explore available positions
- Use filters to narrow down by location, experience, or skills
- Click "Apply on Company Site" to visit the original job posting

### 2. Match Your Resume
- Go to the **Resume Match** tab
- Select a job from the dropdown
- Upload your resume (PDF or TXT format)
- View your match score and skill analysis
- See which skills you have and which you're missing

### 3. Explore Market Insights
- Visit the **Market Insights** tab
- View top in-demand skills
- Analyze salary trends by experience level
- Understand market demand for different technologies

## Troubleshooting

### "Failed to connect to database"
- Verify PostgreSQL is running: `pg_isready`
- Check environment variables are set correctly
- Ensure database exists: `psql -l | grep hiresight`

### "spaCy model not found"
- Download the model: `python -m spacy download en_core_web_sm`
- Verify installation: `python -c "import spacy; spacy.load('en_core_web_sm')"`

### "Module not found" errors
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

### Application is slow
- First launch is slower due to model loading (30-60 seconds)
- Subsequent page loads are fast due to caching
- Ensure you have at least 2GB RAM available

## Performance Tips

1. **Model Loading**: Models are loaded once at startup and cached
2. **Resume Caching**: Upload your resume once, it's cached for the session
3. **Database Queries**: Results are cached for 5-10 minutes
4. **Embeddings**: Job embeddings are precomputed during ingestion

## Next Steps

- Add more job listings by creating CSV files and running ingestion
- Customize the skill taxonomy in `ml/skill_extractor.py`
- Adjust caching settings in `config/settings.py`
- Deploy to Streamlit Cloud for public access

## Getting Help

- Check the main README.md for detailed documentation
- Review the design document in `.kiro/specs/hiresight-platform/design.md`
- Check logs for error messages
- Ensure all dependencies are installed correctly

## Sample Resume for Testing

If you don't have a resume handy, create a simple text file:

```text
John Doe
Software Engineer

Skills:
- Python, JavaScript, React
- PostgreSQL, MongoDB
- Docker, Kubernetes
- Machine Learning, TensorFlow

Experience:
Senior Software Engineer at Tech Corp (2020-2024)
- Built scalable web applications using React and Node.js
- Implemented ML models for recommendation systems
- Managed PostgreSQL databases and optimized queries

Education:
BS Computer Science, University of Technology
```

Save as `sample_resume.txt` and upload to test the matching functionality.

## What's Next?

Once you're comfortable with the basics:
1. Explore the codebase structure
2. Run the test suite: `pytest`
3. Review the requirements and design documents
4. Consider contributing improvements!

Happy job hunting! 🎯
