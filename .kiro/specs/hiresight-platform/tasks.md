# Implementation Plan

- [x] 1. Set up project structure and dependencies





  - Create directory structure: config/, data/, ml/, db/, ui/, utils/
  - Create requirements.txt with all dependencies (streamlit, pandas, scikit-learn, spacy, sentence-transformers, psycopg2, plotly, pypdf2)
  - Create config/settings.py for database connection and configuration
  - Initialize README.md with project overview
  - _Requirements: 9.1_

- [x] 2. Set up database schema and connection







  - Create db/database.py with DatabaseManager class
  - Implement create_tables() method to create jobs and job_embeddings tables with proper schema
  - Implement database connection handling with connection pooling
  - Add indexes on jobs table (title, company)
  - _Requirements: 8.1, 8.2, 8.3_

- [ ]* 2.1 Write property test for database operations
  - **Property 26: Job ingestion completeness**
  - **Validates: Requirements 8.4**

- [x] 3. Implement skill extraction module





  - Create ml/skill_extractor.py with SkillExtractor class
  - Implement extract_skills() method using spaCy NER and pattern matching
  - Create skill taxonomy/dictionary for common technical skills
  - Implement skill normalization (lowercase, deduplication)
  - Add model caching using @st.cache_resource
  - _Requirements: 4.1, 4.2, 4.5_

- [ ]* 3.1 Write property test for skill extraction
  - **Property 12: Resume skill extraction**
  - **Validates: Requirements 4.1**

- [ ]* 3.2 Write property test for skill type diversity
  - **Property 16: Skill type diversity**
  - **Validates: Requirements 4.5**

- [x] 4. Implement embedding generation module





  - Create ml/embeddings.py with EmbeddingGenerator class
  - Implement generate_embedding() using sentence-transformers (all-MiniLM-L6-v2)
  - Implement generate_batch_embeddings() for efficient batch processing
  - Add text preprocessing (lowercase, special character handling)
  - Add model caching using @st.cache_resource
  - _Requirements: 3.2_

- [ ]* 4.1 Write property test for embedding dimensionality
  - **Property 8: Embedding dimensionality**
  - **Validates: Requirements 3.2**

- [ ]* 4.2 Write property test for model loading singleton
  - **Property 21: Model loading singleton**
  - **Validates: Requirements 7.1**

- [x] 5. Implement resume-job matching module





  - Create ml/matcher.py with ResumeJobMatcher class
  - Implement compute_match_score() using cosine similarity
  - Implement identify_skill_gaps() for matched and missing skills
  - Add skill fuzzy matching logic
  - Normalize match scores to 0-1 range
  - _Requirements: 3.1, 3.3, 4.3, 4.4_

- [ ]* 5.1 Write property test for cosine similarity computation
  - **Property 7: Cosine similarity computation**
  - **Validates: Requirements 3.1**

- [ ]* 5.2 Write property test for matched skills intersection
  - **Property 14: Matched skills intersection**
  - **Validates: Requirements 4.3**

- [ ]* 5.3 Write property test for missing skills difference
  - **Property 15: Missing skills difference**
  - **Validates: Requirements 4.4**

- [x] 6. Implement database operations




  - Implement insert_job() method in DatabaseManager
  - Implement insert_job_embedding() method
  - Implement get_all_jobs() with caching
  - Implement get_job_by_id() with embedding retrieval
  - Implement get_all_skills() for market insights
  - Add error handling for database operations
  - _Requirements: 7.2, 8.4, 8.5_

- [ ]* 6.1 Write property test for job-embedding retrieval consistency
  - **Property 27: Job-embedding retrieval consistency**
  - **Validates: Requirements 8.5**

- [x] 7. Implement job ingestion pipeline





  - Create data/ingest_jobs.py with ingest_jobs_from_csv() function
  - Implement CSV reading using pandas
  - Integrate skill extraction for each job description
  - Implement batch embedding generation for all jobs
  - Store jobs and embeddings in database
  - Add error handling for missing data
  - _Requirements: 7.2, 8.4_

- [ ]* 7.1 Write property test for embedding storage completeness
  - **Property 22: Embedding storage completeness**
  - **Validates: Requirements 7.2**

- [x] 8. Create sample job data and ingest





  - Create sample CSV file with 50-100 job listings
  - Include columns: title, company, location, experience, description, salary_min, salary_max, external_url
  - Run ingestion script to populate database
  - Verify jobs and embeddings are stored correctly
  - _Requirements: 8.4_

- [x] 9. Implement job listings UI page





  - Create ui/job_listings.py with render_job_listings_page() function
  - Display all jobs in card or table format
  - Show job title, company, location, experience, skills, salary
  - Implement filters for location, experience, skills
  - Add "Apply on Company Site" button with external URL
  - Handle missing salary data gracefully
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 5.1, 5.2, 5.3_

- [ ]* 9.1 Write property test for job display completeness
  - **Property 1: Job display completeness**
  - **Validates: Requirements 1.2**

- [ ]* 9.2 Write property test for URL preservation
  - **Property 18: URL preservation**
  - **Validates: Requirements 5.3**

- [x] 10. Implement resume parsing utilities





  - Create utils/resume_parser.py with parse_resume() function
  - Implement PDF parsing using PyPDF2 or pdfplumber
  - Implement text file parsing
  - Add error handling for corrupted files
  - Validate extracted text is non-empty
  - _Requirements: 2.2_

- [ ]* 10.1 Write property test for resume parsing completeness
  - **Property 4: Resume parsing completeness**
  - **Validates: Requirements 2.2**

- [x] 11. Implement resume match UI page




  - Create ui/resume_match.py with render_resume_match_page() function
  - Add job selection dropdown
  - Add resume file uploader (PDF/text)
  - Implement resume parsing and text extraction
  - Store resume data in st.session_state (text, embedding, skills)
  - Display match score with visual indicator (progress bar)
  - Display matched skills with green badges
  - Display missing skills with red badges
  - Add "Apply on Company Site" button
  - _Requirements: 2.1, 2.3, 2.4, 3.1, 3.3, 3.5, 4.3, 4.4_

- [ ]* 11.1 Write property test for session resume caching
  - **Property 5: Session resume caching**
  - **Validates: Requirements 2.3**

- [ ]* 11.2 Write property test for resume replacement behavior
  - **Property 6: Resume replacement behavior**
  - **Validates: Requirements 2.4**

- [ ]* 11.3 Write property test for resume embedding caching
  - **Property 11: Resume embedding caching**
  - **Validates: Requirements 3.5**

- [ ]* 11.4 Write property test for resume embedding reuse
  - **Property 24: Resume embedding reuse**
  - **Validates: Requirements 7.4**

- [x] 12. Implement market insights UI page





  - Create ui/insights.py with render_insights_page() function
  - Implement skill demand aggregation from database
  - Create bar chart for top 10-15 in-demand skills using Plotly
  - Create salary visualization (average by experience or top skills)
  - Add data caching using @st.cache_data
  - _Requirements: 6.1, 6.2, 6.3, 6.4_

- [ ]* 12.1 Write property test for skill frequency aggregation
  - **Property 19: Skill frequency aggregation**
  - **Validates: Requirements 6.2**

- [ ]* 12.2 Write property test for skill ranking order
  - **Property 20: Skill ranking order**
  - **Validates: Requirements 6.4**

- [x] 13. Create main Streamlit application





  - Create app.py as entry point
  - Set up multi-page app with tabs: Job Listings, Resume Match, Market Insights
  - Initialize database connection
  - Load ML models with caching
  - Initialize session state
  - Wire up all UI pages
  - Add professional styling and layout
  - _Requirements: 9.1, 9.2_

- [ ]* 13.1 Write property test for session state persistence
  - **Property 25: Session state persistence**
  - **Validates: Requirements 7.5**

- [x] 14. Implement caching and performance optimizations





  - Add @st.cache_resource for ML models
  - Add @st.cache_data for database queries
  - Implement query result caching in DatabaseManager
  - Verify precomputed embeddings are used (not recomputed)
  - Test caching reduces computation time
  - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_

- [ ]* 14.1 Write property test for query result caching
  - **Property 23: Query result caching**
  - **Validates: Requirements 7.3**

- [x] 15. Add error handling and validation




  - Add resume upload validation (file format, size, empty content)
  - Add database error handling (connection failures, query failures)
  - Add ML model error handling (loading failures, embedding errors)
  - Add external URL validation
  - Add user-friendly error messages throughout UI
  - _Requirements: All_

- [x] 16. Create deployment configuration





  - Create .streamlit/config.toml for Streamlit settings
  - Document database setup steps for Railway
  - Create deployment guide in README
  - Add environment variable configuration
  - Test local deployment end-to-end
  - _Requirements: All_

- [x] 17. Write comprehensive README





  - Document problem statement and project objective
  - Explain architecture and component design
  - Document ML approach (skill extraction, embeddings, matching)
  - Include setup and installation instructions
  - Document deployment steps
  - List limitations and future scope
  - Add usage examples with screenshots
  - _Requirements: All_

- [x] 18. Final checkpoint - Ensure all tests pass





  - Run all unit tests and verify they pass
  - Run all property-based tests and verify they pass
  - Test end-to-end workflow manually
  - Verify all requirements are met
  - Ask the user if questions arise
