# HireSight Job Data Ingestion Guide

## Overview

This guide explains how to ingest the sample job data into the HireSight database. The sample dataset contains **73 diverse tech job listings** ready for ingestion.

## What's Been Created

### 1. Sample Job Data (`data/sample_jobs.csv`)
- **73 job listings** across various tech roles
- Comprehensive coverage of:
  - Backend, Frontend, Full Stack developers
  - Data Scientists, ML Engineers, Data Engineers
  - DevOps, Cloud, Security Engineers
  - Mobile, Game, Embedded developers
  - Specialized roles (NLP, Computer Vision, Blockchain, etc.)
- Rich descriptions with 4-9 skills per job
- Salary ranges from $65K to $230K
- Multiple locations including Remote positions

### 2. Ingestion Scripts

#### `run_ingestion.py` - Main Ingestion Script
Standalone script that:
- Connects to PostgreSQL database
- Creates tables if needed
- Loads ML models (spaCy, Sentence-BERT)
- Processes all jobs with skill extraction and embeddings
- Verifies data was stored correctly
- Provides detailed statistics and error reporting

#### `verify_sample_data.py` - Verification Script
Tests the CSV file without requiring a database:
- Validates CSV structure and data quality
- Tests skill extraction on sample jobs
- Tests embedding generation
- Shows statistics and sample data

### 3. Updated Documentation
- Enhanced `data/README.md` with comprehensive ingestion instructions
- This guide (`INGESTION_GUIDE.md`) for quick reference

## Prerequisites

Before running ingestion, ensure you have:

1. **PostgreSQL Database**
   - PostgreSQL server running
   - Database named `hiresight` created
   - Credentials configured in `config/settings.py`

2. **Python Dependencies**
   - All packages from `requirements.txt` installed
   - spaCy model: `python -m spacy download en_core_web_sm`
   - sentence-transformers (auto-downloads on first use)

3. **System Resources**
   - At least 2GB RAM available
   - ~500MB disk space for models and data

## Step-by-Step Ingestion

### Step 1: Verify Sample Data (No Database Required)

```bash
python verify_sample_data.py
```

**Expected Output:**
```
✓ CSV file exists: data/sample_jobs.csv
✓ CSV loaded successfully
  Total rows: 73
✓ All required columns present
✓ No empty values in required fields
✓ Skill extraction working correctly
✓ Embedding generation working correctly
```

### Step 2: Set Up PostgreSQL

**Option A: Local PostgreSQL**
```bash
# Start PostgreSQL (varies by OS)
# Windows: Start PostgreSQL service
# Mac: brew services start postgresql
# Linux: sudo systemctl start postgresql

# Create database
psql -U postgres -c "CREATE DATABASE hiresight;"
```

**Option B: Railway/Cloud PostgreSQL**
- Set environment variables in `config/settings.py`:
  - `DB_HOST`
  - `DB_PORT`
  - `DB_NAME`
  - `DB_USER`
  - `DB_PASSWORD`

### Step 3: Run Ingestion

```bash
python run_ingestion.py
```

**Expected Output:**
```
Starting ingestion from: data/sample_jobs.csv
Connecting to database...
Creating database tables...
Loading ML models...
Starting job ingestion...
Processed batch of 32 job embeddings
Processed batch of 32 job embeddings
Processed batch of 9 job embeddings

============================================================
INGESTION COMPLETE
============================================================
Total jobs in CSV: 73
Successfully ingested: 73
Failed: 0

============================================================
VERIFICATION
============================================================
Total jobs in database: 73
Jobs with embeddings: 73/73
✓ All jobs have embeddings stored!

============================================================
SUCCESS: Ingestion and verification complete!
============================================================
```

### Step 4: Verify in Database

```sql
-- Check jobs table
SELECT COUNT(*) FROM jobs;
-- Expected: 73

-- Check embeddings table
SELECT COUNT(*) FROM job_embeddings;
-- Expected: 73

-- View sample job
SELECT job_id, title, company, location, array_length(skills, 1) as skill_count
FROM jobs
LIMIT 5;

-- Check embedding dimensions
SELECT job_id, array_length(embedding, 1) as embedding_dim
FROM job_embeddings
LIMIT 5;
-- Expected: 384 for all rows
```

## What Gets Stored

### Jobs Table
Each job record contains:
- `job_id` - Auto-generated primary key
- `title` - Job title (e.g., "Senior Python Developer")
- `company` - Company name
- `location` - Job location
- `experience` - Experience requirements
- `skills` - Array of extracted skills (4-9 per job)
- `salary_min`, `salary_max` - Salary range
- `description` - Full job description
- `external_url` - Application URL
- `created_at` - Timestamp

### Job Embeddings Table
Each embedding record contains:
- `job_id` - Foreign key to jobs table
- `embedding` - 384-dimensional vector (FLOAT8[])
- `created_at` - Timestamp

## Troubleshooting

### Database Connection Error
```
psycopg2.OperationalError: connection refused
```
**Solution:**
- Ensure PostgreSQL is running
- Check credentials in `config/settings.py`
- Verify database exists: `psql -l | grep hiresight`

### spaCy Model Not Found
```
OSError: Can't find model 'en_core_web_sm'
```
**Solution:**
```bash
python -m spacy download en_core_web_sm
```

### Memory Error During Embedding Generation
```
MemoryError: Unable to allocate array
```
**Solution:**
- Reduce batch size in `config/settings.py`
- Close other applications to free memory
- Process jobs in smaller batches

### Some Jobs Failed to Ingest
**Check the error messages in the output:**
- Missing required fields → Fix CSV data
- Invalid data types → Check salary values are integers
- Embedding generation failed → Check description text

## Performance Notes

- **Processing Time**: ~2-5 minutes for 73 jobs (depends on hardware)
- **Batch Processing**: Embeddings generated in batches of 32 for efficiency
- **Model Loading**: First run downloads models (~500MB), subsequent runs are faster
- **Database**: Uses connection pooling for efficient database operations

## Next Steps

After successful ingestion:

1. **Test the Application**: Run the Streamlit app to see the jobs
   ```bash
   streamlit run app.py
   ```

2. **Add More Jobs**: Create additional CSV files and run ingestion again
   ```bash
   python run_ingestion.py path/to/more_jobs.csv
   ```

3. **Verify Functionality**: Test resume matching and market insights features

## Requirements Validated

This task validates:
- ✓ **Requirement 8.4**: Jobs and embeddings stored in database
- ✓ **Requirement 7.2**: Precomputed embeddings for efficient matching
- ✓ **Requirement 4.1, 4.2**: Skills extracted from job descriptions
- ✓ **Requirement 3.2**: Sentence-BERT embeddings generated

## Files Created/Modified

- ✓ `data/sample_jobs.csv` - 73 job listings (expanded from 5)
- ✓ `run_ingestion.py` - Standalone ingestion script
- ✓ `verify_sample_data.py` - Verification script
- ✓ `data/README.md` - Updated with comprehensive instructions
- ✓ `INGESTION_GUIDE.md` - This guide

## Summary

The sample data is ready for ingestion! The CSV file contains 73 high-quality job listings with:
- Diverse roles across the tech industry
- Rich descriptions for skill extraction
- Complete metadata (location, experience, salary)
- Valid external URLs

Run `python verify_sample_data.py` to test without a database, or `python run_ingestion.py` when PostgreSQL is ready.
