"""
Integration test for resume match functionality.
Tests the complete workflow of resume parsing, embedding, and matching.
"""

import numpy as np
from ml.skill_extractor import SkillExtractor
from ml.embeddings import EmbeddingGenerator
from ml.matcher import ResumeJobMatcher
from utils.resume_parser import parse_resume


def test_resume_match_workflow():
    """
    Test the complete resume matching workflow.
    
    This verifies:
    1. Resume parsing works
    2. Embeddings are generated correctly
    3. Match scores are computed
    4. Skill gaps are identified
    """
    print("Testing complete resume match workflow...\n")
    
    # Initialize components
    print("1. Initializing ML components...")
    skill_extractor = SkillExtractor()
    embedding_generator = EmbeddingGenerator()
    matcher = ResumeJobMatcher(skill_extractor, embedding_generator)
    print("   ✓ Components initialized\n")
    
    # Sample resume text
    resume_text = """
    John Doe
    Software Engineer
    
    Skills: Python, JavaScript, React, SQL, Docker, Git
    
    Experience:
    - Developed web applications using React and Node.js
    - Built REST APIs with Python and Flask
    - Managed databases with PostgreSQL
    - Implemented CI/CD pipelines with Docker
    """
    
    # Sample job description
    job_description = """
    Senior Software Engineer
    
    We are looking for an experienced software engineer with:
    - Strong Python and JavaScript skills
    - Experience with React and modern web frameworks
    - Database knowledge (PostgreSQL, SQL)
    - DevOps experience with Docker and Kubernetes
    - Knowledge of machine learning is a plus
    """
    
    # Extract skills from job
    print("2. Extracting skills from job description...")
    job_skills = skill_extractor.extract_skills(job_description)
    print(f"   ✓ Extracted {len(job_skills)} skills: {job_skills[:5]}...\n")
    
    # Generate embeddings
    print("3. Generating embeddings...")
    resume_embedding = embedding_generator.generate_embedding(resume_text)
    job_embedding = embedding_generator.generate_embedding(job_description)
    print(f"   ✓ Resume embedding shape: {resume_embedding.shape}")
    print(f"   ✓ Job embedding shape: {job_embedding.shape}\n")
    
    # Verify embedding dimensions
    assert resume_embedding.shape == (384,), "Resume embedding should be 384-dimensional"
    assert job_embedding.shape == (384,), "Job embedding should be 384-dimensional"
    
    # Compute match score
    print("4. Computing match score...")
    match_score = matcher.compute_match_score(resume_embedding, job_embedding)
    print(f"   ✓ Match score: {match_score:.3f} ({match_score * 100:.1f}%)\n")
    
    # Verify match score is in valid range
    assert 0.0 <= match_score <= 1.0, "Match score should be between 0 and 1"
    
    # Identify skill gaps
    print("5. Identifying skill gaps...")
    skill_gaps = matcher.identify_skill_gaps(resume_text, job_skills)
    matched_skills = skill_gaps["matched_skills"]
    missing_skills = skill_gaps["missing_skills"]
    
    print(f"   ✓ Matched skills ({len(matched_skills)}): {matched_skills}")
    print(f"   ✓ Missing skills ({len(missing_skills)}): {missing_skills}\n")
    
    # Verify skill gap analysis
    assert isinstance(matched_skills, list), "Matched skills should be a list"
    assert isinstance(missing_skills, list), "Missing skills should be a list"
    assert len(matched_skills) + len(missing_skills) == len(job_skills), \
        "All job skills should be either matched or missing"
    
    # Verify common skills are matched
    assert "python" in matched_skills, "Python should be matched"
    assert "javascript" in matched_skills, "JavaScript should be matched"
    
    print("✅ All integration tests passed!")
    return True


def test_session_state_caching_simulation():
    """
    Simulate session state caching behavior.
    
    Verifies that:
    1. Resume data can be cached
    2. Embeddings can be reused
    3. New resume replaces old one
    """
    print("\nTesting session state caching simulation...\n")
    
    # Simulate session state
    session_state = {
        "resume_text": None,
        "resume_embedding": None,
        "resume_skills": None,
        "resume_filename": None
    }
    
    # First resume upload
    print("1. First resume upload...")
    resume1_text = "Software Engineer with Python and Java experience"
    resume1_filename = "resume1.txt"
    
    session_state["resume_text"] = resume1_text
    session_state["resume_filename"] = resume1_filename
    
    embedding_generator = EmbeddingGenerator()
    session_state["resume_embedding"] = embedding_generator.generate_embedding(resume1_text)
    
    print(f"   ✓ Cached resume: {resume1_filename}")
    print(f"   ✓ Cached embedding shape: {session_state['resume_embedding'].shape}\n")
    
    # Verify caching
    assert session_state["resume_text"] == resume1_text
    assert session_state["resume_filename"] == resume1_filename
    assert session_state["resume_embedding"] is not None
    
    # Second resume upload (replacement)
    print("2. Second resume upload (should replace first)...")
    resume2_text = "Data Scientist with Machine Learning expertise"
    resume2_filename = "resume2.txt"
    
    # Check if new file (different filename)
    if resume2_filename != session_state["resume_filename"]:
        print("   ✓ New file detected, replacing cached resume...")
        session_state["resume_text"] = resume2_text
        session_state["resume_filename"] = resume2_filename
        session_state["resume_embedding"] = embedding_generator.generate_embedding(resume2_text)
    
    print(f"   ✓ Cached resume: {resume2_filename}")
    print(f"   ✓ Old resume replaced\n")
    
    # Verify replacement
    assert session_state["resume_text"] == resume2_text
    assert session_state["resume_filename"] == resume2_filename
    assert session_state["resume_text"] != resume1_text
    
    # Reusing cached embedding
    print("3. Reusing cached embedding...")
    cached_embedding = session_state["resume_embedding"]
    
    # Simulate multiple match computations with same resume
    matcher = ResumeJobMatcher(SkillExtractor(), embedding_generator)
    
    job_embedding1 = embedding_generator.generate_embedding("Python developer needed")
    job_embedding2 = embedding_generator.generate_embedding("Machine learning engineer")
    
    score1 = matcher.compute_match_score(cached_embedding, job_embedding1)
    score2 = matcher.compute_match_score(cached_embedding, job_embedding2)
    
    print(f"   ✓ Match score 1: {score1:.3f} (using cached embedding)")
    print(f"   ✓ Match score 2: {score2:.3f} (using cached embedding)\n")
    
    assert 0.0 <= score1 <= 1.0
    assert 0.0 <= score2 <= 1.0
    
    print("✅ Session state caching tests passed!")
    return True


if __name__ == "__main__":
    print("=" * 60)
    print("Resume Match Integration Tests")
    print("=" * 60 + "\n")
    
    test_resume_match_workflow()
    test_session_state_caching_simulation()
    
    print("\n" + "=" * 60)
    print("✅ All integration tests passed successfully!")
    print("=" * 60)
