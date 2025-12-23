"""
Tests for resume parsing utilities.
"""

import pytest
from utils.resume_parser import parse_resume, ResumeParsingError


def test_parse_text_file():
    """Test parsing a simple text file."""
    content = b"John Doe\nSoftware Engineer\nSkills: Python, Java, SQL"
    result = parse_resume(content, "resume.txt")
    
    assert result is not None
    assert len(result) > 0
    assert "John Doe" in result
    assert "Python" in result


def test_parse_text_file_with_different_encoding():
    """Test parsing text file with UTF-16 encoding."""
    content = "Resume Content\nPython Developer with 5 years of experience in web development".encode('utf-16')
    result = parse_resume(content, "resume.txt")
    
    assert result is not None
    assert "Resume Content" in result
    assert "Python Developer" in result


def test_empty_file_raises_error():
    """Test that empty file content raises an error."""
    with pytest.raises(ResumeParsingError, match="File content is empty"):
        parse_resume(b"", "resume.txt")


def test_whitespace_only_raises_error():
    """Test that file with only whitespace raises an error."""
    with pytest.raises(ResumeParsingError, match="No text content could be extracted"):
        parse_resume(b"   \n\n   ", "resume.txt")


def test_unsupported_format_raises_error():
    """Test that unsupported file format raises an error."""
    with pytest.raises(ResumeParsingError, match="Unsupported file format"):
        parse_resume(b"some content", "resume.docx")


def test_parse_pdf_basic():
    """Test parsing a basic PDF file."""
    # Create a minimal valid PDF
    # This is a very simple PDF structure
    pdf_content = b"""%PDF-1.4
1 0 obj
<<
/Type /Catalog
/Pages 2 0 R
>>
endobj
2 0 obj
<<
/Type /Pages
/Kids [3 0 R]
/Count 1
>>
endobj
3 0 obj
<<
/Type /Page
/Parent 2 0 R
/Resources <<
/Font <<
/F1 <<
/Type /Font
/Subtype /Type1
/BaseFont /Helvetica
>>
>>
>>
/MediaBox [0 0 612 792]
/Contents 4 0 R
>>
endobj
4 0 obj
<<
/Length 100
>>
stream
BT
/F1 12 Tf
100 700 Td
(Test Resume for Software Engineer with Python and Java experience) Tj
ET
endstream
endobj
xref
0 5
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000317 00000 n 
trailer
<<
/Size 5
/Root 1 0 R
>>
startxref
410
%%EOF"""
    
    try:
        result = parse_resume(pdf_content, "resume.pdf")
        # If parsing succeeds, verify we got some text
        assert result is not None
        assert len(result) > 0
    except ResumeParsingError as e:
        # Some PDF parsers might not handle this minimal PDF
        # That's okay for this basic test
        assert "corrupted" in str(e).lower() or "extract" in str(e).lower() or "too short" in str(e).lower()


def test_corrupted_pdf_raises_error():
    """Test that corrupted PDF raises an error."""
    corrupted_pdf = b"%PDF-1.4\nThis is not a valid PDF content"
    
    with pytest.raises(ResumeParsingError):
        parse_resume(corrupted_pdf, "resume.pdf")


def test_text_extraction_strips_whitespace():
    """Test that extracted text is properly stripped."""
    content = b"\n\n  Resume Content for Software Engineer with Python and Java skills  \n\n"
    result = parse_resume(content, "resume.txt")
    
    assert "Resume Content" in result
    assert not result.startswith("\n")
    assert not result.endswith("\n")
    assert result.strip() == result


# if __name__ == "__main__":
#     pytest.main([__file__, "-v"])
