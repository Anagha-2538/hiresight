"""
Test script for resume match UI component.
Verifies that the UI helper functions work correctly.
"""

from ui.resume_match import _format_salary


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
    assert "Contact employer for details" in result
    print("✓ test_format_salary_missing passed")


if __name__ == "__main__":
    print("Running resume match UI tests...\n")
    
    test_format_salary_both()
    test_format_salary_min_only()
    test_format_salary_max_only()
    test_format_salary_missing()
    
    print("\n✅ All tests passed!")
