"""
Database manager for HireSight platform.
Handles PostgreSQL connection, schema creation, and data operations.
"""

import psycopg2
from psycopg2 import pool, sql
from psycopg2.extras import execute_values
import numpy as np
from typing import Dict, List, Optional, Any
import logging
from contextlib import contextmanager
from functools import lru_cache
import hashlib
import json

from config.settings import settings


logger = logging.getLogger(__name__)


class DatabaseError(Exception):
    """Base exception for database errors."""
    pass


class DatabaseConnectionError(DatabaseError):
    """Exception raised when database connection fails."""
    pass


class DatabaseQueryError(DatabaseError):
    """Exception raised when database query fails."""
    pass


class DatabaseManager:
    """
    Manages database connections and operations for HireSight.
    
    Implements connection pooling for efficient resource management
    and provides methods for job and embedding storage/retrieval.
    Includes query result caching to reduce repeated database queries.
    """
    
    def __init__(self, connection_params: Optional[Dict[str, Any]] = None):
        """
        Initialize database manager with connection pooling.
        
        Args:
            connection_params: Optional database connection parameters.
                             If None, uses settings from config.
        """
        if connection_params is None:
            connection_params = settings.get_database_connection_params()
        
        self.connection_params = connection_params
        self._connection_pool = None
        self._query_cache = {}  # In-memory cache for query results
        self._cache_ttl = 300  # Cache TTL in seconds (5 minutes)
        self._initialize_pool()
    
    def _initialize_pool(self):
        """Initialize connection pool with retry logic and detailed error handling."""
        max_retries = 3
        retry_delay = 2  # seconds
        
        for attempt in range(max_retries):
            try:
                self._connection_pool = psycopg2.pool.SimpleConnectionPool(
                    minconn=1,
                    maxconn=10,
                    **self.connection_params
                )
                logger.info("Database connection pool initialized successfully")
                return
                
            except psycopg2.OperationalError as e:
                logger.warning(f"Database connection attempt {attempt + 1}/{max_retries} failed: {e}")
                if attempt < max_retries - 1:
                    import time
                    time.sleep(retry_delay)
                else:
                    logger.error(f"Failed to connect to database after {max_retries} attempts")
                    raise DatabaseConnectionError(
                        f"Could not connect to database at {self.connection_params.get('host')}:"
                        f"{self.connection_params.get('port')}. "
                        "Please check your database configuration and ensure the database is running."
                    ) from e
                    
            except psycopg2.Error as e:
                logger.error(f"Database error during pool initialization: {e}")
                raise DatabaseError(
                    f"Database initialization error: {str(e)}. "
                    "Please check your database credentials and configuration."
                ) from e
                
            except Exception as e:
                logger.error(f"Unexpected error during pool initialization: {e}")
                raise DatabaseError(
                    f"Unexpected database error: {str(e)}"
                ) from e
    
    @contextmanager
    def get_connection(self):
        """
        Context manager for getting database connections from pool with error handling.
        
        Yields:
            psycopg2 connection object
            
        Raises:
            DatabaseConnectionError: If connection cannot be obtained
            DatabaseError: For other database errors
        """
        conn = None
        try:
            if not self._connection_pool:
                logger.error("Connection pool not initialized")
                raise DatabaseConnectionError(
                    "Database connection pool not initialized. "
                    "Please restart the application."
                )
            
            conn = self._connection_pool.getconn()
            
            if conn is None:
                logger.error("Failed to get connection from pool")
                raise DatabaseConnectionError(
                    "Could not obtain database connection. "
                    "All connections may be in use."
                )
            
            yield conn
            
        except psycopg2.OperationalError as e:
            if conn:
                conn.rollback()
            logger.error(f"Database operational error: {e}")
            raise DatabaseConnectionError(
                "Lost connection to database. Please try again."
            ) from e
            
        except psycopg2.Error as e:
            if conn:
                conn.rollback()
            logger.error(f"Database error: {e}")
            raise DatabaseError(
                f"Database error occurred: {str(e)}"
            ) from e
            
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Unexpected error with database connection: {e}")
            raise DatabaseError(
                f"Unexpected database error: {str(e)}"
            ) from e
            
        finally:
            if conn:
                try:
                    self._connection_pool.putconn(conn)
                except Exception as e:
                    logger.error(f"Error returning connection to pool: {e}")
    
    def create_tables(self):
        """
        Create jobs and job_embeddings tables with proper schema and indexes.
        
        Creates:
            - jobs table: Stores job metadata
            - job_embeddings table: Stores precomputed embeddings
            - Indexes on jobs(title) and jobs(company)
            
        Raises:
            DatabaseError: If table creation fails
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    # Create jobs table
                    cursor.execute("""
                    CREATE TABLE IF NOT EXISTS jobs (
                        job_id SERIAL PRIMARY KEY,
                        title VARCHAR(255) NOT NULL,
                        company VARCHAR(255) NOT NULL,
                        location VARCHAR(255),
                        experience VARCHAR(100),
                        skills TEXT[],
                        salary_min INTEGER,
                        salary_max INTEGER,
                        description TEXT,
                        external_url TEXT NOT NULL,
                        job_type VARCHAR(50) DEFAULT 'job',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                    """)
                    
                    # Create job_embeddings table
                    cursor.execute("""
                    CREATE TABLE IF NOT EXISTS job_embeddings (
                        job_id INTEGER PRIMARY KEY REFERENCES jobs(job_id) ON DELETE CASCADE,
                        embedding FLOAT8[],
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                    """)
                    
                    # Create indexes on jobs table
                    cursor.execute("""
                        CREATE INDEX IF NOT EXISTS idx_jobs_title 
                        ON jobs(title)
                    """)
                    
                    cursor.execute("""
                        CREATE INDEX IF NOT EXISTS idx_jobs_company 
                        ON jobs(company)
                    """)
                    
                    conn.commit()
                    logger.info("Database tables and indexes created successfully")
                    
        except (DatabaseConnectionError, DatabaseError):
            # Re-raise our custom exceptions
            raise
        except Exception as e:
            logger.error(f"Unexpected error creating tables: {e}")
            raise DatabaseError(
                f"Failed to create database tables: {str(e)}"
            ) from e
    
    def insert_job(self, job_data: Dict[str, Any]) -> int:
        """
        Insert a job record into the database with validation.
        
        Args:
            job_data: Dictionary containing job fields:
                - title (str): Job title (required)
                - company (str): Company name (required)
                - location (str): Job location
                - experience (str): Experience requirements
                - skills (List[str]): List of required skills
                - salary_min (int, optional): Minimum salary
                - salary_max (int, optional): Maximum salary
                - description (str): Job description
                - external_url (str): External application URL (required)
        
        Returns:
            int: The job_id of the inserted job
            
        Raises:
            ValueError: If required fields are missing
            DatabaseError: If insertion fails
        """
        # Validate required fields
        required_fields = ['title', 'company', 'external_url']
        missing_fields = [field for field in required_fields if not job_data.get(field)]
        
        if missing_fields:
            logger.error(f"Missing required fields for job insertion: {missing_fields}")
            raise ValueError(
                f"Missing required fields: {', '.join(missing_fields)}"
            )
        
        # Validate external URL format
        external_url = job_data.get('external_url', '')
        if not self._validate_url(external_url):
            logger.warning(f"Invalid external URL format: {external_url}")
            # Don't fail, but log the warning
        
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        INSERT INTO jobs 
                        (title, company, location, experience, skills, 
                         salary_min, salary_max, description, external_url, job_type)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        RETURNING job_id
                    """, (
                        job_data.get('title'),
                        job_data.get('company'),
                        job_data.get('location'),
                        job_data.get('experience'),
                        job_data.get('skills', []),
                        job_data.get('salary_min'),
                        job_data.get('salary_max'),
                        job_data.get('description'),
                        job_data.get('external_url'),
                        job_data.get('job_type', 'job')
                    ))
                    
                    job_id = cursor.fetchone()[0]
                    conn.commit()
                    logger.info(f"Inserted job with ID: {job_id}")
                    return job_id
                    
        except (DatabaseConnectionError, DatabaseError):
            # Re-raise our custom exceptions
            raise
        except psycopg2.IntegrityError as e:
            logger.error(f"Integrity error inserting job: {e}")
            raise DatabaseError(
                "Failed to insert job due to data integrity violation. "
                "Please check that all data is valid."
            ) from e
        except Exception as e:
            logger.error(f"Unexpected error inserting job: {e}")
            raise DatabaseError(
                f"Failed to insert job: {str(e)}"
            ) from e
    
    def insert_job_embedding(self, job_id: int, embedding: np.ndarray):
        """
        Store precomputed embedding for a job with validation.
        
        Args:
            job_id: ID of the job
            embedding: Numpy array containing the embedding vector
            
        Raises:
            ValueError: If job_id or embedding is invalid
            DatabaseError: If insertion fails
        """
        # Validate inputs
        if not isinstance(job_id, int) or job_id <= 0:
            logger.error(f"Invalid job_id: {job_id}")
            raise ValueError(f"Invalid job_id: {job_id}")
        
        if not isinstance(embedding, np.ndarray):
            logger.error(f"Embedding must be numpy array, got {type(embedding)}")
            raise ValueError("Embedding must be a numpy array")
        
        if embedding.size == 0:
            logger.error("Empty embedding provided")
            raise ValueError("Embedding cannot be empty")
        
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    # Convert numpy array to list for PostgreSQL
                    embedding_list = embedding.tolist()
                    
                    cursor.execute("""
                        INSERT INTO job_embeddings (job_id, embedding)
                        VALUES (%s, %s)
                        ON CONFLICT (job_id) 
                        DO UPDATE SET embedding = EXCLUDED.embedding,
                                      created_at = CURRENT_TIMESTAMP
                    """, (job_id, embedding_list))
                    
                    conn.commit()
                    logger.info(f"Inserted embedding for job ID: {job_id}")
                    
        except (DatabaseConnectionError, DatabaseError):
            # Re-raise our custom exceptions
            raise
        except psycopg2.IntegrityError as e:
            logger.error(f"Integrity error inserting embedding for job {job_id}: {e}")
            raise DatabaseError(
                f"Failed to insert embedding: job_id {job_id} may not exist"
            ) from e
        except Exception as e:
            logger.error(f"Unexpected error inserting embedding for job {job_id}: {e}")
            raise DatabaseError(
                f"Failed to insert embedding: {str(e)}"
            ) from e
    
    def get_all_jobs(self, use_cache: bool = True) -> List[Dict[str, Any]]:
        """
        Retrieve all jobs with metadata.
        
        Implements query result caching to reduce repeated database queries.
        Cache is invalidated after TTL expires or when explicitly disabled.
        
        Args:
            use_cache: Whether to use cached results (default: True)
        
        Returns:
            List of dictionaries containing job data
            
        Raises:
            DatabaseError: If query fails
            
        Requirements: 7.3 - Cache database query results
        """
        cache_key = "get_all_jobs"
        
        # Check cache if enabled
        if use_cache and cache_key in self._query_cache:
            cached_data, timestamp = self._query_cache[cache_key]
            import time
            if time.time() - timestamp < self._cache_ttl:
                logger.info(f"Retrieved {len(cached_data)} jobs from cache")
                return cached_data
        
        # Query database
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        SELECT job_id, title, company, location, experience,
                               skills, salary_min, salary_max, description,
                               external_url, created_at
                        FROM jobs
                        ORDER BY created_at DESC
                    """)
                    
                    columns = [desc[0] for desc in cursor.description]
                    jobs = []
                    
                    for row in cursor.fetchall():
                        job = dict(zip(columns, row))
                        jobs.append(job)
                    
                    logger.info(f"Retrieved {len(jobs)} jobs from database")
                    
                    # Cache the results
                    if use_cache:
                        import time
                        self._query_cache[cache_key] = (jobs, time.time())
                    
                    return jobs
                    
        except (DatabaseConnectionError, DatabaseError):
            # Re-raise our custom exceptions
            raise
        except Exception as e:
            logger.error(f"Unexpected error retrieving jobs: {e}")
            raise DatabaseQueryError(
                "Failed to retrieve job listings. Please try again."
            ) from e
    
    def get_job_by_id(self, job_id: int, use_cache: bool = True) -> Optional[Dict[str, Any]]:
        """
        Retrieve specific job with its embedding.
        
        Implements query result caching for individual job lookups.
        
        Args:
            job_id: ID of the job to retrieve
            use_cache: Whether to use cached results (default: True)
        
        Returns:
            Dictionary containing job data and embedding, or None if not found
            
        Raises:
            ValueError: If job_id is invalid
            DatabaseError: If query fails
            
        Requirements: 7.3 - Cache database query results
        """
        # Validate job_id
        if not isinstance(job_id, int) or job_id <= 0:
            logger.error(f"Invalid job_id: {job_id}")
            raise ValueError(f"Invalid job_id: {job_id}")
        
        cache_key = f"get_job_by_id_{job_id}"
        
        # Check cache if enabled
        if use_cache and cache_key in self._query_cache:
            cached_data, timestamp = self._query_cache[cache_key]
            import time
            if time.time() - timestamp < self._cache_ttl:
                logger.info(f"Retrieved job ID {job_id} from cache")
                return cached_data
        
        # Query database
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        SELECT j.job_id, j.title, j.company, j.location, j.experience,
                               j.skills, j.salary_min, j.salary_max, j.description,
                               j.external_url, j.created_at, je.embedding
                        FROM jobs j
                        LEFT JOIN job_embeddings je ON j.job_id = je.job_id
                        WHERE j.job_id = %s
                    """, (job_id,))
                    
                    row = cursor.fetchone()
                    
                    if row is None:
                        logger.warning(f"Job with ID {job_id} not found")
                        return None
                    
                    columns = [desc[0] for desc in cursor.description]
                    job = dict(zip(columns, row))
                    
                    # Convert embedding list back to numpy array
                    if job['embedding'] is not None:
                        job['embedding'] = np.array(job['embedding'])
                    
                    logger.info(f"Retrieved job ID {job_id} from database")
                    
                    # Cache the results
                    if use_cache:
                        import time
                        self._query_cache[cache_key] = (job, time.time())
                    
                    return job
                    
        except (DatabaseConnectionError, DatabaseError):
            # Re-raise our custom exceptions
            raise
        except Exception as e:
            logger.error(f"Unexpected error retrieving job {job_id}: {e}")
            raise DatabaseQueryError(
                f"Failed to retrieve job details. Please try again."
            ) from e
    
    def get_all_skills(self, use_cache: bool = True) -> List[str]:
        """
        Get all unique skills across all jobs for market insights.
        
        Implements query result caching for skill aggregation.
        
        Args:
            use_cache: Whether to use cached results (default: True)
        
        Returns:
            List of unique skill strings
            
        Raises:
            DatabaseError: If query fails
            
        Requirements: 7.3 - Cache database query results
        """
        cache_key = "get_all_skills"
        
        # Check cache if enabled
        if use_cache and cache_key in self._query_cache:
            cached_data, timestamp = self._query_cache[cache_key]
            import time
            if time.time() - timestamp < self._cache_ttl:
                logger.info(f"Retrieved {len(cached_data)} unique skills from cache")
                return cached_data
        
        # Query database
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute("""
                        SELECT DISTINCT UNNEST(skills) as skill
                        FROM jobs
                        WHERE skills IS NOT NULL
                        ORDER BY skill
                    """)
                    
                    skills = [row[0] for row in cursor.fetchall()]
                    logger.info(f"Retrieved {len(skills)} unique skills from database")
                    
                    # Cache the results
                    if use_cache:
                        import time
                        self._query_cache[cache_key] = (skills, time.time())
                    
                    return skills
                    
        except (DatabaseConnectionError, DatabaseError):
            # Re-raise our custom exceptions
            raise
        except Exception as e:
            logger.error(f"Unexpected error retrieving skills: {e}")
            raise DatabaseQueryError(
                "Failed to retrieve skills data. Please try again."
            ) from e
    
    def _validate_url(self, url: str) -> bool:
        """
        Validate URL format.
        
        Args:
            url: URL string to validate
            
        Returns:
            True if URL appears valid, False otherwise
        """
        if not url or not isinstance(url, str):
            return False
        
        url = url.strip()
        
        # Basic URL validation
        if not url.startswith(('http://', 'https://')):
            return False
        
        # Check for minimum length and basic structure
        if len(url) < 10 or '.' not in url:
            return False
        
        return True
    
    def clear_cache(self):
        """
        Clear all cached query results.
        
        Useful when data has been updated and cache needs to be invalidated.
        """
        self._query_cache.clear()
        logger.info("Query cache cleared")
    
    def close(self):
        """Close all connections in the pool and clear cache."""
        if self._connection_pool:
            self._connection_pool.closeall()
            logger.info("Database connection pool closed")
        self.clear_cache()

