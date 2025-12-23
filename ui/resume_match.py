"""
Resume match UI page for HireSight platform.
Allows users to upload resumes and compare them against job listings.
"""

import streamlit as st
import numpy as np
from typing import Dict, Any, Optional

from db.database import DatabaseManager, DatabaseError, DatabaseQueryError
from ml.matcher import ResumeJobMatcher, MatchingError
from ml.embeddings import EmbeddingGenerator, EmbeddingError
from utils.resume_parser import (
    parse_resume, 
    ResumeParsingError, 
    FileSizeError, 
    FileFormatError, 
    EmptyContentError
)
from ml.skill_extractor import SkillExtractionError


def render_resume_match_page(
    db_manager: DatabaseManager,
    matcher: ResumeJobMatcher,
    embedding_generator: EmbeddingGenerator
):
    """
    Render resume upload and matching interface.
    
    This page allows users to:
    1. Select a job from a dropdown
    2. Upload their resume (PDF or text)
    3. View match score with visual indicator
    4. See matched skills (green badges)
    5. See missing skills (red badges)
    6. Apply to the job via external link
    
    Resume data is cached in session state for reuse within the session.
    
    Args:
        db_manager: DatabaseManager instance for retrieving jobs
        matcher: ResumeJobMatcher instance for computing match scores
        embedding_generator: EmbeddingGenerator instance for computing embeddings
        
    Requirements: 2.1, 2.3, 2.4, 3.1, 3.3, 3.5, 4.3, 4.4
    """
    st.title("📄 Resume Match")
    st.markdown("Upload your resume and see how well you match with job requirements")
    
    # Initialize session state for resume caching
    _initialize_session_state()
    
    # Fetch all jobs for selection with error handling
    try:
        jobs = _get_cached_jobs(db_manager)
    except (DatabaseError, DatabaseQueryError) as e:
        st.error(
            "⚠️ **Failed to Load Jobs**\n\n"
            "Could not retrieve job listings from the database.\n\n"
            f"Error: {str(e)}"
        )
        return
    except Exception as e:
        st.error(
            "⚠️ **Unexpected Error**\n\n"
            f"An unexpected error occurred: {str(e)}"
        )
        return
    
    if not jobs:
        st.info("📭 No job listings available. Please check the Job Listings page.")
        return
    
    # Job selection dropdown
    st.subheader("Step 1: Select a Job")
    
    # Create job options for dropdown
    job_options = {
        f"{job['title']} at {job['company']} ({job['location']})": job['job_id']
        for job in jobs
    }
    
    selected_job_label = st.selectbox(
        "Choose a job to match against:",
        options=list(job_options.keys()),
        key="selected_job_label"
    )
    
    selected_job_id = job_options[selected_job_label]
    
    # Retrieve full job details with embedding
    try:
        selected_job = db_manager.get_job_by_id(selected_job_id)
    except (DatabaseError, DatabaseQueryError) as e:
        st.error(
            "⚠️ **Failed to Load Job Details**\n\n"
            f"Error: {str(e)}"
        )
        return
    except Exception as e:
        st.error(
            "⚠️ **Unexpected Error**\n\n"
            f"Could not retrieve job details: {str(e)}"
        )
        return
    
    if not selected_job:
        st.error("❌ Job not found. It may have been removed.")
        return
    
    # Display job details
    with st.expander("View Job Details", expanded=False):
        _display_job_details(selected_job)
    
    st.markdown("---")
    
    # Resume upload section
    st.subheader("Step 2: Upload Your Resume")
    
    uploaded_file = st.file_uploader(
        "Upload your resume (PDF or text file)",
        type=["pdf", "txt", "text"],
        help="Supported formats: PDF, TXT"
    )
    
    if uploaded_file is not None:
        # Check if this is a new file (different from cached)
        current_filename = uploaded_file.name
        cached_filename = st.session_state.get("resume_filename")
        
        # If new file uploaded, replace cached resume
        if current_filename != cached_filename:
            st.session_state["resume_filename"] = current_filename
            st.session_state["resume_text"] = None
            st.session_state["resume_embedding"] = None
            st.session_state["resume_skills"] = None
        
        # Parse resume if not already cached
        if st.session_state["resume_text"] is None:
            with st.spinner("Parsing resume..."):
                try:
                    # Read file content
                    file_content = uploaded_file.read()
                    
                    # Parse resume with validation
                    resume_text = parse_resume(file_content, uploaded_file.name)
                    
                    # Cache resume text in session state
                    st.session_state["resume_text"] = resume_text
                    
                    st.success(f"✅ Resume parsed successfully! ({len(resume_text):,} characters)")
                    
                except FileSizeError as e:
                    st.error(
                        f"📦 **File Too Large**\n\n{str(e)}\n\n"
                        "**Tip:** Try compressing your PDF or converting it to text format."
                    )
                    return
                    
                except FileFormatError as e:
                    st.error(
                        f"📄 **Invalid File Format**\n\n{str(e)}\n\n"
                        "**Supported formats:** PDF (.pdf), Text (.txt)"
                    )
                    return
                    
                except EmptyContentError as e:
                    st.error(
                        f"📭 **Empty or Unreadable Content**\n\n{str(e)}\n\n"
                        "**Possible causes:**\n"
                        "- PDF is image-based (scanned document)\n"
                        "- File is corrupted\n"
                        "- File contains no text\n\n"
                        "**Try:** Converting to a text-based PDF or .txt file"
                    )
                    return
                    
                except ResumeParsingError as e:
                    st.error(
                        f"❌ **Resume Parsing Error**\n\n{str(e)}\n\n"
                        "Please try a different file or format."
                    )
                    return
                    
                except Exception as e:
                    st.error(
                        f"❌ **Unexpected Error**\n\n"
                        f"An unexpected error occurred while parsing your resume.\n\n"
                        f"Error: {str(e)}\n\n"
                        "Please try again or contact support."
                    )
                    return
        else:
            st.success(f"✅ Using cached resume: {current_filename}")
        
        st.markdown("---")
        
        # Compute match if resume is available
        if st.session_state["resume_text"]:
            _compute_and_display_match(
                selected_job,
                st.session_state["resume_text"],
                matcher,
                embedding_generator
            )


def _initialize_session_state():
    """
    Initialize session state variables for resume caching.
    
    Requirements: 2.3 - Cache resume data within session
    """
    if "resume_text" not in st.session_state:
        st.session_state["resume_text"] = None
    if "resume_embedding" not in st.session_state:
        st.session_state["resume_embedding"] = None
    if "resume_skills" not in st.session_state:
        st.session_state["resume_skills"] = None
    if "resume_filename" not in st.session_state:
        st.session_state["resume_filename"] = None


@st.cache_data(ttl=300)
def _get_cached_jobs(_db_manager: DatabaseManager):
    """
    Fetch and cache all jobs from database.
    
    Args:
        _db_manager: DatabaseManager instance
    
    Returns:
        List of job dictionaries
    """
    return _db_manager.get_all_jobs()


def _display_job_details(job: Dict[str, Any]):
    """
    Display job details in an expandable section.
    
    Args:
        job: Job dictionary with all job data
    """
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"**Company:** {job.get('company', 'N/A')}")
        st.markdown(f"**Location:** {job.get('location', 'N/A')}")
    
    with col2:
        st.markdown(f"**Experience:** {job.get('experience', 'N/A')}")
        salary_text = _format_salary(job.get('salary_min'), job.get('salary_max'))
        st.markdown(f"**Salary:** {salary_text}")
    
    if job.get('skills'):
        st.markdown("**Required Skills:**")
        skills_html = " ".join([
            f'<span style="background-color: #e3f2fd; color: #1976d2; '
            f'padding: 4px 12px; border-radius: 12px; margin: 2px; '
            f'display: inline-block; font-size: 14px;">{skill}</span>'
            for skill in job['skills']
        ])
        st.markdown(skills_html, unsafe_allow_html=True)
    
    if job.get('description'):
        st.markdown("**Description:**")
        st.text(job['description'][:500] + "..." if len(job['description']) > 500 else job['description'])


def _format_salary(salary_min: Optional[int], salary_max: Optional[int]) -> str:
    """
    Format salary information for display.
    
    Args:
        salary_min: Minimum salary (optional)
        salary_max: Maximum salary (optional)
    
    Returns:
        Formatted salary string
    """
    if salary_min is not None and salary_max is not None:
        return f"${salary_min:,} - ${salary_max:,}"
    elif salary_min is not None:
        return f"${salary_min:,}+"
    elif salary_max is not None:
        return f"Up to ${salary_max:,}"
    else:
        return "Contact employer for details"


def _compute_and_display_match(
    job: Dict[str, Any],
    resume_text: str,
    matcher: ResumeJobMatcher,
    embedding_generator: EmbeddingGenerator
):
    """
    Compute match score and skill gaps, then display results.
    
    Args:
        job: Job dictionary with embedding
        resume_text: Parsed resume text
        matcher: ResumeJobMatcher instance
        embedding_generator: EmbeddingGenerator instance
        
    Requirements: 3.1, 3.3, 3.5, 4.3, 4.4
    """
    st.subheader("Step 3: Match Results")
    
    # Compute resume embedding if not cached
    if st.session_state["resume_embedding"] is None:
        with st.spinner("Computing resume embedding..."):
            resume_embedding = embedding_generator.generate_embedding(resume_text)
            st.session_state["resume_embedding"] = resume_embedding
    else:
        resume_embedding = st.session_state["resume_embedding"]
    
    # Get job embedding
    job_embedding = job.get('embedding')
    
    if job_embedding is None:
        st.error("Job embedding not found. Please contact support.")
        return
    
    # Compute match score
    with st.spinner("Computing match score..."):
        match_score = matcher.compute_match_score(resume_embedding, job_embedding)
    
    # Display match score with visual indicator
    st.markdown("### 🎯 Match Score")
    
    # Convert to percentage
    match_percentage = match_score * 100
    
    # Color-coded progress bar
    if match_percentage >= 75:
        color = "green"
        message = "Excellent match! You're a strong candidate for this role."
    elif match_percentage >= 50:
        color = "orange"
        message = "Good match! You meet many of the requirements."
    else:
        color = "red"
        message = "Moderate match. Consider developing additional skills."
    
    # Display progress bar
    st.progress(match_score)
    st.markdown(
        f'<h2 style="color: {color}; text-align: center;">{match_percentage:.1f}%</h2>',
        unsafe_allow_html=True
    )
    st.info(message)
    
    st.markdown("---")
    
    # Identify skill gaps
    job_skills = job.get('skills', [])
    
    if job_skills:
        with st.spinner("Analyzing skill gaps..."):
            skill_gaps = matcher.identify_skill_gaps(resume_text, job_skills)
        
        matched_skills = skill_gaps.get("matched_skills", [])
        missing_skills = skill_gaps.get("missing_skills", [])
        
        # Display matched skills
        st.markdown("### ✅ Matched Skills")
        if matched_skills:
            matched_html = " ".join([
                f'<span style="background-color: #c8e6c9; color: #2e7d32; '
                f'padding: 6px 14px; border-radius: 12px; margin: 4px; '
                f'display: inline-block; font-size: 15px; font-weight: 500;">{skill}</span>'
                for skill in matched_skills
            ])
            st.markdown(matched_html, unsafe_allow_html=True)
        else:
            st.warning("No matched skills found. Consider highlighting relevant skills in your resume.")
        
        st.markdown("")
        
        # Display missing skills
        st.markdown("### ❌ Missing Skills")
        if missing_skills:
            missing_html = " ".join([
                f'<span style="background-color: #ffcdd2; color: #c62828; '
                f'padding: 6px 14px; border-radius: 12px; margin: 4px; '
                f'display: inline-block; font-size: 15px; font-weight: 500;">{skill}</span>'
                for skill in missing_skills
            ])
            st.markdown(missing_html, unsafe_allow_html=True)
            st.info("💡 Tip: Consider developing these skills to improve your match score.")
        else:
            st.success("Great! You have all the required skills for this position.")
    else:
        st.info("No specific skills listed for this job.")
    
    st.markdown("---")
    
    # Apply button
    st.markdown("### 🚀 Ready to Apply?")
    
    if job.get('external_url'):
        st.link_button(
            "Apply for Job",
            job['external_url'],
            use_container_width=True,
            type="primary"
        )
        st.caption("You'll be redirected to the company's application page")
    else:
        st.button(
            "Application link unavailable",
            disabled=True,
            use_container_width=True
        )
