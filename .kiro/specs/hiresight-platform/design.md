# Design Document

## Overview

HireSight is a lean, analytics-driven job market intelligence platform that helps job seekers evaluate their fit for roles before applying. The system uses NLP techniques (spaCy for skill extraction, Sentence-BERT for semantic embeddings) to compute resume-job match scores and identify skill gaps. Built with Streamlit for the frontend and PostgreSQL for data persistence, the platform focuses on decision support rather than application management.

The architecture follows a data science-first approach with three main workflows:
1. **Job Ingestion**: Load job listings, extract skills, compute embeddings, store in database
2. **Resume Matching**: Upload resume, compute embedding, calculate similarity with selected job, extract matched/missing skills
3. **Market Insights**: Aggregate skill demand and salary trends across all jobs

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Streamlit Frontend                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │ Job Listings │  │Resume Match  │  │Market Insights│     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                      ML/Processing Layer                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │Skill Extract │  │  Embeddings  │  │   Matcher    │     │
│  │   (spaCy)    │  │(Sentence-BERT)│  │  (Cosine)    │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    PostgreSQL Database                       │
│         ┌──────────┐         ┌──────────────┐              │
│         │   jobs   │────────▶│job_embeddings│              │
│         └──────────┘         └──────────────┘              │
└─────────────────────────────────────────────────────────────┘
```

### Component Responsibilities

**Frontend (Streamlit)**
- Multi-page app with three tabs: Job Listings, Resume Match, Market Insights
- Session state management for resume caching
- File upload handling (PDF/text)
- Visualization rendering (Plotly/Matplotlib)
- External URL redirection

**ML/Processing Layer**
- Skill extraction using spaCy NER and pattern matching
- Semantic embedding generation using Sentence-BERT
- Cosine similarity computation for resume-job matching
- Model caching to avoid reloading

**Data Layer**
- PostgreSQL for persistent storage
- Job metadata and embeddings
- Query optimization and caching

## Components and Interfaces

### 1. Skill Extractor (`ml/skill_extractor.py`)

**Purpose**: Extract technical and professional skills from text using spaCy

**Interface**:
```python
class SkillExtractor:
    def __init__(self, model_name: str = "en_core_web_sm"):
        """Load spaCy model once"""
        
    def extract_skills(self, text: str) -> List[str]:
        """
        Extract skills from text using NER and pattern matching
        
        Args:
            text: Job description or resume text
            
        Returns:
            List of extracted skill strings
        """
```

**Implementation Details**:
- Use spaCy's NER to identify technical terms
- Maintain a skill taxonomy/dictionary for common tech skills
- Apply pattern matching for skill phrases (e.g., "Python", "machine learning", "project management")
- Normalize skill names (lowercase, remove duplicates)
- Cache the spaCy model using Streamlit's `@st.cache_resource`

### 2. Embeddings Generator (`ml/embeddings.py`)

**Purpose**: Generate semantic vector representations using Sentence-BERT

**Interface**:
```python
class EmbeddingGenerator:
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """Load Sentence-BERT model once"""
        
    def generate_embedding(self, text: str) -> np.ndarray:
        """
        Generate embedding vector for text
        
        Args:
            text: Job description or resume text
            
        Returns:
            384-dimensional embedding vector (for all-MiniLM-L6-v2)
        """
        
    def generate_batch_embeddings(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings for multiple texts efficiently"""
```

**Implementation Details**:
- Use `sentence-transformers` library with "all-MiniLM-L6-v2" model (fast, good quality)
- Cache model using `@st.cache_resource`
- Preprocess text: lowercase, remove special characters
- Return numpy arrays for efficient storage and computation

### 3. Resume-Job Matcher (`ml/matcher.py`)

**Purpose**: Compute similarity scores and identify matched/missing skills

**Interface**:
```python
class ResumeJobMatcher:
    def __init__(self, skill_extractor: SkillExtractor, 
                 embedding_generator: EmbeddingGenerator):
        """Initialize with skill extractor and embedding generator"""
        
    def compute_match_score(self, resume_embedding: np.ndarray, 
                           job_embedding: np.ndarray) -> float:
        """
        Compute cosine similarity between resume and job embeddings
        
        Returns:
            Match score between 0 and 1
        """
        
    def identify_skill_gaps(self, resume_text: str, 
                           job_skills: List[str]) -> Dict[str, List[str]]:
        """
        Identify matched and missing skills
        
        Returns:
            {
                "matched_skills": [...],
                "missing_skills": [...]
            }
        """
```

**Implementation Details**:
- Use `sklearn.metrics.pairwise.cosine_similarity` for score computation
- Normalize embeddings before computing similarity
- For skill gaps: extract resume skills, compare with job skills using set operations
- Apply fuzzy matching for skill comparison (e.g., "Python" matches "python programming")

### 4. Database Manager (`db/database.py`)

**Purpose**: Handle all database operations with PostgreSQL

**Interface**:
```python
class DatabaseManager:
    def __init__(self, connection_string: str):
        """Initialize database connection"""
        
    def create_tables(self):
        """Create jobs and job_embeddings tables if not exist"""
        
    def insert_job(self, job_data: Dict) -> int:
        """Insert job and return job_id"""
        
    def insert_job_embedding(self, job_id: int, embedding: np.ndarray):
        """Store precomputed embedding for job"""
        
    def get_all_jobs(self) -> List[Dict]:
        """Retrieve all jobs with metadata"""
        
    def get_job_by_id(self, job_id: int) -> Dict:
        """Retrieve specific job with embedding"""
        
    def get_all_skills(self) -> List[str]:
        """Get all unique skills across jobs for market insights"""
```

**Schema**:
```sql
CREATE TABLE jobs (
    job_id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    company VARCHAR(255) NOT NULL,
    location VARCHAR(255),
    experience VARCHAR(100),
    skills TEXT[],  -- Array of skill strings
    salary_min INTEGER,
    salary_max INTEGER,
    description TEXT,
    external_url TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE job_embeddings (
    job_id INTEGER PRIMARY KEY REFERENCES jobs(job_id),
    embedding FLOAT8[],  -- 384-dimensional vector
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_jobs_title ON jobs(title);
CREATE INDEX idx_jobs_company ON jobs(company);
```

### 5. Job Ingestion (`data/ingest_jobs.py`)

**Purpose**: Load job data, extract skills, compute embeddings, store in database

**Interface**:
```python
def ingest_jobs_from_csv(csv_path: str, db_manager: DatabaseManager,
                         skill_extractor: SkillExtractor,
                         embedding_generator: EmbeddingGenerator):
    """
    Load jobs from CSV, process, and store in database
    
    CSV columns: title, company, location, experience, description, 
                 salary_min, salary_max, external_url
    """
```

**Implementation Details**:
- Read CSV using pandas
- For each job:
  - Extract skills from description
  - Generate embedding from description
  - Insert into jobs table
  - Insert embedding into job_embeddings table
- Use batch processing for embeddings (more efficient)
- Handle missing salary data gracefully

### 6. Streamlit UI Components

#### Job Listings Page (`ui/job_listings.py`)

**Purpose**: Display all jobs with filtering and selection

**Interface**:
```python
def render_job_listings_page(db_manager: DatabaseManager):
    """Render job listings with filters and selection"""
```

**Features**:
- Display jobs in cards or table format
- Show: title, company, location, experience, skills, salary
- Filter by: location, experience level, skills
- Click to view full job details
- "Apply on Company Site" button opens external URL

#### Resume Match Page (`ui/resume_match.py`)

**Purpose**: Upload resume, select job, show match results

**Interface**:
```python
def render_resume_match_page(db_manager: DatabaseManager,
                             matcher: ResumeJobMatcher,
                             embedding_generator: EmbeddingGenerator):
    """Render resume upload and matching interface"""
```

**Features**:
- Job selection dropdown
- Resume file uploader (PDF/text)
- Parse resume using PyPDF2 or pdfplumber
- Display match score with visual indicator (progress bar, gauge)
- Show matched skills (green badges)
- Show missing skills (red badges)
- Cache resume in `st.session_state` for reuse

#### Market Insights Page (`ui/insights.py`)

**Purpose**: Display skill demand and salary trends

**Interface**:
```python
def render_insights_page(db_manager: DatabaseManager):
    """Render market insights visualizations"""
```

**Features**:
- Bar chart: Top 10-15 in-demand skills by frequency
- Salary visualization: Average salary by experience level or top skills
- Use Plotly for interactive charts
- Cache aggregated data using `@st.cache_data`

## Data Models

### Job Model
```python
@dataclass
class Job:
    job_id: int
    title: str
    company: str
    location: str
    experience: str
    skills: List[str]
    salary_min: Optional[int]
    salary_max: Optional[int]
    description: str
    external_url: str
    created_at: datetime
```

### Job Embedding Model
```python
@dataclass
class JobEmbedding:
    job_id: int
    embedding: np.ndarray  # Shape: (384,)
    created_at: datetime
```

### Match Result Model
```python
@dataclass
class MatchResult:
    job_id: int
    match_score: float  # 0.0 to 1.0
    matched_skills: List[str]
    missing_skills: List[str]
```

### Resume Session Data
```python
# Stored in st.session_state
{
    "resume_text": str,
    "resume_embedding": np.ndarray,
    "resume_skills": List[str]
}
```


## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Job display completeness
*For any* job listing displayed, the rendered output should contain the job title, company name, location, and experience requirements.
**Validates: Requirements 1.2**

### Property 2: Skills display presence
*For any* job listing with extracted skills, the displayed output should include those skills.
**Validates: Requirements 1.3**

### Property 3: Salary display logic
*For any* job listing, if salary information exists it should be displayed, otherwise an estimated salary range should be shown.
**Validates: Requirements 1.4**

### Property 4: Resume parsing completeness
*For any* valid resume file (PDF or text), parsing should successfully extract text content without data loss.
**Validates: Requirements 2.2**

### Property 5: Session resume caching
*For any* resume uploaded within a session, the resume data should be retrievable from session state.
**Validates: Requirements 2.3**

### Property 6: Resume replacement behavior
*For any* two resumes uploaded sequentially in the same session, the second resume should completely replace the first in session state.
**Validates: Requirements 2.4**

### Property 7: Cosine similarity computation
*For any* resume embedding and job embedding, the match score should be computed using cosine similarity and return a value between 0 and 1.
**Validates: Requirements 3.1**

### Property 8: Embedding dimensionality
*For any* text processed by Sentence-BERT, the generated embedding should have the correct dimensionality (384 for all-MiniLM-L6-v2).
**Validates: Requirements 3.2**

### Property 9: Match score normalization
*For any* computed match score, the displayed value should be normalized to a range of 0-1 or 0-100%.
**Validates: Requirements 3.3**

### Property 10: Job embedding precomputation
*For any* job stored in the database, a corresponding precomputed embedding should exist in the job_embeddings table.
**Validates: Requirements 3.4**

### Property 11: Resume embedding caching
*For any* resume, computing the embedding multiple times within the same session should return the identical cached embedding without recomputation.
**Validates: Requirements 3.5**

### Property 12: Resume skill extraction
*For any* resume text containing identifiable skills, the skill extractor should return a non-empty list of extracted skills.
**Validates: Requirements 4.1**

### Property 13: Job skill extraction
*For any* job description containing skill requirements, the skill extractor should return a non-empty list of extracted skills.
**Validates: Requirements 4.2**

### Property 14: Matched skills intersection
*For any* resume and job description, the matched skills should be exactly the intersection of resume skills and job skills.
**Validates: Requirements 4.3**

### Property 15: Missing skills difference
*For any* resume and job description, the missing skills should be exactly the job skills that are not present in the resume skills.
**Validates: Requirements 4.4**

### Property 16: Skill type diversity
*For any* text containing both technical skills (e.g., "Python", "SQL") and professional competencies (e.g., "leadership", "communication"), the skill extractor should identify both types.
**Validates: Requirements 4.5**

### Property 17: Apply button presence
*For any* job listing view, an external apply button or link should be present in the rendered output.
**Validates: Requirements 5.1**

### Property 18: URL preservation
*For any* job with an external URL, the URL used for redirection should be identical to the stored URL without modification.
**Validates: Requirements 5.3**

### Property 19: Skill frequency aggregation
*For any* set of job listings with skills, the aggregated skill frequency count should equal the sum of occurrences of each skill across all jobs.
**Validates: Requirements 6.2**

### Property 20: Skill ranking order
*For any* skill frequency data, the displayed ranking should be in descending order by frequency or demand metric.
**Validates: Requirements 6.4**

### Property 21: Model loading singleton
*For any* ML model (spaCy, Sentence-BERT), the model should be loaded exactly once during application startup and reused for all subsequent operations.
**Validates: Requirements 7.1**

### Property 22: Embedding storage completeness
*For any* job ingested into the database, a corresponding embedding should be computed and stored in the job_embeddings table.
**Validates: Requirements 7.2**

### Property 23: Query result caching
*For any* database query executed multiple times with identical parameters within a session, subsequent queries should return cached results.
**Validates: Requirements 7.3**

### Property 24: Resume embedding reuse
*For any* resume, computing match scores against multiple jobs within the same session should reuse the same resume embedding.
**Validates: Requirements 7.4**

### Property 25: Session state persistence
*For any* session data stored in Streamlit session state, navigating between pages should preserve the data without loss.
**Validates: Requirements 7.5**

### Property 26: Job ingestion completeness
*For any* job description ingested, both the job metadata and its embedding should be successfully stored in the database.
**Validates: Requirements 8.4**

### Property 27: Job-embedding retrieval consistency
*For any* job query, the retrieved data should include both job metadata and the corresponding precomputed embedding.
**Validates: Requirements 8.5**

### Property 28: UI interaction feedback
*For any* user action (button click, file upload, page navigation), the interface should provide immediate visual feedback.
**Validates: Requirements 9.5**

## Error Handling

### Resume Upload Errors
- **Invalid file format**: Display user-friendly error message, prompt for PDF or text file
- **Corrupted PDF**: Catch parsing exceptions, inform user, allow re-upload
- **Empty resume**: Validate that extracted text is non-empty, reject if empty
- **File size limits**: Enforce reasonable file size limit (e.g., 5MB), reject oversized files

### Database Errors
- **Connection failures**: Retry with exponential backoff, display error message if persistent
- **Query failures**: Log error, return empty results with error notification
- **Transaction failures**: Rollback transaction, log error, notify user

### ML Model Errors
- **Model loading failures**: Fail fast at startup, display clear error message with troubleshooting steps
- **Embedding generation errors**: Catch exceptions, log error, return default/zero embedding with warning
- **Skill extraction errors**: Return empty skill list with warning, allow process to continue

### External URL Errors
- **Missing URL**: Disable apply button, show "Application link unavailable" message
- **Invalid URL format**: Validate URL format, log warning, disable apply button if invalid

### Session State Errors
- **Session expiration**: Detect expired session, prompt user to re-upload resume
- **State corruption**: Clear corrupted state, reset to initial state, notify user

## Testing Strategy

### Unit Testing Approach

Unit tests will verify specific examples, edge cases, and component integration:

**Skill Extraction Tests**:
- Test extraction from sample resumes with known skills
- Test handling of empty text
- Test handling of text with no identifiable skills
- Test skill normalization (case, duplicates)

**Embedding Generation Tests**:
- Test embedding shape and dimensionality
- Test batch embedding generation
- Test handling of empty text
- Test embedding consistency (same input → same output)

**Matching Tests**:
- Test cosine similarity computation with known vectors
- Test score normalization
- Test matched/missing skill identification with sample data

**Database Tests**:
- Test job insertion and retrieval
- Test embedding storage and retrieval
- Test query caching behavior
- Test transaction rollback on errors

**UI Component Tests**:
- Test resume file upload handling
- Test job listing display with sample data
- Test match result rendering

### Property-Based Testing Approach

Property-based tests will verify universal properties across all inputs using the **Hypothesis** library for Python:

**Configuration**: Each property-based test will run a minimum of 100 iterations to ensure thorough coverage of the input space.

**Tagging**: Each property-based test will include a comment explicitly referencing the correctness property from this design document using the format: `# Feature: hiresight-platform, Property {number}: {property_text}`

**Test Coverage**:

1. **Property 7: Cosine similarity computation** - Generate random embeddings, verify score is between 0 and 1
2. **Property 8: Embedding dimensionality** - Generate random text, verify embedding shape
3. **Property 11: Resume embedding caching** - Generate random resume, verify caching behavior
4. **Property 14: Matched skills intersection** - Generate random skill sets, verify intersection logic
5. **Property 15: Missing skills difference** - Generate random skill sets, verify difference logic
6. **Property 19: Skill frequency aggregation** - Generate random job sets, verify aggregation correctness
7. **Property 20: Skill ranking order** - Generate random frequency data, verify sorting
8. **Property 21: Model loading singleton** - Verify model is loaded once across multiple calls
9. **Property 24: Resume embedding reuse** - Generate random resume and jobs, verify embedding reuse

Each correctness property will be implemented by a single property-based test that validates the property holds across randomly generated inputs.

### Integration Testing

- Test end-to-end workflow: job ingestion → storage → retrieval → matching
- Test resume upload → parsing → embedding → matching → display
- Test market insights aggregation from database to visualization

### Performance Testing

- Benchmark embedding generation time for typical resume/job lengths
- Measure database query response times
- Test UI responsiveness with large job datasets (1000+ jobs)
- Verify caching reduces computation time by >80%

## Deployment Architecture

### Development Environment
- Local PostgreSQL instance
- Python virtual environment with dependencies
- Streamlit development server (`streamlit run app.py`)

### Production Environment
- **Frontend**: Streamlit Cloud (free tier supports public apps)
- **Database**: Railway PostgreSQL (free tier: 500MB storage, 5GB transfer)
- **Configuration**: Environment variables for database connection string

### Deployment Steps
1. Set up PostgreSQL database on Railway
2. Run database schema creation script
3. Ingest initial job data using `data/ingest_jobs.py`
4. Deploy Streamlit app to Streamlit Cloud
5. Configure environment variables (database connection)
6. Test end-to-end functionality

### Monitoring and Maintenance
- Monitor database storage usage
- Track application errors via Streamlit logs
- Periodically refresh job data (weekly/monthly)
- Monitor model performance and update if needed

## Performance Optimization

### Caching Strategy

**Model Caching** (`@st.cache_resource`):
- spaCy model: Load once at startup
- Sentence-BERT model: Load once at startup
- Database connection pool: Maintain persistent connections

**Data Caching** (`@st.cache_data`):
- Job listings: Cache for 5 minutes
- Market insights aggregations: Cache for 10 minutes
- Job embeddings: Precomputed and stored in database

**Session State Caching**:
- Resume text: Store in `st.session_state["resume_text"]`
- Resume embedding: Store in `st.session_state["resume_embedding"]`
- Resume skills: Store in `st.session_state["resume_skills"]`

### Database Optimization

- **Indexes**: Create indexes on frequently queried columns (title, company)
- **Batch operations**: Use batch inserts for job ingestion
- **Connection pooling**: Reuse database connections
- **Query optimization**: Use SELECT only required columns, avoid SELECT *

### Embedding Optimization

- **Precomputation**: Compute all job embeddings during ingestion
- **Batch processing**: Generate embeddings in batches of 32-64 for efficiency
- **Model selection**: Use lightweight model (all-MiniLM-L6-v2) for speed
- **Caching**: Cache resume embeddings within session

## Future Enhancements (Out of Scope)

The following features are explicitly out of scope for the initial implementation but may be considered for future iterations:

- User authentication and profiles
- Resume storage across sessions
- Application tracking system
- Employer dashboards
- Real-time job scraping
- Advanced recommendation algorithms
- Multi-language support
- Mobile application
- API for third-party integrations

## Technology Stack Summary

| Component | Technology | Version |
|-----------|-----------|---------|
| Frontend | Streamlit | 1.28+ |
| Backend Language | Python | 3.9+ |
| Database | PostgreSQL | 14+ |
| NLP - Skill Extraction | spaCy | 3.6+ |
| NLP - Embeddings | Sentence-Transformers | 2.2+ |
| ML - Similarity | scikit-learn | 1.3+ |
| PDF Parsing | PyPDF2 / pdfplumber | Latest |
| Data Processing | pandas | 2.0+ |
| Visualization | Plotly | 5.17+ |
| Deployment - Frontend | Streamlit Cloud | - |
| Deployment - Database | Railway | - |

## Development Workflow

1. **Setup**: Install dependencies, configure database, download ML models
2. **Data Preparation**: Prepare sample job CSV, run ingestion script
3. **Component Development**: Build ML components (skill extractor, embeddings, matcher)
4. **Database Layer**: Implement database manager and schema
5. **UI Development**: Build Streamlit pages (job listings, resume match, insights)
6. **Integration**: Connect all components, test end-to-end workflow
7. **Testing**: Write unit tests and property-based tests
8. **Optimization**: Implement caching, optimize queries
9. **Deployment**: Deploy to Streamlit Cloud and Railway
10. **Validation**: Test production deployment, gather feedback
