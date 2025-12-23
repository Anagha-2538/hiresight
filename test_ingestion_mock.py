"""
Mock test for job ingestion pipeline (no database required).
Tests the logic without requiring PostgreSQL connection.
"""

import logging
import sys
from pathlib import Path
from unittest.mock import Mock, MagicMock
import numpy as np

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from ml.skill_extractor import SkillExtractor
from ml.embeddings import EmbeddingGenerator
from data.ingest_jobs import ingest_jobs_from_csv
from config.settings import settings


def main():
    """Test the job ingestion pipeline with mocked database."""
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger = logging.getLogger(__name__)
    logger.info("Starting mock ingestion test...")
    
    try:
        # Create mock database manager
        logger.info("Creating mock database manager...")
        db_manager = Mock()
        
        # Track inserted jobs
        inserted_jobs = []
        inserted_embeddings = []
        job_id_counter = [1]  # Use list to allow modification in nested function
        
        def mock_insert_job(job_data):
            job_id = job_id_counter[0]
            job_id_counter[0] += 1
            inserted_jobs.append(job_data)
            logger.info(f"Mock: Inserted job '{job_data['title']}' with ID {job_id}")
            return job_id
        
        def mock_insert_embedding(job_id, embedding):
            inserted_embeddings.append((job_id, embedding))
            logger.info(f"Mock: Inserted embedding for job ID {job_id}, shape: {embedding.shape}")
        
        db_manager.insert_job = mock_insert_job
        db_manager.insert_job_embedding = mock_insert_embedding
        
        # Initialize real ML components
        logger.info("Initializing skill extractor...")
        skill_extractor = SkillExtractor(settings.SPACY_MODEL)
        
        logger.info("Initializing embedding generator...")
        embedding_generator = EmbeddingGenerator(settings.SENTENCE_TRANSFORMER_MODEL)
        
        # Run ingestion
        csv_path = "data/sample_jobs.csv"
        logger.info(f"Starting ingestion from {csv_path}...")
        
        stats = ingest_jobs_from_csv(
            csv_path=csv_path,
            db_manager=db_manager,
            skill_extractor=skill_extractor,
            embedding_generator=embedding_generator,
            batch_size=3  # Small batch for testing
        )
        
        # Print results
        print("\n" + "="*60)
        print("MOCK INGESTION TEST RESULTS")
        print("="*60)
        print(f"Total jobs in CSV: {stats['total_jobs']}")
        print(f"Successfully ingested: {stats['successful']}")
        print(f"Failed: {stats['failed']}")
        
        if stats['errors']:
            print(f"\nErrors encountered ({len(stats['errors'])}):")
            for error in stats['errors']:
                print(f"  - {error}")
        
        # Verify data
        print(f"\nJobs inserted: {len(inserted_jobs)}")
        print(f"Embeddings inserted: {len(inserted_embeddings)}")
        
        # Check that all jobs have embeddings
        if len(inserted_jobs) == len(inserted_embeddings):
            print("✓ All jobs have embeddings")
        else:
            print(f"✗ Mismatch: {len(inserted_jobs)} jobs but {len(inserted_embeddings)} embeddings")
        
        # Display sample job data
        if inserted_jobs:
            print("\nSample job data:")
            job = inserted_jobs[0]
            print(f"  Title: {job['title']}")
            print(f"  Company: {job['company']}")
            print(f"  Location: {job['location']}")
            print(f"  Experience: {job['experience']}")
            print(f"  Skills extracted: {len(job['skills'])}")
            print(f"  Sample skills: {job['skills'][:5] if len(job['skills']) > 5 else job['skills']}")
            print(f"  Salary range: ${job['salary_min']:,} - ${job['salary_max']:,}")
            print(f"  External URL: {job['external_url']}")
        
        # Display sample embedding
        if inserted_embeddings:
            print("\nSample embedding:")
            job_id, embedding = inserted_embeddings[0]
            print(f"  Job ID: {job_id}")
            print(f"  Embedding shape: {embedding.shape}")
            print(f"  Embedding dimension: {len(embedding)}")
            print(f"  Expected dimension: {settings.EMBEDDING_DIMENSION}")
            
            if len(embedding) == settings.EMBEDDING_DIMENSION:
                print("  ✓ Embedding has correct dimensionality")
            else:
                print(f"  ✗ Embedding dimension mismatch")
        
        # Verify all jobs have skills extracted
        jobs_with_skills = sum(1 for job in inserted_jobs if job['skills'])
        print(f"\nJobs with extracted skills: {jobs_with_skills}/{len(inserted_jobs)}")
        
        if jobs_with_skills == len(inserted_jobs):
            print("✓ All jobs have skills extracted")
        else:
            print(f"✗ {len(inserted_jobs) - jobs_with_skills} jobs have no skills")
        
        # Success criteria
        success = (
            stats['successful'] == stats['total_jobs'] and
            stats['failed'] == 0 and
            len(inserted_jobs) == len(inserted_embeddings) and
            jobs_with_skills == len(inserted_jobs)
        )
        
        print("\n" + "="*60)
        if success:
            print("✓ TEST COMPLETED SUCCESSFULLY")
            print("="*60)
            print("\nThe ingestion pipeline is working correctly:")
            print("  ✓ CSV reading")
            print("  ✓ Skill extraction")
            print("  ✓ Batch embedding generation")
            print("  ✓ Database operations (mocked)")
            print("  ✓ Error handling")
            return 0
        else:
            print("✗ TEST FAILED - Some checks did not pass")
            print("="*60)
            return 1
        
    except Exception as e:
        logger.error(f"Test failed: {str(e)}", exc_info=True)
        print(f"\n✗ TEST FAILED: {str(e)}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
