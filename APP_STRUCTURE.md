# HireSight Application Structure

## Main Application (app.py)

The `app.py` file is the entry point for the HireSight platform. It orchestrates all components and provides the multi-page Streamlit interface.

### Key Components

#### 1. Initialization Functions

**`initialize_database()`**
- Creates and caches DatabaseManager instance
- Uses `@st.cache_resource` to ensure single connection pool
- Handles connection errors gracefully
- Requirements: 8.1

**`initialize_ml_models()`**
- Loads spaCy model for skill extraction
- Loads Sentence-BERT model for embeddings
- Creates ResumeJobMatcher instance
- Uses `@st.cache_resource` for one-time loading
- Requirements: 7.1

**`initialize_session_state()`**
- Sets up session state variables for resume caching
- Manages resume_text, resume_embedding, resume_skills, resume_filename
- Requirements: 2.3, 7.5

#### 2. UI Components

**`render_header()`**
- Displays branded application header
- Uses custom CSS for professional styling
- Gradient background with logo and tagline

**`render_sidebar()`**
- Navigation menu with page selection
- About section with feature descriptions
- Current resume indicator
- Clear resume functionality
- Footer with attribution

**`apply_custom_styling()`**
- Applies custom CSS for professional appearance
- Styles buttons, cards, metrics, progress bars
- Responsive design for mobile devices
- Hides Streamlit branding
- Requirements: 9.3

#### 3. Page Routing

The main function routes to three pages based on user selection:

1. **Job Listings** (`ui/job_listings.py`)
   - Browse all jobs with filters
   - View job details and skills
   - External application links
   - Requirements: 1.1, 1.2, 1.3, 1.4, 1.5

2. **Resume Match** (`ui/resume_match.py`)
   - Job selection dropdown
   - Resume upload (PDF/TXT)
   - Match score visualization
   - Matched/missing skills display
   - Requirements: 2.1, 2.2, 2.3, 2.4, 3.1, 3.3, 4.3, 4.4

3. **Market Insights** (`ui/insights.py`)
   - Top in-demand skills chart
   - Salary trends by experience
   - Market statistics
   - Requirements: 6.1, 6.2, 6.3, 6.4

### Caching Strategy

The application uses three types of caching:

1. **Resource Caching** (`@st.cache_resource`)
   - Database connection pool
   - ML models (spaCy, Sentence-BERT)
   - Loaded once per application instance
   - Shared across all user sessions

2. **Data Caching** (`@st.cache_data`)
   - Database query results (5-10 minute TTL)
   - Aggregated market insights
   - Reduces database load

3. **Session State**
   - Resume data (text, embedding, skills)
   - Persists within user session
   - Cleared on session end or manual clear

### Error Handling

The application implements comprehensive error handling:

- **Database Errors**: Connection failures, query errors
- **ML Model Errors**: Loading failures, embedding errors
- **File Upload Errors**: Invalid format, corrupted files
- **General Errors**: Caught and displayed with user-friendly messages

All errors are logged for debugging while showing clean messages to users.

### Performance Optimizations

1. **Model Loading**: One-time at startup (~30-60 seconds)
2. **Precomputed Embeddings**: Job embeddings stored in database
3. **Query Caching**: Repeated queries return cached results
4. **Session Caching**: Resume processed once per session
5. **Batch Processing**: Efficient embedding generation

### Configuration

Application behavior is controlled by `config/settings.py`:

```python
# Database
DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD

# ML Models
SPACY_MODEL = "en_core_web_sm"
SENTENCE_TRANSFORMER_MODEL = "all-MiniLM-L6-v2"
EMBEDDING_DIMENSION = 384

# Application
MAX_RESUME_SIZE_MB = 5
CACHE_TTL_MINUTES = 10
BATCH_SIZE = 32
```

### Streamlit Configuration

The `.streamlit/config.toml` file controls:
- Theme colors (primary: #1976d2)
- Server settings (port 8501)
- Browser behavior
- Performance options

### Running the Application

**Development Mode:**
```bash
streamlit run app.py
```

**Production Mode:**
```bash
streamlit run app.py --server.headless true
```

**With Startup Script:**
```bash
python run_app.py
```

The startup script (`run_app.py`) provides:
- Dependency checking
- spaCy model verification
- Database configuration display
- Automatic launch

### File Structure

```
app.py                      # Main application entry point
run_app.py                  # Startup script with checks
test_app_imports.py         # Import verification script

.streamlit/
  └── config.toml           # Streamlit configuration

config/
  └── settings.py           # Application settings

db/
  └── database.py           # Database operations

ml/
  ├── skill_extractor.py    # Skill extraction
  ├── embeddings.py         # Embedding generation
  └── matcher.py            # Resume-job matching

ui/
  ├── job_listings.py       # Job listings page
  ├── resume_match.py       # Resume match page
  └── insights.py           # Market insights page

utils/
  └── resume_parser.py      # Resume parsing utilities
```

### Dependencies

Core dependencies loaded by app.py:
- `streamlit` - Web framework
- `psycopg2` - PostgreSQL driver
- `spacy` - NLP and skill extraction
- `sentence-transformers` - Semantic embeddings
- `scikit-learn` - Similarity computation
- `plotly` - Interactive visualizations
- `PyPDF2` - PDF parsing

### Logging

The application uses Python's logging module:
- Level: INFO
- Format: timestamp, name, level, message
- Logs: Database operations, model loading, errors

### Session Lifecycle

1. **Application Start**
   - Load configuration
   - Initialize database connection
   - Load ML models (cached)
   - Apply custom styling

2. **User Session Start**
   - Initialize session state
   - Render header and sidebar
   - Display selected page

3. **User Interaction**
   - Upload resume → Parse → Cache in session
   - Select job → Retrieve from database (cached)
   - Compute match → Use cached embeddings
   - Navigate pages → Maintain session state

4. **Session End**
   - Clear session state
   - Resume data discarded
   - Database connections returned to pool

### Testing the Application

```bash
# Verify imports
python test_app_imports.py

# Run with checks
python run_app.py

# Direct launch
streamlit run app.py
```

### Troubleshooting

**"Failed to initialize database"**
- Check PostgreSQL is running
- Verify environment variables
- Check connection parameters in settings.py

**"Failed to load ML models"**
- Ensure spaCy model is downloaded
- Check internet connection for Sentence-BERT
- Verify sufficient RAM (2GB minimum)

**Slow performance**
- First load is slower (model loading)
- Subsequent loads are fast (caching)
- Check database query performance
- Monitor RAM usage

### Next Steps

After setting up the application:
1. Ingest job data: `python run_ingestion.py`
2. Test with sample resume
3. Explore all three pages
4. Review logs for any issues
5. Customize styling or configuration as needed

## Requirements Mapping

The app.py implementation satisfies:

- **Requirement 9.1**: Uses Streamlit as web framework
- **Requirement 9.2**: Multi-page interface with tabs
- **Requirement 9.3**: Professional UI design
- **Requirement 9.4**: Clear and explainable format
- **Requirement 9.5**: Immediate visual feedback
- **Requirement 7.1**: Model loading with caching
- **Requirement 7.5**: Session state management

## Design Document Alignment

The implementation follows the design document:
- Architecture: Three-layer structure (UI, ML, Data)
- Components: All interfaces implemented as specified
- Caching: Resource, data, and session caching
- Error Handling: Comprehensive error management
- Performance: Optimizations as designed
