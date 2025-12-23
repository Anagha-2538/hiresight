"""
Example usage of resume parser in Streamlit context.

This demonstrates how the resume parser would be integrated
into the Streamlit UI for the Resume Match page.
"""

from utils.resume_parser import parse_resume, ResumeParsingError


def example_streamlit_integration():
    """
    Example of how to use parse_resume() in a Streamlit file uploader.
    
    This would typically be in ui/resume_match.py
    """
    # In actual Streamlit code, this would be:
    # uploaded_file = st.file_uploader("Upload Resume", type=['pdf', 'txt'])
    
    # Simulated uploaded file
    class MockUploadedFile:
        def __init__(self, name, content):
            self.name = name
            self.content = content
        
        def read(self):
            return self.content
    
    # Example 1: Successful text file parsing
    text_file = MockUploadedFile(
        "resume.txt",
        b"John Doe\nSoftware Engineer\nSkills: Python, Java, Machine Learning"
    )
    
    try:
        resume_text = parse_resume(text_file.read(), text_file.name)
        print(f"✓ Successfully parsed {text_file.name}")
        print(f"  Extracted {len(resume_text)} characters")
        print(f"  Preview: {resume_text[:50]}...")
    except ResumeParsingError as e:
        print(f"✗ Error parsing {text_file.name}: {e}")
    
    # Example 2: Error handling for empty file
    empty_file = MockUploadedFile("empty.txt", b"")
    
    try:
        resume_text = parse_resume(empty_file.read(), empty_file.name)
        print(f"✓ Successfully parsed {empty_file.name}")
    except ResumeParsingError as e:
        print(f"✗ Error parsing {empty_file.name}: {e}")
    
    # Example 3: Error handling for unsupported format
    unsupported_file = MockUploadedFile("resume.docx", b"content")
    
    try:
        resume_text = parse_resume(unsupported_file.read(), unsupported_file.name)
        print(f"✓ Successfully parsed {unsupported_file.name}")
    except ResumeParsingError as e:
        print(f"✗ Error parsing {unsupported_file.name}: {e}")


if __name__ == "__main__":
    print("Resume Parser Integration Examples\n")
    example_streamlit_integration()
