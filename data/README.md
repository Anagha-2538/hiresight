# Job Ingestion Pipeline

## Overview

The job ingestion pipeline (`ingest_jobs.py`) loads job data from CSV files, extracts skills, generates embeddings, and stores everything in the PostgreSQL database.

## Usage

### Command Line

```bash
python data/ingest_jobs.py <path_to_csv>
```

Example:
```bash
python data/ingest_jobs.py data/sample_jobs.csv
```

### Programmatic Usage

```python
from db.database import DatabaseManager
from ml.skill_extractor import SkillExtractor
from ml.embeddings import EmbeddingGenerator
from data.ingest_jobs import ingest_jobs_from_csv
from config.settings import settings

# Initialize components
db_manager = DatabaseManager()
db_manager.create_tables()

skill_extractor = SkillExtractor(settings.SPACY_MODEL)
embedding_generator = EmbeddingGenerator(settings.SENTENCE_TRANSFORMER_MODEL)

# Run ingestion
stats = ingest_jobs_from_csv(
    csv_path="path/to/jobs.csv",
    db_manager=db_manager,
    skill_extractor=skill_extractor,
    embedding_generator=embedding_generator,
    batch_size=32
)

print(f"Ingested {stats['successful']} jobs")
```

## CSV Format

The CSV file must contain the following columns:

### Required Columns
- `title`: Job title
- `company`: Company name
- `description`: Job description (used for skill extraction and embeddings)
- `external_url`: External application URL

### Optional Columns
- `location`: Job location
- `experience`: Experience requirements (e.g., "3-5 years")
- `salary_min`: Minimum salary (integer)
- `salary_max`: Maximum salary (integer)

### Example CSV

```csv
title,company,location,experience,description,salary_min,salary_max,external_url
Senior Python Developer,TechCorp,San Francisco,5+ years,"We are seeking...",120000,180000,https://example.com/job1
Frontend Engineer,WebSolutions,Remote,3-5 years,"Join our team...",90000,140000,https://example.com/job2
```

## Features

### Skill Extraction
- Automatically extracts technical and professional skills from job descriptions
- Uses spaCy NER and pattern matching
- Normalizes skill names (e.g., "nodejs" → "node.js")

### Batch Processing
- Processes embeddings in configurable batches (default: 32)
- More efficient than processing one at a time
- Shows progress bar for large datasets

### Error Handling
- Validates required fields
- Handles missing optional data gracefully
- Continues processing even if individual jobs fail
- Returns detailed statistics and error messages

### Database Storage
- Stores job metadata in `jobs` table
- Stores precomputed embeddings in `job_embeddings` table
- Uses transactions for data integrity

## Output

The function returns a statistics dictionary:

```python
{
    "total_jobs": 100,      # Total jobs in CSV
    "successful": 98,       # Successfully ingested
    "failed": 2,            # Failed to ingest
    "errors": [             # List of error messages
        "Row 5: Missing title",
        "Row 23: Invalid description"
    ]
}
```

## Sample Data

A comprehensive sample CSV file is provided at `data/sample_jobs.csv` with **73 diverse job listings** covering:
- Various tech roles (Backend, Frontend, Full Stack, Data Science, ML, DevOps, etc.)
- Different experience levels (2-8+ years)
- Multiple locations (San Francisco, Remote, New York, Austin, Seattle, Boston, Chicago, Los Angeles)
- Salary ranges ($65,000 - $230,000)
- Rich skill sets (4-9 skills per job)

### Sample Data Statistics
- Total jobs: 73
- Unique companies: 72
- Average salary range: $107,260 - $159,589
- Skills extracted per job: 4-9 technical and professional skills

## Running Ingestion

### Quick Start

```bash
# Verify CSV file structure (no database required)
python verify_sample_data.py

# Run full ingestion (requires PostgreSQL)
python run_ingestion.py
```

### Detailed Steps

1. **Verify CSV**: Run `python verify_sample_data.py` to check:
   - CSV structure and data quality
   - Skill extraction functionality
   - Embedding generation
   
2. **Start PostgreSQL**: Ensure PostgreSQL is running and the `hiresight` database exists

3. **Run Ingestion**: Execute `python run_ingestion.py` which will:
   - Connect to database and create tables
   - Load ML models (spaCy, Sentence-BERT)
   - Process all 73 jobs with skill extraction and embeddings
   - Verify data was stored correctly
   
4. **Verify Results**: The script will display:
   - Ingestion statistics (successful/failed)
   - Sample job data
   - Embedding verification

## Testing

To test without a database connection:
```bash
python verify_sample_data.py
```

To test with mock database:
```bash
python test_ingestion_mock.py
```

## Requirements

Validates against:
- **Requirement 7.2**: Precomputes and stores job embeddings
- **Requirement 8.4**: Computes and stores embeddings for each job description
