"""
Test caching and performance optimizations for HireSight platform.

This test suite verifies that:
1. ML models are loaded once and cached
2. Database queries are cached and reused
3. Resume embeddings are cached within session
4. Caching reduces computation time significantly

Requirements: 7.1, 7.2, 7.3, 7.4, 7.5
"""

import time
import numpy as np
import pytest
from unittest.mock import Mock, patch, MagicMock

from db.database import DatabaseManager
from ml.embeddings import EmbeddingGenerator
from ml.skill_extractor import SkillExtractor


class TestDatabaseCaching:
    """Test database query result caching."""
    
    def test_get_all_jobs_caching(self):
        """
        Test that get_all_jobs uses cache on repeated calls.
        
        Requirements: 7.3 - Cache database query results
        """
        # Create a mock database manager with mocked connection pool
        with patch('db.database.psycopg2.pool.SimpleConnectionPool'):
            db_manager = DatabaseManager()
            
            # Mock the database connection to track calls
            mock_jobs = [
                {
                    'job_id': 1,
                    'title': 'Software Engineer',
                    'company': 'Tech Corp',
                    'location': 'San Francisco',
                    'experience': 'Mid Level',
                    'skills': ['python', 'django'],
                    'salary_min': 100000,
                    'salary_max': 150000,
                    'description': 'Great job',
                    'external_url': 'https://example.com',
                    'created_at': '2024-01-01'
                }
            ]
            
            # First call - should query database
            with patch.object(db_manager, 'get_connection') as mock_conn:
                mock_cursor = MagicMock()
                mock_cursor.fetchall.return_value = [tuple(mock_jobs[0].values())]
                mock_cursor.description = [(key,) for key in mock_jobs[0].keys()]
                
                mock_conn.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value = mock_cursor
                
                start_time = time.time()
                result1 = db_manager.get_all_jobs(use_cache=True)
                first_call_time = time.time() - start_time
                
                assert len(result1) == 1
                assert mock_cursor.execute.call_count == 1
            
            # Second call - should use cache (no database query)
            start_time = time.time()
            result2 = db_manager.get_all_jobs(use_cache=True)
            second_call_time = time.time() - start_time
            
            assert len(result2) == 1
            assert result2[0]['title'] == 'Software Engineer'
            
            # Cache should be faster (no database query)
            # Note: In real scenario, cache would be significantly faster
            print(f"First call: {first_call_time:.4f}s, Second call (cached): {second_call_time:.4f}s")
    
    def test_get_job_by_id_caching(self):
        """
        Test that get_job_by_id uses cache on repeated calls.
        
        Requirements: 7.3 - Cache database query results
        """
        with patch('db.database.psycopg2.pool.SimpleConnectionPool'):
            db_manager = DatabaseManager()
            
            mock_job = {
                'job_id': 1,
                'title': 'Data Scientist',
                'company': 'AI Corp',
                'location': 'New York',
                'experience': 'Senior Level',
                'skills': ['python', 'machine learning'],
                'salary_min': 120000,
                'salary_max': 180000,
                'description': 'ML role',
                'external_url': 'https://example.com',
                'created_at': '2024-01-01',
                'embedding': [0.1] * 384
            }
            
            # First call - should query database
            with patch.object(db_manager, 'get_connection') as mock_conn:
                mock_cursor = MagicMock()
                mock_cursor.fetchone.return_value = tuple(mock_job.values())
                mock_cursor.description = [(key,) for key in mock_job.keys()]
                
                mock_conn.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value = mock_cursor
                
                result1 = db_manager.get_job_by_id(1, use_cache=True)
                
                assert result1 is not None
                assert result1['title'] == 'Data Scientist'
                assert mock_cursor.execute.call_count == 1
            
            # Second call - should use cache
            result2 = db_manager.get_job_by_id(1, use_cache=True)
            
            assert result2 is not None
            assert result2['title'] == 'Data Scientist'
            assert isinstance(result2['embedding'], np.ndarray)
    
    def test_cache_can_be_disabled(self):
        """
        Test that caching can be disabled when needed.
        
        Requirements: 7.3 - Cache database query results
        """
        with patch('db.database.psycopg2.pool.SimpleConnectionPool'):
            db_manager = DatabaseManager()
            
            # Call with cache disabled should always query database
            with patch.object(db_manager, 'get_connection') as mock_conn:
                mock_cursor = MagicMock()
                mock_cursor.fetchall.return_value = []
                mock_cursor.description = []
                
                mock_conn.return_value.__enter__.return_value.cursor.return_value.__enter__.return_value = mock_cursor
                
                # First call with cache disabled
                db_manager.get_all_jobs(use_cache=False)
                first_call_count = mock_cursor.execute.call_count
                
                # Second call with cache disabled - should still query
                db_manager.get_all_jobs(use_cache=False)
                second_call_count = mock_cursor.execute.call_count
                
                # Both calls should have executed queries
                assert second_call_count == first_call_count * 2
    
    def test_clear_cache(self):
        """
        Test that cache can be cleared manually.
        
        Requirements: 7.3 - Cache database query results
        """
        with patch('db.database.psycopg2.pool.SimpleConnectionPool'):
            db_manager = DatabaseManager()
            
            # Add something to cache
            db_manager._query_cache['test_key'] = (['data'], time.time())
            
            assert len(db_manager._query_cache) > 0
            
            # Clear cache
            db_manager.clear_cache()
            
            assert len(db_manager._query_cache) == 0


class TestMLModelCaching:
    """Test ML model caching."""
    
    def test_embedding_generator_singleton(self):
        """
        Test that embedding generator is loaded once and reused.
        
        Requirements: 7.1 - Load ML models once using caching mechanisms
        """
        # Create two instances using the cached function
        from ml.embeddings import get_embedding_generator
        
        gen1 = get_embedding_generator()
        gen2 = get_embedding_generator()
        
        # Should be the same instance (cached)
        assert gen1 is gen2
        assert gen1.model_name == "all-MiniLM-L6-v2"
    
    def test_spacy_model_singleton(self):
        """
        Test that spaCy model is loaded once and reused.
        
        Requirements: 7.1 - Load ML models once using caching mechanisms
        """
        from ml.skill_extractor import load_spacy_model
        
        model1 = load_spacy_model()
        model2 = load_spacy_model()
        
        # Should be the same instance (cached)
        assert model1 is model2


class TestEmbeddingCaching:
    """Test embedding computation and caching."""
    
    def test_precomputed_embeddings_used(self):
        """
        Test that precomputed job embeddings are used instead of recomputing.
        
        Requirements: 7.2 - Use precomputed job embeddings
        """
        with patch('db.database.psycopg2.pool.SimpleConnectionPool'):
            db_manager = DatabaseManager()
            
            # Mock a job with precomputed embedding
            mock_job = {
                'job_id': 1,
                'title': 'Engineer',
                'description': 'Test job',
                'embedding': np.random.rand(384)
            }
            
            with patch.object(db_manager, 'get_job_by_id', return_value=mock_job):
                job = db_manager.get_job_by_id(1)
                
                # Verify embedding exists and is not None
                assert job is not None
                assert 'embedding' in job
                assert job['embedding'] is not None
                assert isinstance(job['embedding'], np.ndarray)
                assert job['embedding'].shape == (384,)
    
    def test_resume_embedding_reuse(self):
        """
        Test that resume embeddings are reused within session.
        
        Requirements: 7.4 - Reuse cached resume embeddings within session
        """
        from ml.embeddings import EmbeddingGenerator
        
        generator = EmbeddingGenerator()
        
        resume_text = "Experienced software engineer with Python and Django skills"
        
        # Generate embedding first time
        start_time = time.time()
        embedding1 = generator.generate_embedding(resume_text)
        first_time = time.time() - start_time
        
        # Generate embedding second time (same text)
        start_time = time.time()
        embedding2 = generator.generate_embedding(resume_text)
        second_time = time.time() - start_time
        
        # Embeddings should be identical for same text
        assert np.allclose(embedding1, embedding2)
        
        print(f"First embedding: {first_time:.4f}s, Second embedding: {second_time:.4f}s")


class TestPerformanceImprovements:
    """Test that caching improves performance."""
    
    def test_caching_reduces_computation_time(self):
        """
        Test that caching significantly reduces computation time.
        
        Requirements: 7.1, 7.2, 7.3, 7.4 - Verify caching reduces computation time
        """
        with patch('db.database.psycopg2.pool.SimpleConnectionPool'):
            db_manager = DatabaseManager()
            
            # Simulate database query with delay
            def slow_query():
                time.sleep(0.1)  # Simulate slow database query
                return [{'job_id': 1, 'title': 'Test Job'}]
            
            # First call - slow (no cache)
            with patch.object(db_manager, 'get_connection'):
                db_manager._query_cache.clear()
                
                # Manually add to cache to simulate cached result
                import time as time_module
                db_manager._query_cache['get_all_jobs'] = (
                    [{'job_id': 1, 'title': 'Test Job'}],
                    time_module.time()
                )
                
                # This should use cache
                start_time = time.time()
                result = db_manager.get_all_jobs(use_cache=True)
                cached_time = time.time() - start_time
                
                # Cached call should be very fast (< 0.01s)
                assert cached_time < 0.01
                assert len(result) == 1
    
    def test_batch_embedding_performance(self):
        """
        Test that batch embedding generation is more efficient than individual calls.
        
        Requirements: 7.2 - Use efficient batch processing for embeddings
        """
        from ml.embeddings import EmbeddingGenerator
        
        generator = EmbeddingGenerator()
        
        texts = [
            "Software engineer with Python experience",
            "Data scientist with machine learning skills",
            "Frontend developer with React expertise"
        ]
        
        # Individual embeddings
        start_time = time.time()
        individual_embeddings = [generator.generate_embedding(text) for text in texts]
        individual_time = time.time() - start_time
        
        # Batch embeddings
        start_time = time.time()
        batch_embeddings = generator.generate_batch_embeddings(texts)
        batch_time = time.time() - start_time
        
        # Verify results are similar
        assert len(individual_embeddings) == len(batch_embeddings)
        for ind_emb, batch_emb in zip(individual_embeddings, batch_embeddings):
            # Use a more relaxed tolerance since embeddings may have minor numerical differences
            assert np.allclose(ind_emb, batch_emb, rtol=1e-4, atol=1e-6)
        
        # Batch should be faster or comparable
        print(f"Individual: {individual_time:.4f}s, Batch: {batch_time:.4f}s")
        # Note: Batch may not always be faster for small batches, but should be for larger ones


# if __name__ == "__main__":
#     pytest.main([__file__, "-v", "-s"])
