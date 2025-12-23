"""
Test script for job ingestion pipeline.
"""

import logging
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from db.database import DatabaseManager
from ml.skill_extractor import SkillExtractor
from ml.embeddings import EmbeddingGenerator
from data.ingest_jobs import ingest_jobs_from_csv
from config.settings import settings


def main():
    """Test the job ingestion pipeline."""
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    logger = logging.getLogger(__name__)
    logger.info("Starting ingestion test...")
    
    try:
        # Initialize components
        logger.info("Initializing database manager...")
        db_manager = DatabaseManager()
        
        logger.info("Creating database tables...")
        db_manager.create_tables()
        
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
            batch_size=settings.BATCH_SIZE
        )
        
        # Print results
        print("\n" + "="*60)
        print("INGESTION TEST RESULTS")
        print("="*60)
        print(f"Total jobs in CSV: {stats['total_jobs']}")
        print(f"Successfully ingested: {stats['successful']}")
        print(f"Failed: {stats['failed']}")
        
        if stats['errors']:
            print(f"\nErrors encountered ({len(stats['errors'])}):")
            for error in stats['errors']:
                print(f"  - {error}")
        
        # Verify data was stored
        logger.info("Verifying stored data...")
        jobs = db_manager.get_all_jobs()
        print(f"\nJobs in database: {len(jobs)}")
        
        if jobs:
            print("\nSample job:")
            job = jobs[0]
            print(f"  Title: {job['title']}")
            print(f"  Company: {job['company']}")
            print(f"  Skills: {job['skills'][:5] if len(job['skills']) > 5 else job['skills']}")
            
            # Check if embedding exists
            job_with_embedding = db_manager.get_job_by_id(job['job_id'])
            if job_with_embedding and job_with_embedding.get('embedding') is not None:
                print(f"  Embedding shape: {job_with_embedding['embedding'].shape}")
                print("  ✓ Embedding stored successfully")
            else:
                print("  ✗ Embedding not found")
        
        print("\n" + "="*60)
        print("TEST COMPLETED SUCCESSFULLY")
        print("="*60)
        
        db_manager.close()
        return 0
        
    except Exception as e:
        logger.error(f"Test failed: {str(e)}", exc_info=True)
        print(f"\n✗ TEST FAILED: {str(e)}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
