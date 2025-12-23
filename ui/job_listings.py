"""
Job listings UI page for HireSight platform.
Displays all jobs with filtering and external application links.
"""

import streamlit as st
from typing import List, Dict, Any, Optional
from db.database import DatabaseManager


def render_job_listings_page(db_manager: DatabaseManager):
    """
    Render job listings page with filters and job cards.
    
    Displays all jobs in card format with:
    - Job title, company, location, experience
    - Extracted skills
    - Salary information (or estimated range if missing)
    - External apply button
    
    Includes filters for:
    - Location
    - Experience level
    - Skills
    
    Args:
        db_manager: DatabaseManager instance for retrieving jobs
    """
    st.title("🔍 Job Listings")
    st.markdown("Browse available job opportunities and find your perfect match")
    
    # Fetch all jobs with caching
    jobs = _get_cached_jobs(db_manager)
    
    if not jobs:
        st.info("No job listings available. Please check back later.")
        return
    
    # Extract unique values for filters
    all_locations = sorted(set(job['location'] for job in jobs if job.get('location')))
    all_experience_levels = sorted(set(job['experience'] for job in jobs if job.get('experience')))
    all_skills = _extract_all_skills(jobs)
    
    # Sidebar filters
    st.sidebar.header("Filters")
    
    # Job Type filter (Jobs vs Internships)
    job_type_filter = st.sidebar.radio(
        "Job Type",
        options=["All", "Jobs", "Internships"],
        index=0
    )
    
    # Location filter
    selected_locations = st.sidebar.multiselect(
        "Location",
        options=all_locations,
        default=[]
    )
    
    # Experience filter
    selected_experience = st.sidebar.multiselect(
        "Experience Level",
        options=all_experience_levels,
        default=[]
    )
    
    # Skills filter
    selected_skills = st.sidebar.multiselect(
        "Skills",
        options=all_skills,
        default=[]
    )
    
    # Apply filters
    filtered_jobs = _apply_filters(
        jobs,
        selected_locations,
        selected_experience,
        selected_skills,
        job_type_filter
    )
    
    # Display job count
    st.markdown(f"**Showing {len(filtered_jobs)} of {len(jobs)} jobs**")
    
    # Display jobs in card format
    if filtered_jobs:
        for job in filtered_jobs:
            _render_job_card(job)
    else:
        st.warning("No jobs match your filter criteria. Try adjusting your filters.")


@st.cache_data(ttl=300)  # Cache for 5 minutes
def _get_cached_jobs(_db_manager: DatabaseManager) -> List[Dict[str, Any]]:
    """
    Fetch and cache all jobs from database.
    
    Args:
        _db_manager: DatabaseManager instance (underscore to avoid hashing issues)
    
    Returns:
        List of job dictionaries
    """
    return _db_manager.get_all_jobs()


def _extract_all_skills(jobs: List[Dict[str, Any]]) -> List[str]:
    """
    Extract all unique skills from job listings.
    
    Args:
        jobs: List of job dictionaries
    
    Returns:
        Sorted list of unique skills
    """
    skills_set = set()
    for job in jobs:
        if job.get('skills'):
            skills_set.update(job['skills'])
    return sorted(skills_set)


def _apply_filters(
    jobs: List[Dict[str, Any]],
    locations: List[str],
    experience_levels: List[str],
    skills: List[str],
    job_type: str = "All"
) -> List[Dict[str, Any]]:
    """
    Apply filters to job listings.
    
    Args:
        jobs: List of all jobs
        locations: Selected locations to filter by
        experience_levels: Selected experience levels to filter by
        skills: Selected skills to filter by
        job_type: Filter by job type ("All", "Jobs", or "Internships")
    
    Returns:
        Filtered list of jobs
    """
    filtered = jobs
    
    # Filter by job type
    if job_type == "Jobs":
        filtered = [job for job in filtered if job.get('job_type', 'job') == 'job']
    elif job_type == "Internships":
        filtered = [job for job in filtered if job.get('job_type', 'job') == 'internship']
    
    # Filter by location
    if locations:
        filtered = [job for job in filtered if job.get('location') in locations]
    
    # Filter by experience
    if experience_levels:
        filtered = [job for job in filtered if job.get('experience') in experience_levels]
    
    # Filter by skills (job must have at least one of the selected skills)
    if skills:
        filtered = [
            job for job in filtered
            if job.get('skills') and any(skill in job['skills'] for skill in skills)
        ]
    
    return filtered


def _render_job_card(job: Dict[str, Any]):
    """
    Render a single job as a card with all details.
    
    Displays:
    - Job title, company, location, experience
    - Skills as badges
    - Salary information (or estimated range)
    - External apply button
    
    Args:
        job: Job dictionary containing all job data
    """
    with st.container():
        # Create a card-like appearance with border
        st.markdown("---")
        
        # Job title and company
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.markdown(f"### {job.get('title', 'N/A')}")
            st.markdown(f"**{job.get('company', 'N/A')}**")
        
        with col2:
            # Apply button
            if job.get('external_url'):
                st.link_button(
                    "Apply for Job",
                    job['external_url'],
                    use_container_width=True
                )
            else:
                st.button(
                    "Application link unavailable",
                    disabled=True,
                    use_container_width=True
                )
        
        # Location and experience
        info_cols = st.columns(2)
        with info_cols[0]:
            st.markdown(f"📍 **Location:** {job.get('location', 'Not specified')}")
        with info_cols[1]:
            st.markdown(f"💼 **Experience:** {job.get('experience', 'Not specified')}")
        
        # Salary information
        salary_text = _format_salary(job.get('salary_min'), job.get('salary_max'))
        st.markdown(f"💰 **Salary:** {salary_text}")
        
        # Skills
        if job.get('skills'):
            st.markdown("**Skills:**")
            # Display skills as colored badges
            skills_html = " ".join([
                f'<span style="background-color: #e3f2fd; color: #1976d2; '
                f'padding: 4px 12px; border-radius: 12px; margin: 2px; '
                f'display: inline-block; font-size: 14px;">{skill}</span>'
                for skill in job['skills']
            ])
            st.markdown(skills_html, unsafe_allow_html=True)
        else:
            st.markdown("**Skills:** Not specified")
        
        # Job description preview (if available)
        if job.get('description'):
            with st.expander("View Job Description"):
                st.text(job['description'])


def _format_salary(salary_min: Optional[int], salary_max: Optional[int]) -> str:
    """
    Format salary information for display.
    
    If salary data is missing, displays an estimated range.
    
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
        # Estimated range when no salary data is available
        return "Estimated: $60,000 - $120,000 (Contact employer for details)"
