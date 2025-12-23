"""
Standalone script to run job ingestion from CSV to database.

This script:
1. Checks database connectivity
2. Creates tables if they don't exist
3. Runs the ingestion pipeline
4. Verifies the data was stored correctly

Usage:
    python run_ingestion.py [csv_path]
    
If no csv_path is provided, uses data/sample_jobs.csv by default.
"""

import sys
import logging
from pathlib import Path

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """Main ingestion workflow."""
    
    # Get CSV path from command line or use default
    if len(sys.argv) > 1:
        csv_path = sys.argv[1]
    else:
        csv_path = "data/sample_jobs.csv"
    
    csv_file = Path(csv_path)
    if not csv_file.exists():
        logger.error(f"CSV file not found: {csv_path}")
        sys.exit(1)
    
    logger.info(f"Starting ingestion from: {csv_path}")
    
    try:
        # Import components
        from db.database import DatabaseManager
        from ml.skill_extractor import SkillExtractor
        from ml.embeddings import EmbeddingGenerator
        from data.ingest_jobs import ingest_jobs_from_csv
        from config.settings import settings
        
        # Initialize database manager
        logger.info("Connecting to database...")
        db_manager = DatabaseManager()
        
        # Create tables if they don't exist
        logger.info("Creating database tables...")
        db_manager.create_tables()
        
        # Initialize ML components
        logger.info("Loading ML models...")
        skill_extractor = SkillExtractor(settings.SPACY_MODEL)
        embedding_generator = EmbeddingGenerator(settings.SENTENCE_TRANSFORMER_MODEL)
        
        # Run ingestion
        logger.info("Starting job ingestion...")
        stats = ingest_jobs_from_csv(
            csv_path=csv_path,
            db_manager=db_manager,
            skill_extractor=skill_extractor,
            embedding_generator=embedding_generator,
            batch_size=settings.BATCH_SIZE
        )
        
        # Print results
        print("\n" + "="*60)
        print("INGESTION COMPLETE")
        print("="*60)
        print(f"Total jobs in CSV: {stats['total_jobs']}")
        print(f"Successfully ingested: {stats['successful']}")
        print(f"Failed: {stats['failed']}")
        
        if stats['errors']:
            print(f"\nErrors encountered ({len(stats['errors'])}):")
            for i, error in enumerate(stats['errors'][:10], 1):
                print(f"  {i}. {error}")
            if len(stats['errors']) > 10:
                print(f"  ... and {len(stats['errors']) - 10} more errors")
        
        # Verify data was stored
        print("\n" + "="*60)
        print("VERIFICATION")
        print("="*60)
        
        jobs = db_manager.get_all_jobs()
        print(f"Total jobs in database: {len(jobs)}")
        
        if jobs:
            # Check a sample job
            sample_job = db_manager.get_job_by_id(jobs[0]['job_id'])
            print(f"\nSample job (ID: {sample_job['job_id']}):")
            print(f"  Title: {sample_job['title']}")
            print(f"  Company: {sample_job['company']}")
            print(f"  Skills: {', '.join(sample_job['skills'][:5])}...")
            print(f"  Embedding shape: {sample_job['embedding'].shape if sample_job['embedding'] is not None else 'None'}")
            
            # Verify embeddings
            jobs_with_embeddings = sum(1 for job in jobs if db_manager.get_job_by_id(job['job_id'])['embedding'] is not None)
            print(f"\nJobs with embeddings: {jobs_with_embeddings}/{len(jobs)}")
            
            if jobs_with_embeddings == len(jobs):
                print("✓ All jobs have embeddings stored!")
            else:
                print(f"⚠ Warning: {len(jobs) - jobs_with_embeddings} jobs missing embeddings")
        
        print("\n" + "="*60)
        print("SUCCESS: Ingestion and verification complete!")
        print("="*60)
        
        # Close database connection
        db_manager.close()
        
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}", exc_info=True)
        print(f"\n❌ FATAL ERROR: {str(e)}")
        print("\nPlease ensure:")
        print("  1. PostgreSQL is running")
        print("  2. Database 'hiresight' exists")
        print("  3. Database credentials are correct in config/settings.py")
        print("  4. All required Python packages are installed")
        sys.exit(1)


if __name__ == "__main__":
    main()
