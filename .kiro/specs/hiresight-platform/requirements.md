# Requirements Document

## Introduction

HireSight is a lean job market intelligence and resume matching platform designed to help job seekers make informed decisions before applying to roles. The system analyzes job listings, extracts skill demand insights, and computes resume-job match scores using NLP techniques. This is an analytics-first, decision-support platform that redirects users to external job postings rather than handling applications internally.

## Glossary

- **HireSight System**: The complete job market intelligence and resume matching platform
- **Job Listing**: A record containing job title, company, location, experience requirements, skills, salary information, and external application URL
- **Resume**: A PDF or text document uploaded by a user containing their professional background and skills
- **Match Score**: A numerical similarity score between a resume and job description computed using NLP embeddings
- **Skill Extraction**: The process of identifying technical and professional skills from text using NLP
- **Job Embedding**: A vector representation of a job description computed using Sentence-BERT
- **Resume Embedding**: A vector representation of a resume computed using Sentence-BERT
- **Session**: A single user interaction period with the application where resume data is temporarily cached
- **External Apply URL**: The original job posting link on the company website or job board

## Requirements

### Requirement 1

**User Story:** As a job seeker, I want to browse job listings with detailed information, so that I can identify roles that interest me.

#### Acceptance Criteria

1. WHEN a user accesses the job listings page THEN the HireSight System SHALL display all available job listings
2. WHEN displaying a job listing THEN the HireSight System SHALL show job title, company name, location, and experience requirements
3. WHEN displaying a job listing THEN the HireSight System SHALL show extracted skills for that job
4. WHEN displaying a job listing THEN the HireSight System SHALL show salary information if available or display an estimated salary range
5. WHEN a user selects a job listing THEN the HireSight System SHALL allow the user to view full job details

### Requirement 2

**User Story:** As a job seeker, I want to upload my resume and compare it against a specific job, so that I can understand how well I match the role requirements.

#### Acceptance Criteria

1. WHEN a user selects a job listing THEN the HireSight System SHALL provide an interface to upload a resume in PDF or text format
2. WHEN a user uploads a resume THEN the HireSight System SHALL parse the resume content and extract text
3. WHEN a resume is uploaded THEN the HireSight System SHALL cache the resume data within the current session only
4. WHEN a user uploads a new resume for the same session THEN the HireSight System SHALL replace the previously cached resume
5. WHEN a session ends THEN the HireSight System SHALL discard all cached resume data

### Requirement 3

**User Story:** As a job seeker, I want to see a match score between my resume and a job description, so that I can evaluate my fit for the role.

#### Acceptance Criteria

1. WHEN a resume is compared against a job description THEN the HireSight System SHALL compute a similarity score using cosine similarity between resume and job embeddings
2. WHEN computing embeddings THEN the HireSight System SHALL use Sentence-BERT to generate semantic vector representations
3. WHEN displaying match results THEN the HireSight System SHALL show the match score as a percentage or normalized value
4. WHEN computing match scores THEN the HireSight System SHALL use precomputed job embeddings to optimize performance
5. WHEN a resume embedding is computed THEN the HireSight System SHALL cache the embedding within the session for reuse

### Requirement 4

**User Story:** As a job seeker, I want to see which of my skills match the job requirements and which skills I am missing, so that I can identify skill gaps.

#### Acceptance Criteria

1. WHEN a resume is analyzed THEN the HireSight System SHALL extract skills from the resume text using spaCy
2. WHEN a job description is analyzed THEN the HireSight System SHALL extract required skills from the job text using spaCy
3. WHEN displaying match results THEN the HireSight System SHALL show a list of matched skills present in both resume and job description
4. WHEN displaying match results THEN the HireSight System SHALL show a list of missing skills present in job description but absent from resume
5. WHEN extracting skills THEN the HireSight System SHALL identify both technical skills and professional competencies

### Requirement 5

**User Story:** As a job seeker, I want to apply to jobs on the original company website or job board, so that I can submit my application through the official channel.

#### Acceptance Criteria

1. WHEN viewing a job listing THEN the HireSight System SHALL display an external apply button or link
2. WHEN a user clicks the external apply button THEN the HireSight System SHALL open the original job posting URL in a new browser tab
3. WHEN redirecting to external URL THEN the HireSight System SHALL preserve the original job posting link without modification
4. THE HireSight System SHALL NOT handle job applications internally
5. THE HireSight System SHALL NOT store application status or tracking information

### Requirement 6

**User Story:** As a job seeker, I want to see market insights about in-demand skills, so that I can understand current job market trends.

#### Acceptance Criteria

1. WHEN a user accesses the market insights page THEN the HireSight System SHALL display the top in-demand skills across all job listings
2. WHEN computing skill demand THEN the HireSight System SHALL aggregate skill frequency across all stored job listings
3. WHEN displaying market insights THEN the HireSight System SHALL show at least one salary-related visualization
4. WHEN displaying skill demand THEN the HireSight System SHALL rank skills by frequency or demand metric
5. WHEN visualizing insights THEN the HireSight System SHALL use clear and professional charts using Plotly or Matplotlib

### Requirement 7

**User Story:** As a job seeker, I want the system to load quickly and respond efficiently, so that I can analyze multiple jobs without delays.

#### Acceptance Criteria

1. WHEN the HireSight System starts THEN the system SHALL load ML models once using caching mechanisms
2. WHEN job listings are stored THEN the HireSight System SHALL precompute and store job embeddings in the database
3. WHEN a user requests job listings THEN the HireSight System SHALL cache database query results to reduce repeated queries
4. WHEN computing resume match scores THEN the HireSight System SHALL reuse cached resume embeddings within the session
5. WHEN a user navigates between pages THEN the HireSight System SHALL maintain session state using Streamlit session management

### Requirement 8

**User Story:** As a system administrator, I want job data to be stored persistently with embeddings, so that the system can perform efficient similarity searches.

#### Acceptance Criteria

1. THE HireSight System SHALL use PostgreSQL as the persistent data store
2. WHEN storing job data THEN the HireSight System SHALL maintain a jobs table with job title, company, location, experience, skills, salary, and external URL
3. WHEN storing embeddings THEN the HireSight System SHALL maintain a job_embeddings table linked to job records
4. WHEN ingesting new jobs THEN the HireSight System SHALL compute and store embeddings for each job description
5. WHEN querying jobs THEN the HireSight System SHALL retrieve both job metadata and precomputed embeddings efficiently

### Requirement 9

**User Story:** As a user, I want to interact with a clean and professional interface, so that I can easily navigate and understand the platform.

#### Acceptance Criteria

1. THE HireSight System SHALL use Streamlit as the web application framework
2. WHEN a user accesses the application THEN the HireSight System SHALL display a multi-page interface with tabs for Job Listings, Resume Match, and Market Insights
3. WHEN displaying information THEN the HireSight System SHALL use a minimal and professional UI design
4. WHEN showing match results THEN the HireSight System SHALL present information in a clear and explainable format
5. WHEN a user interacts with the interface THEN the HireSight System SHALL provide immediate visual feedback for actions
