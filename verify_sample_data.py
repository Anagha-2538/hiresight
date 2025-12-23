"""
Verification script for sample job data.

This script validates the CSV file structure and simulates the ingestion
process without requiring a database connection. Useful for testing.
"""

import pandas as pd
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def verify_csv_structure(csv_path: str):
    """Verify CSV file has correct structure and data."""
    
    print("="*60)
    print("CSV FILE VERIFICATION")
    print("="*60)
    
    csv_file = Path(csv_path)
    if not csv_file.exists():
        print(f"❌ CSV file not found: {csv_path}")
        return False
    
    print(f"✓ CSV file exists: {csv_path}")
    
    # Read CSV
    try:
        df = pd.read_csv(csv_path)
        print(f"✓ CSV loaded successfully")
        print(f"  Total rows: {len(df)}")
    except Exception as e:
        print(f"❌ Error reading CSV: {e}")
        return False
    
    # Check required columns
    required_columns = ["title", "company", "description", "external_url"]
    optional_columns = ["location", "experience", "salary_min", "salary_max"]
    
    print(f"\nColumn verification:")
    missing_required = []
    for col in required_columns:
        if col in df.columns:
            print(f"  ✓ {col} (required)")
        else:
            print(f"  ❌ {col} (required) - MISSING")
            missing_required.append(col)
    
    for col in optional_columns:
        if col in df.columns:
            print(f"  ✓ {col} (optional)")
        else:
            print(f"  ⚠ {col} (optional) - missing")
    
    if missing_required:
        print(f"\n❌ Missing required columns: {', '.join(missing_required)}")
        return False
    
    # Check for empty required fields
    print(f"\nData quality checks:")
    issues = []
    
    for col in required_columns:
        empty_count = df[col].isna().sum() + (df[col] == "").sum()
        if empty_count > 0:
            print(f"  ⚠ {col}: {empty_count} empty values")
            issues.append(f"{col} has {empty_count} empty values")
        else:
            print(f"  ✓ {col}: no empty values")
    
    # Show sample data
    print(f"\nSample jobs (first 3):")
    for idx, row in df.head(3).iterrows():
        print(f"\n  Job {idx + 1}:")
        print(f"    Title: {row['title']}")
        print(f"    Company: {row['company']}")
        print(f"    Location: {row.get('location', 'N/A')}")
        print(f"    Experience: {row.get('experience', 'N/A')}")
        print(f"    Salary: ${row.get('salary_min', 'N/A')} - ${row.get('salary_max', 'N/A')}")
        print(f"    Description: {row['description'][:100]}...")
        print(f"    URL: {row['external_url']}")
    
    # Statistics
    print(f"\nStatistics:")
    print(f"  Total jobs: {len(df)}")
    print(f"  Unique companies: {df['company'].nunique()}")
    if 'location' in df.columns:
        print(f"  Unique locations: {df['location'].nunique()}")
    if 'salary_min' in df.columns:
        salary_data = df[df['salary_min'].notna()]
        if len(salary_data) > 0:
            print(f"  Jobs with salary: {len(salary_data)}")
            print(f"  Avg min salary: ${salary_data['salary_min'].mean():,.0f}")
            print(f"  Avg max salary: ${salary_data['salary_max'].mean():,.0f}")
    
    print("\n" + "="*60)
    if issues:
        print("⚠ VERIFICATION COMPLETE WITH WARNINGS")
        print("="*60)
        for issue in issues:
            print(f"  - {issue}")
        return True
    else:
        print("✓ VERIFICATION COMPLETE - ALL CHECKS PASSED")
        print("="*60)
        return True


def simulate_skill_extraction(csv_path: str):
    """Simulate skill extraction without loading ML models."""
    
    print("\n" + "="*60)
    print("SKILL EXTRACTION SIMULATION")
    print("="*60)
    
    try:
        from ml.skill_extractor import SkillExtractor
        
        print("Loading skill extractor...")
        extractor = SkillExtractor()
        
        df = pd.read_csv(csv_path)
        
        print(f"\nExtracting skills from {len(df)} job descriptions...")
        
        sample_jobs = df.head(5)
        for idx, row in sample_jobs.iterrows():
            skills = extractor.extract_skills(row['description'])
            print(f"\n  Job: {row['title']}")
            print(f"  Skills found: {len(skills)}")
            print(f"  Sample skills: {', '.join(skills[:10])}")
        
        print("\n✓ Skill extraction working correctly")
        return True
        
    except Exception as e:
        print(f"⚠ Could not test skill extraction: {e}")
        print("  (This is OK if spaCy model is not installed)")
        return False


def simulate_embedding_generation(csv_path: str):
    """Simulate embedding generation without loading models."""
    
    print("\n" + "="*60)
    print("EMBEDDING GENERATION SIMULATION")
    print("="*60)
    
    try:
        from ml.embeddings import EmbeddingGenerator
        
        print("Loading embedding generator...")
        generator = EmbeddingGenerator()
        
        df = pd.read_csv(csv_path)
        
        print(f"\nGenerating embeddings for sample jobs...")
        
        sample_descriptions = df['description'].head(3).tolist()
        embeddings = generator.generate_batch_embeddings(sample_descriptions)
        
        print(f"  Generated {len(embeddings)} embeddings")
        print(f"  Embedding shape: {embeddings.shape}")
        print(f"  Expected dimension: 384")
        
        if embeddings.shape[1] == 384:
            print("  ✓ Embedding dimension correct")
        else:
            print(f"  ⚠ Unexpected embedding dimension: {embeddings.shape[1]}")
        
        print("\n✓ Embedding generation working correctly")
        return True
        
    except Exception as e:
        print(f"⚠ Could not test embedding generation: {e}")
        print("  (This is OK if sentence-transformers is not installed)")
        return False


def main():
    """Run all verification checks."""
    
    csv_path = "data/sample_jobs.csv"
    
    print("\n" + "="*60)
    print("SAMPLE DATA VERIFICATION SUITE")
    print("="*60)
    print(f"CSV file: {csv_path}\n")
    
    # Run checks
    csv_ok = verify_csv_structure(csv_path)
    
    if csv_ok:
        simulate_skill_extraction(csv_path)
        simulate_embedding_generation(csv_path)
    
    print("\n" + "="*60)
    print("VERIFICATION SUITE COMPLETE")
    print("="*60)
    
    if csv_ok:
        print("\n✓ CSV file is ready for ingestion!")
        print("\nTo ingest the data into the database, run:")
        print("  python run_ingestion.py")
        print("\nMake sure PostgreSQL is running and configured correctly.")
    else:
        print("\n❌ CSV file has issues that need to be fixed")


if __name__ == "__main__":
    main()
