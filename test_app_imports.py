"""
Test script to verify all app.py imports work correctly.
"""

print("Testing HireSight application imports...")
print("=" * 50)

try:
    print("✓ Testing config imports...")
    from config.settings import settings
    print("  ✓ Settings imported")
    
    print("\n✓ Testing database imports...")
    from db.database import DatabaseManager
    print("  ✓ DatabaseManager imported")
    
    print("\n✓ Testing ML imports...")
    from ml.skill_extractor import SkillExtractor, load_spacy_model
    print("  ✓ SkillExtractor imported")
    
    from ml.embeddings import EmbeddingGenerator, get_embedding_generator
    print("  ✓ EmbeddingGenerator imported")
    
    from ml.matcher import ResumeJobMatcher
    print("  ✓ ResumeJobMatcher imported")
    
    print("\n✓ Testing UI imports...")
    from ui.job_listings import render_job_listings_page
    print("  ✓ Job Listings UI imported")
    
    from ui.resume_match import render_resume_match_page
    print("  ✓ Resume Match UI imported")
    
    from ui.insights import render_insights_page
    print("  ✓ Insights UI imported")
    
    print("\n" + "=" * 50)
    print("✅ All imports successful!")
    print("\nThe application is ready to run:")
    print("  python run_app.py")
    print("  OR")
    print("  streamlit run app.py")
    
except ImportError as e:
    print(f"\n❌ Import error: {e}")
    print("\nPlease ensure all dependencies are installed:")
    print("  pip install -r requirements.txt")
    exit(1)
except Exception as e:
    print(f"\n❌ Unexpected error: {e}")
    exit(1)
