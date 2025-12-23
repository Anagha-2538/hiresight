"""
Job ingestion pipeline for HireSight platform.

This module handles loading job data from CSV files, extracting skills,
generating embeddings, and storing everything in the database.
"""

import pandas as pd
import numpy as np
from typing import Optional, Dict, Any
import logging
from pathlib import Path

from db.database import DatabaseManager
from ml.skill_extractor import SkillExtractor
from ml.embeddings import EmbeddingGenerator


logger = logging.getLogger(__name__)


def ingest_jobs_from_csv(
    csv_path: str,
    db_manager: DatabaseManager,
    skill_extractor: SkillExtractor,
    embedding_generator: EmbeddingGenerator,
    batch_size: int = 32
) -> Dict[str, Any]:
    """
    Load jobs from CSV, process, and store in database.
    
    This function:
    1. Reads job data from CSV file
    2. Extracts skills from each job description
    3. Generates embeddings in batches for efficiency
    4. Stores jobs and embeddings in the database
    
    CSV columns expected:
        - title: Job title (required)
        - company: Company name (required)
        - location: Job location (optional)
        - experience: Experience requirements (optional)
        - description: Job description (required)
        - salary_min: Minimum salary (optional)
        - salary_max: Maximum salary (optional)
        - external_url: External application URL (required)
    
    Args:
        csv_path: Path to the CSV file containing job data
        db_manager: DatabaseManager instance for database operations
        skill_extractor: SkillExtractor instance for skill extraction
        embedding_generator: EmbeddingGenerator instance for embeddings
        batch_size: Number of jobs to process in each batch (default: 32)
    
    Returns:
        Dictionary with ingestion statistics:
            - total_jobs: Total number of jobs in CSV
            - successful: Number of successfully ingested jobs
            - failed: Number of failed jobs
            - errors: List of error messages
    
    Raises:
        FileNotFoundError: If CSV file doesn't exist
        ValueError: If CSV is missing required columns
    """
    # Validate CSV file exists
    csv_file = Path(csv_path)
    if not csv_file.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")
    
    logger.info(f"Starting job ingestion from {csv_path}")
    
    # Initialize statistics
    stats = {
        "total_jobs": 0,
        "successful": 0,
        "failed": 0,
        "errors": []
    }
    
    try:
        # Read CSV file
        df = pd.read_csv(csv_path)
        stats["total_jobs"] = len(df)
        
        logger.info(f"Loaded {len(df)} jobs from CSV")
        
        # Validate required columns
        required_columns = ["title", "company", "description", "external_url"]
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            raise ValueError(
                f"CSV missing required columns: {', '.join(missing_columns)}"
            )
        
        # Handle missing data
        # Fill optional string columns with empty strings
        optional_string_columns = ["location", "experience"]
        for col in optional_string_columns:
            if col in df.columns:
                df[col] = df[col].fillna("")
        
        # Fill optional numeric columns with None
        optional_numeric_columns = ["salary_min", "salary_max"]
        for col in optional_numeric_columns:
            if col in df.columns:
                df[col] = df[col].where(pd.notna(df[col]), None)
        
        # Process jobs in batches for efficient embedding generation
        job_ids = []
        descriptions = []
        job_data_list = []
        
        for idx, row in df.iterrows():
            try:
                # Validate required fields are not empty
                if pd.isna(row["title"]) or not str(row["title"]).strip():
                    error_msg = f"Row {idx}: Missing or empty title"
                    logger.warning(error_msg)
                    stats["errors"].append(error_msg)
                    stats["failed"] += 1
                    continue
                
                if pd.isna(row["company"]) or not str(row["company"]).strip():
                    error_msg = f"Row {idx}: Missing or empty company"
                    logger.warning(error_msg)
                    stats["errors"].append(error_msg)
                    stats["failed"] += 1
                    continue
                
                if pd.isna(row["description"]) or not str(row["description"]).strip():
                    error_msg = f"Row {idx}: Missing or empty description"
                    logger.warning(error_msg)
                    stats["errors"].append(error_msg)
                    stats["failed"] += 1
                    continue
                
                if pd.isna(row["external_url"]) or not str(row["external_url"]).strip():
                    error_msg = f"Row {idx}: Missing or empty external_url"
                    logger.warning(error_msg)
                    stats["errors"].append(error_msg)
                    stats["failed"] += 1
                    continue
                
                # Extract skills from job description
                description = str(row["description"])
                skills = skill_extractor.extract_skills(description)
                
                # Prepare job data
                job_data = {
                    "title": str(row["title"]).strip(),
                    "company": str(row["company"]).strip(),
                    "location": str(row.get("location", "")).strip() or None,
                    "experience": str(row.get("experience", "")).strip() or None,
                    "skills": skills,
                    "salary_min": row.get("salary_min"),
                    "salary_max": row.get("salary_max"),
                    "description": description,
                    "external_url": str(row["external_url"]).strip()
                }
                
                # Insert job into database
                job_id = db_manager.insert_job(job_data)
                
                # Store for batch embedding generation
                job_ids.append(job_id)
                descriptions.append(description)
                job_data_list.append(job_data)
                
                # Process batch when it reaches batch_size
                if len(descriptions) >= batch_size:
                    _process_embedding_batch(
                        job_ids, descriptions, db_manager, embedding_generator
                    )
                    stats["successful"] += len(job_ids)
                    
                    # Clear batch
                    job_ids = []
                    descriptions = []
                    job_data_list = []
                
            except Exception as e:
                error_msg = f"Row {idx}: Error processing job - {str(e)}"
                logger.error(error_msg)
                stats["errors"].append(error_msg)
                stats["failed"] += 1
        
        # Process remaining jobs in final batch
        if job_ids:
            _process_embedding_batch(
                job_ids, descriptions, db_manager, embedding_generator
            )
            stats["successful"] += len(job_ids)
        
        logger.info(
            f"Ingestion complete: {stats['successful']} successful, "
            f"{stats['failed']} failed out of {stats['total_jobs']} total"
        )
        
        return stats
    
    except Exception as e:
        error_msg = f"Fatal error during ingestion: {str(e)}"
        logger.error(error_msg)
        stats["errors"].append(error_msg)
        raise


def _process_embedding_batch(
    job_ids: list,
    descriptions: list,
    db_manager: DatabaseManager,
    embedding_generator: EmbeddingGenerator
):
    """
    Process a batch of job descriptions to generate and store embeddings.
    
    Args:
        job_ids: List of job IDs
        descriptions: List of job descriptions
        db_manager: DatabaseManager instance
        embedding_generator: EmbeddingGenerator instance
    """
    try:
        # Generate embeddings in batch (more efficient)
        embeddings = embedding_generator.generate_batch_embeddings(descriptions)
        
        # Store embeddings in database
        for job_id, embedding in zip(job_ids, embeddings):
            db_manager.insert_job_embedding(job_id, embedding)
        
        logger.info(f"Processed batch of {len(job_ids)} job embeddings")
    
    except Exception as e:
        logger.error(f"Error processing embedding batch: {str(e)}")
        # Try to process individually to identify problematic jobs
        for job_id, description in zip(job_ids, descriptions):
            try:
                embedding = embedding_generator.generate_embedding(description)
                db_manager.insert_job_embedding(job_id, embedding)
            except Exception as individual_error:
                logger.error(
                    f"Failed to generate embedding for job {job_id}: "
                    f"{str(individual_error)}"
                )


if __name__ == "__main__":
    """
    Example usage for testing the ingestion pipeline.
    """
    import sys
    
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Check command line arguments
    if len(sys.argv) < 2:
        print("Usage: python ingest_jobs.py <path_to_csv>")
        sys.exit(1)
    
    csv_path = sys.argv[1]
    
    # Initialize components
    from config.settings import settings
    
    db_manager = DatabaseManager()
    db_manager.create_tables()
    
    skill_extractor = SkillExtractor(settings.SPACY_MODEL)
    embedding_generator = EmbeddingGenerator(settings.SENTENCE_TRANSFORMER_MODEL)
    
    # Run ingestion
    try:
        stats = ingest_jobs_from_csv(
            csv_path=csv_path,
            db_manager=db_manager,
            skill_extractor=skill_extractor,
            embedding_generator=embedding_generator,
            batch_size=settings.BATCH_SIZE
        )
        
        print("\n" + "="*50)
        print("INGESTION COMPLETE")
        print("="*50)
        print(f"Total jobs: {stats['total_jobs']}")
        print(f"Successful: {stats['successful']}")
        print(f"Failed: {stats['failed']}")
        
        if stats['errors']:
            print(f"\nErrors ({len(stats['errors'])}):")
            for error in stats['errors'][:10]:  # Show first 10 errors
                print(f"  - {error}")
            if len(stats['errors']) > 10:
                print(f"  ... and {len(stats['errors']) - 10} more errors")
        
    except Exception as e:
        print(f"\nFATAL ERROR: {str(e)}")
        sys.exit(1)
    finally:
        db_manager.close()
