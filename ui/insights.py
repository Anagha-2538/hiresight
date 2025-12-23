"""
Market insights UI page for HireSight platform.
Displays skill demand trends and salary visualizations.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from typing import Dict, List, Any, Tuple
from collections import Counter

from db.database import DatabaseManager


def render_insights_page(db_manager: DatabaseManager):
    """
    Render market insights page with skill demand and salary visualizations.
    
    Displays:
    1. Top 10-15 in-demand skills by frequency (bar chart)
    2. Salary visualization (average by experience level)
    
    Uses caching to optimize performance for repeated queries.
    
    Args:
        db_manager: DatabaseManager instance for retrieving job data
        
    Requirements: 6.1, 6.2, 6.3, 6.4
    """
    st.title("📊 Market Insights")
    st.markdown("Discover in-demand skills and salary trends in the job market")
    
    # Fetch all jobs with caching
    jobs = _get_cached_jobs(db_manager)
    
    if not jobs:
        st.info("No job data available for insights. Please check back later.")
        return
    
    st.markdown(f"**Analyzing {len(jobs)} job listings**")
    st.markdown("---")
    
    # Skill demand section
    st.subheader("🔥 Top In-Demand Skills")
    st.markdown("Skills most frequently requested across all job listings")
    
    skill_demand_data = _compute_skill_demand(jobs)
    
    if skill_demand_data:
        _render_skill_demand_chart(skill_demand_data)
    else:
        st.warning("No skill data available for visualization.")
    
    st.markdown("---")
    
    # Salary insights section
    st.subheader("💰 Salary Insights")
    st.markdown("Average salary ranges by experience level")
    
    salary_data = _compute_salary_by_experience(jobs)
    
    if salary_data:
        _render_salary_chart(salary_data)
    else:
        st.warning("No salary data available for visualization.")
    
    st.markdown("---")
    
    # Additional insights
    _render_additional_insights(jobs, skill_demand_data)


@st.cache_data(ttl=600)  # Cache for 10 minutes
def _get_cached_jobs(_db_manager: DatabaseManager) -> List[Dict[str, Any]]:
    """
    Fetch and cache all jobs from database.
    
    Args:
        _db_manager: DatabaseManager instance (underscore to avoid hashing issues)
    
    Returns:
        List of job dictionaries
    """
    return _db_manager.get_all_jobs()


def _compute_skill_demand(jobs: List[Dict[str, Any]]) -> List[Tuple[str, int]]:
    """
    Aggregate skill frequency across all job listings.
    
    Computes how many times each skill appears across all jobs,
    then ranks skills by frequency in descending order.
    
    Args:
        jobs: List of job dictionaries
    
    Returns:
        List of (skill, count) tuples sorted by count (descending)
        
    Requirements: 6.2, 6.4 - Aggregate skill frequency and rank by demand
    """
    skill_counter = Counter()
    
    for job in jobs:
        skills = job.get('skills')
        if skills:
            # Count each skill occurrence
            skill_counter.update(skills)
    
    # Sort by frequency (descending) and return top 15
    skill_demand = skill_counter.most_common(15)
    
    return skill_demand


def _compute_salary_by_experience(jobs: List[Dict[str, Any]]) -> Dict[str, Dict[str, float]]:
    """
    Compute average salary by experience level.
    
    Groups jobs by experience level and calculates average min/max salaries.
    
    Args:
        jobs: List of job dictionaries
    
    Returns:
        Dictionary mapping experience level to salary statistics:
        {
            "Entry Level": {"avg_min": 60000, "avg_max": 80000, "count": 10},
            ...
        }
    """
    experience_salaries = {}
    
    for job in jobs:
        experience = job.get('experience')
        salary_min = job.get('salary_min')
        salary_max = job.get('salary_max')
        
        # Skip if no experience level or no salary data
        if not experience or (salary_min is None and salary_max is None):
            continue
        
        if experience not in experience_salaries:
            experience_salaries[experience] = {
                'min_salaries': [],
                'max_salaries': [],
                'count': 0
            }
        
        if salary_min is not None:
            experience_salaries[experience]['min_salaries'].append(salary_min)
        if salary_max is not None:
            experience_salaries[experience]['max_salaries'].append(salary_max)
        
        experience_salaries[experience]['count'] += 1
    
    # Calculate averages
    salary_data = {}
    for experience, data in experience_salaries.items():
        avg_min = sum(data['min_salaries']) / len(data['min_salaries']) if data['min_salaries'] else 0
        avg_max = sum(data['max_salaries']) / len(data['max_salaries']) if data['max_salaries'] else 0
        
        salary_data[experience] = {
            'avg_min': avg_min,
            'avg_max': avg_max,
            'count': data['count']
        }
    
    return salary_data


def _render_skill_demand_chart(skill_demand: List[Tuple[str, int]]):
    """
    Render bar chart for top in-demand skills using Plotly.
    
    Creates an interactive horizontal bar chart showing skill frequency.
    
    Args:
        skill_demand: List of (skill, count) tuples sorted by count
        
    Requirements: 6.1, 6.4 - Display top skills ranked by frequency
    """
    if not skill_demand:
        return
    
    # Extract skills and counts
    skills = [item[0] for item in skill_demand]
    counts = [item[1] for item in skill_demand]
    
    # Create horizontal bar chart
    fig = go.Figure(data=[
        go.Bar(
            y=skills[::-1],  # Reverse to show highest at top
            x=counts[::-1],
            orientation='h',
            marker=dict(
                color=counts[::-1],
                colorscale='Blues',
                showscale=False
            ),
            text=counts[::-1],
            textposition='auto',
            hovertemplate='<b>%{y}</b><br>Frequency: %{x}<extra></extra>'
        )
    ])
    
    fig.update_layout(
        title=dict(
            text=f"Top {len(skill_demand)} In-Demand Skills",
            font=dict(size=20)
        ),
        xaxis_title="Number of Job Listings",
        yaxis_title="Skill",
        height=max(400, len(skill_demand) * 30),
        showlegend=False,
        hovermode='closest',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
    )
    
    fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
    fig.update_yaxes(showgrid=False)
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Display top 3 skills as highlights
    if len(skill_demand) >= 3:
        st.markdown("#### 🏆 Top 3 Most Demanded Skills")
        cols = st.columns(3)
        
        for idx, (skill, count) in enumerate(skill_demand[:3]):
            with cols[idx]:
                st.metric(
                    label=f"#{idx + 1} {skill}",
                    value=f"{count} jobs"
                )


def _render_salary_chart(salary_data: Dict[str, Dict[str, float]]):
    """
    Render salary visualization by experience level using Plotly.
    
    Creates a grouped bar chart showing average min/max salaries
    for each experience level.
    
    Args:
        salary_data: Dictionary mapping experience to salary statistics
        
    Requirements: 6.3 - Display salary-related visualization
    """
    if not salary_data:
        return
    
    # Custom sorting function for experience levels
    def sort_experience_key(exp: str) -> tuple:
        """Sort experience levels by extracting numeric values."""
        exp_lower = exp.lower()
        if 'intern' in exp_lower:
            return (0, 0)
        # Extract first number from experience string (e.g., "3-5 years" -> 3)
        import re
        numbers = re.findall(r'\d+', exp)
        if numbers:
            return (1, int(numbers[0]))
        # Handle special cases like "8+ years"
        if '+' in exp:
            numbers = re.findall(r'\d+', exp)
            if numbers:
                return (1, int(numbers[0]))
        return (2, 0)  # Unknown format goes last
    
    # Sort experience levels
    ordered_experiences = sorted(salary_data.keys(), key=sort_experience_key)
    
    # Extract data for plotting
    experiences = []
    avg_mins = []
    avg_maxs = []
    counts = []
    
    for experience in ordered_experiences:
        data = salary_data[experience]
        experiences.append(experience)
        avg_mins.append(data['avg_min'])
        avg_maxs.append(data['avg_max'])
        counts.append(data['count'])
    
    # Create grouped bar chart
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        name='Average Minimum',
        x=experiences,
        y=avg_mins,
        marker_color='lightblue',
        text=[f'₹{val/100000:.1f}L' for val in avg_mins],
        textposition='auto',
        hovertemplate='<b>%{x}</b><br>Avg Min: ₹%{y:,.0f}<extra></extra>'
    ))
    
    fig.add_trace(go.Bar(
        name='Average Maximum',
        x=experiences,
        y=avg_maxs,
        marker_color='darkblue',
        text=[f'₹{val/100000:.1f}L' for val in avg_maxs],
        textposition='auto',
        hovertemplate='<b>%{x}</b><br>Avg Max: ₹%{y:,.0f}<extra></extra>'
    ))
    
    fig.update_layout(
        title=dict(
            text="Average Salary Range by Experience Level",
            font=dict(size=20)
        ),
        xaxis_title="Experience Level",
        yaxis_title="Salary (INR)",
        barmode='group',
        height=500,
        hovermode='x unified',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    fig.update_xaxes(showgrid=False, tickangle=-45)
    fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor='lightgray')
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Display salary statistics
    st.markdown("#### 📈 Salary Statistics")
    
    # Limit to 4 columns for better display
    num_cols = min(4, len(experiences))
    cols = st.columns(num_cols)
    
    for idx, experience in enumerate(experiences):
        with cols[idx % num_cols]:
            data = salary_data[experience]
            avg_salary = (data['avg_min'] + data['avg_max']) / 2
            st.metric(
                label=experience,
                value=f"₹{avg_salary/100000:.1f}L",
                delta=f"{data['count']} jobs"
            )


def _render_additional_insights(
    jobs: List[Dict[str, Any]],
    skill_demand: List[Tuple[str, int]]
):
    """
    Render additional market insights and statistics.
    
    Args:
        jobs: List of all jobs
        skill_demand: Skill demand data
    """
    st.subheader("📌 Quick Stats")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_jobs = len(jobs)
        st.metric("Total Jobs", total_jobs)
    
    with col2:
        unique_companies = len(set(job.get('company') for job in jobs if job.get('company')))
        st.metric("Companies", unique_companies)
    
    with col3:
        unique_locations = len(set(job.get('location') for job in jobs if job.get('location')))
        st.metric("Locations", unique_locations)
    
    with col4:
        total_skills = len(skill_demand) if skill_demand else 0
        st.metric("Unique Skills", total_skills)
    
    # Top companies by job count
    st.markdown("---")
    st.markdown("#### 🏢 Top Companies by Job Listings")
    
    company_counter = Counter(job.get('company') for job in jobs if job.get('company'))
    top_companies = company_counter.most_common(5)
    
    if top_companies:
        for idx, (company, count) in enumerate(top_companies, 1):
            st.markdown(f"{idx}. **{company}** - {count} job{'s' if count > 1 else ''}")
    else:
        st.info("No company data available.")
