"""
Test script for job listings UI component.
Verifies that the UI functions work correctly with sample data.
"""

from ui.job_listings import (
    _extract_all_skills,
    _apply_filters,
    _format_salary
)


def test_extract_all_skills():
    """Test skill extraction from job listings."""
    jobs = [
        {'skills': ['Python', 'SQL', 'Docker']},
        {'skills': ['Python', 'JavaScript', 'React']},
        {'skills': None},
        {'skills': ['SQL', 'PostgreSQL']},
    ]
    
    skills = _extract_all_skills(jobs)
    
    assert 'Python' in skills
    assert 'SQL' in skills
    assert 'Docker' in skills
    assert 'JavaScript' in skills
    assert 'React' in skills
    assert 'PostgreSQL' in skills
    assert len(skills) == 6
    assert skills == sorted(skills)  # Should be sorted
    print("✓ test_extract_all_skills passed")


def test_apply_filters_location():
    """Test location filtering."""
    jobs = [
        {'location': 'New York', 'experience': 'Mid-level', 'skills': ['Python']},
        {'location': 'San Francisco', 'experience': 'Senior', 'skills': ['Java']},
        {'location': 'New York', 'experience': 'Junior', 'skills': ['Python']},
    ]
    
    filtered = _apply_filters(jobs, ['New York'], [], [])
    assert len(filtered) == 2
    assert all(job['location'] == 'New York' for job in filtered)
    print("✓ test_apply_filters_location passed")


def test_apply_filters_experience():
    """Test experience level filtering."""
    jobs = [
        {'location': 'New York', 'experience': 'Mid-level', 'skills': ['Python']},
        {'location': 'San Francisco', 'experience': 'Senior', 'skills': ['Java']},
        {'location': 'New York', 'experience': 'Junior', 'skills': ['Python']},
    ]
    
    filtered = _apply_filters(jobs, [], ['Senior', 'Mid-level'], [])
    assert len(filtered) == 2
    assert all(job['experience'] in ['Senior', 'Mid-level'] for job in filtered)
    print("✓ test_apply_filters_experience passed")


def test_apply_filters_skills():
    """Test skills filtering."""
    jobs = [
        {'location': 'New York', 'experience': 'Mid-level', 'skills': ['Python', 'SQL']},
        {'location': 'San Francisco', 'experience': 'Senior', 'skills': ['Java', 'Spring']},
        {'location': 'New York', 'experience': 'Junior', 'skills': ['Python', 'Django']},
    ]
    
    filtered = _apply_filters(jobs, [], [], ['Python'])
    assert len(filtered) == 2
    assert all('Python' in job['skills'] for job in filtered)
    print("✓ test_apply_filters_skills passed")


def test_apply_filters_combined():
    """Test combined filtering."""
    jobs = [
        {'location': 'New York', 'experience': 'Mid-level', 'skills': ['Python', 'SQL']},
        {'location': 'San Francisco', 'experience': 'Senior', 'skills': ['Java', 'Spring']},
        {'location': 'New York', 'experience': 'Senior', 'skills': ['Python', 'Django']},
        {'location': 'New York', 'experience': 'Junior', 'skills': ['JavaScript', 'React']},
    ]
    
    filtered = _apply_filters(jobs, ['New York'], ['Senior'], ['Python'])
    assert len(filtered) == 1
    assert filtered[0]['location'] == 'New York'
    assert filtered[0]['experience'] == 'Senior'
    assert 'Python' in filtered[0]['skills']
    print("✓ test_apply_filters_combined passed")


def test_format_salary_both():
    """Test salary formatting with both min and max."""
    result = _format_salary(80000, 120000)
    assert result == "$80,000 - $120,000"
    print("✓ test_format_salary_both passed")


def test_format_salary_min_only():
    """Test salary formatting with only minimum."""
    result = _format_salary(80000, None)
    assert result == "$80,000+"
    print("✓ test_format_salary_min_only passed")


def test_format_salary_max_only():
    """Test salary formatting with only maximum."""
    result = _format_salary(None, 120000)
    assert result == "Up to $120,000"
    print("✓ test_format_salary_max_only passed")


def test_format_salary_missing():
    """Test salary formatting with missing data."""
    result = _format_salary(None, None)
    assert "Estimated" in result
    assert "60,000" in result
    assert "120,000" in result
    print("✓ test_format_salary_missing passed")


def test_apply_no_filters():
    """Test that no filters returns all jobs."""
    jobs = [
        {'location': 'New York', 'experience': 'Mid-level', 'skills': ['Python']},
        {'location': 'San Francisco', 'experience': 'Senior', 'skills': ['Java']},
    ]
    
    filtered = _apply_filters(jobs, [], [], [])
    assert len(filtered) == 2
    print("✓ test_apply_no_filters passed")


if __name__ == "__main__":
    print("Running job listings UI tests...\n")
    
    test_extract_all_skills()
    test_apply_filters_location()
    test_apply_filters_experience()
    test_apply_filters_skills()
    test_apply_filters_combined()
    test_format_salary_both()
    test_format_salary_min_only()
    test_format_salary_max_only()
    test_format_salary_missing()
    test_apply_no_filters()
    
    print("\n✅ All tests passed!")
