"""
Test script for market insights UI component.
Verifies that the UI functions work correctly with sample data.
"""

from ui.insights import (
    _compute_skill_demand,
    _compute_salary_by_experience
)


def test_compute_skill_demand_basic():
    """Test basic skill demand computation."""
    jobs = [
        {'skills': ['Python', 'SQL', 'Docker']},
        {'skills': ['Python', 'JavaScript', 'React']},
        {'skills': ['SQL', 'PostgreSQL']},
        {'skills': ['Python', 'Django']},
    ]
    
    skill_demand = _compute_skill_demand(jobs)
    
    # Python should be most frequent (3 occurrences)
    assert skill_demand[0] == ('Python', 3)
    
    # SQL should be second (2 occurrences)
    assert skill_demand[1] == ('SQL', 2)
    
    # Check that results are sorted by frequency (descending)
    frequencies = [count for _, count in skill_demand]
    assert frequencies == sorted(frequencies, reverse=True)
    
    print("✓ test_compute_skill_demand_basic passed")


def test_compute_skill_demand_empty():
    """Test skill demand with no skills."""
    jobs = [
        {'skills': None},
        {'skills': []},
        {},
    ]
    
    skill_demand = _compute_skill_demand(jobs)
    
    assert len(skill_demand) == 0
    print("✓ test_compute_skill_demand_empty passed")


def test_compute_skill_demand_ranking():
    """Test that skills are ranked by frequency."""
    jobs = [
        {'skills': ['A', 'B', 'C']},
        {'skills': ['A', 'B']},
        {'skills': ['A']},
        {'skills': ['B', 'C']},
    ]
    
    skill_demand = _compute_skill_demand(jobs)
    
    # A appears 3 times, B appears 3 times, C appears 2 times
    # Check that higher frequency skills come first
    skill_dict = dict(skill_demand)
    assert skill_dict['A'] == 3
    assert skill_dict['B'] == 3
    assert skill_dict['C'] == 2
    
    # Verify descending order
    frequencies = [count for _, count in skill_demand]
    assert frequencies == sorted(frequencies, reverse=True)
    
    print("✓ test_compute_skill_demand_ranking passed")


def test_compute_skill_demand_limit():
    """Test that skill demand is limited to top 15."""
    # Create jobs with 20 unique skills
    jobs = [
        {'skills': [f'Skill{i}' for i in range(20)]}
    ]
    
    skill_demand = _compute_skill_demand(jobs)
    
    # Should return at most 15 skills
    assert len(skill_demand) <= 15
    print("✓ test_compute_skill_demand_limit passed")


def test_compute_salary_by_experience_basic():
    """Test basic salary computation by experience."""
    jobs = [
        {
            'experience': 'Entry Level',
            'salary_min': 60000,
            'salary_max': 80000
        },
        {
            'experience': 'Entry Level',
            'salary_min': 70000,
            'salary_max': 90000
        },
        {
            'experience': 'Senior Level',
            'salary_min': 120000,
            'salary_max': 150000
        },
    ]
    
    salary_data = _compute_salary_by_experience(jobs)
    
    # Check Entry Level averages
    assert 'Entry Level' in salary_data
    assert salary_data['Entry Level']['avg_min'] == 65000  # (60000 + 70000) / 2
    assert salary_data['Entry Level']['avg_max'] == 85000  # (80000 + 90000) / 2
    assert salary_data['Entry Level']['count'] == 2
    
    # Check Senior Level
    assert 'Senior Level' in salary_data
    assert salary_data['Senior Level']['avg_min'] == 120000
    assert salary_data['Senior Level']['avg_max'] == 150000
    assert salary_data['Senior Level']['count'] == 1
    
    print("✓ test_compute_salary_by_experience_basic passed")


def test_compute_salary_by_experience_missing_data():
    """Test salary computation with missing salary data."""
    jobs = [
        {
            'experience': 'Entry Level',
            'salary_min': None,
            'salary_max': None
        },
        {
            'experience': 'Mid Level',
            'salary_min': 80000,
            'salary_max': 100000
        },
        {
            'experience': None,
            'salary_min': 90000,
            'salary_max': 110000
        },
    ]
    
    salary_data = _compute_salary_by_experience(jobs)
    
    # Entry Level should be excluded (no salary data)
    assert 'Entry Level' not in salary_data
    
    # Mid Level should be included
    assert 'Mid Level' in salary_data
    assert salary_data['Mid Level']['avg_min'] == 80000
    assert salary_data['Mid Level']['avg_max'] == 100000
    
    # Job with no experience should be excluded
    assert None not in salary_data
    
    print("✓ test_compute_salary_by_experience_missing_data passed")


def test_compute_salary_by_experience_partial_salary():
    """Test salary computation with partial salary data."""
    jobs = [
        {
            'experience': 'Entry Level',
            'salary_min': 60000,
            'salary_max': None
        },
        {
            'experience': 'Entry Level',
            'salary_min': None,
            'salary_max': 80000
        },
    ]
    
    salary_data = _compute_salary_by_experience(jobs)
    
    # Should still compute averages with available data
    assert 'Entry Level' in salary_data
    assert salary_data['Entry Level']['avg_min'] == 60000
    assert salary_data['Entry Level']['avg_max'] == 80000
    assert salary_data['Entry Level']['count'] == 2
    
    print("✓ test_compute_salary_by_experience_partial_salary passed")


def test_compute_salary_by_experience_empty():
    """Test salary computation with no valid data."""
    jobs = [
        {'experience': None, 'salary_min': None, 'salary_max': None},
        {},
    ]
    
    salary_data = _compute_salary_by_experience(jobs)
    
    assert len(salary_data) == 0
    print("✓ test_compute_salary_by_experience_empty passed")


def test_skill_frequency_aggregation():
    """
    Test that skill frequency aggregation is correct.
    
    Property 19: For any set of job listings with skills, the aggregated 
    skill frequency count should equal the sum of occurrences of each 
    skill across all jobs.
    """
    jobs = [
        {'skills': ['Python', 'SQL']},
        {'skills': ['Python', 'Java']},
        {'skills': ['SQL', 'Python']},
    ]
    
    skill_demand = _compute_skill_demand(jobs)
    skill_dict = dict(skill_demand)
    
    # Manually count occurrences
    # Python: 3, SQL: 2, Java: 1
    assert skill_dict['Python'] == 3
    assert skill_dict['SQL'] == 2
    assert skill_dict['Java'] == 1
    
    # Total should equal sum of all occurrences
    total_from_aggregation = sum(count for _, count in skill_demand)
    
    # Count manually
    manual_total = 0
    for job in jobs:
        if job.get('skills'):
            manual_total += len(job['skills'])
    
    assert total_from_aggregation == manual_total
    
    print("✓ test_skill_frequency_aggregation passed")


def test_skill_ranking_order():
    """
    Test that skill ranking is in descending order by frequency.
    
    Property 20: For any skill frequency data, the displayed ranking 
    should be in descending order by frequency or demand metric.
    """
    jobs = [
        {'skills': ['A', 'B', 'C', 'D']},
        {'skills': ['A', 'B', 'C']},
        {'skills': ['A', 'B']},
        {'skills': ['A']},
    ]
    
    skill_demand = _compute_skill_demand(jobs)
    
    # Extract frequencies
    frequencies = [count for _, count in skill_demand]
    
    # Verify descending order
    for i in range(len(frequencies) - 1):
        assert frequencies[i] >= frequencies[i + 1], \
            f"Skills not in descending order: {frequencies}"
    
    # Verify specific counts
    skill_dict = dict(skill_demand)
    assert skill_dict['A'] == 4
    assert skill_dict['B'] == 3
    assert skill_dict['C'] == 2
    assert skill_dict['D'] == 1
    
    # Verify order
    assert skill_demand[0][0] == 'A'  # Most frequent
    assert skill_demand[-1][0] == 'D'  # Least frequent
    
    print("✓ test_skill_ranking_order passed")


if __name__ == "__main__":
    print("Running market insights UI tests...\n")
    
    test_compute_skill_demand_basic()
    test_compute_skill_demand_empty()
    test_compute_skill_demand_ranking()
    test_compute_skill_demand_limit()
    test_compute_salary_by_experience_basic()
    test_compute_salary_by_experience_missing_data()
    test_compute_salary_by_experience_partial_salary()
    test_compute_salary_by_experience_empty()
    test_skill_frequency_aggregation()
    test_skill_ranking_order()
    
    print("\n✅ All tests passed!")
