"""
Embedding generation module using Sentence-BERT.

This module provides functionality to generate semantic vector representations
of text using the Sentence-BERT model (all-MiniLM-L6-v2).
"""

import re
import numpy as np
from typing import List, Union
import logging
from sentence_transformers import SentenceTransformer


logger = logging.getLogger(__name__)


class EmbeddingError(Exception):
    """Base exception for embedding generation errors."""
    pass


class ModelLoadError(EmbeddingError):
    """Exception raised when model loading fails."""
    pass


class EmbeddingGenerator:
    """
    Generate semantic embeddings for text using Sentence-BERT.
    
    Uses the all-MiniLM-L6-v2 model which produces 384-dimensional embeddings
    and provides a good balance between speed and quality.
    """
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize the embedding generator with a Sentence-BERT model.
        
        Args:
            model_name: Name of the sentence-transformers model to use.
                       Default is "all-MiniLM-L6-v2" (384 dimensions).
                       
        Raises:
            ModelLoadError: If model loading fails
        """
        self.model_name = model_name
        
        try:
            logger.info(f"Loading Sentence-BERT model: {model_name}")
            self.model = SentenceTransformer(model_name)
            logger.info(f"Successfully loaded model: {model_name}")
        except Exception as e:
            logger.error(f"Failed to load Sentence-BERT model {model_name}: {e}")
            raise ModelLoadError(
                f"Failed to load embedding model '{model_name}'. "
                "Please ensure sentence-transformers is installed and you have internet connectivity."
            ) from e
        
    def _preprocess_text(self, text: str) -> str:
        """
        Preprocess text before embedding generation.
        
        Args:
            text: Raw text to preprocess
            
        Returns:
            Preprocessed text (lowercase, special characters handled)
        """
        # Convert to lowercase
        text = text.lower()
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,!?-]', '', text)
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        return text
    
    def generate_embedding(self, text: str) -> np.ndarray:
        """
        Generate embedding vector for a single text with error handling.
        
        Args:
            text: Job description, resume text, or any text to embed
            
        Returns:
            384-dimensional embedding vector (for all-MiniLM-L6-v2)
            as a numpy array
            
        Raises:
            ValueError: If text is not a string
            EmbeddingError: If embedding generation fails
        """
        # Validate input
        if not isinstance(text, str):
            logger.error(f"Text must be string, got {type(text)}")
            raise ValueError(f"Text must be a string, got {type(text)}")
        
        try:
            # Preprocess the text
            processed_text = self._preprocess_text(text)
            
            # Handle empty text
            if not processed_text:
                logger.warning("Empty text provided for embedding, returning zero vector")
                return np.zeros(self.model.get_sentence_embedding_dimension())
            
            # Generate embedding
            embedding = self.model.encode(processed_text, convert_to_numpy=True)
            
            # Validate embedding shape
            expected_dim = self.model.get_sentence_embedding_dimension()
            if embedding.shape[0] != expected_dim:
                logger.error(f"Unexpected embedding dimension: {embedding.shape[0]}, expected {expected_dim}")
                raise EmbeddingError(
                    f"Generated embedding has unexpected dimension: {embedding.shape[0]}"
                )
            
            return embedding
            
        except (ValueError, EmbeddingError):
            # Re-raise our custom exceptions
            raise
        except Exception as e:
            logger.error(f"Unexpected error generating embedding: {e}")
            raise EmbeddingError(
                f"Failed to generate embedding: {str(e)}"
            ) from e
    
    def generate_batch_embeddings(self, texts: List[str]) -> np.ndarray:
        """
        Generate embeddings for multiple texts efficiently using batch processing.
        
        This is more efficient than calling generate_embedding() multiple times
        as it processes texts in parallel.
        
        Args:
            texts: List of texts to embed
            
        Returns:
            2D numpy array of shape (n_texts, 384) containing embeddings
            
        Raises:
            ValueError: If texts is not a list or contains non-strings
            EmbeddingError: If batch embedding generation fails
        """
        # Validate input
        if not isinstance(texts, list):
            logger.error(f"Texts must be a list, got {type(texts)}")
            raise ValueError(f"Texts must be a list, got {type(texts)}")
        
        if not texts:
            logger.warning("Empty list provided for batch embedding")
            return np.array([]).reshape(0, self.model.get_sentence_embedding_dimension())
        
        # Validate all items are strings
        for i, text in enumerate(texts):
            if not isinstance(text, str):
                logger.error(f"Text at index {i} is not a string: {type(text)}")
                raise ValueError(f"All texts must be strings, found {type(text)} at index {i}")
        
        try:
            # Preprocess all texts
            processed_texts = [self._preprocess_text(text) for text in texts]
            
            # Handle empty texts by replacing with a placeholder
            # (model.encode handles empty strings but we want consistent behavior)
            processed_texts = [text if text else " " for text in processed_texts]
            
            # Generate embeddings in batch
            embeddings = self.model.encode(
                processed_texts,
                convert_to_numpy=True,
                show_progress_bar=len(texts) > 10  # Show progress for large batches
            )
            
            # Validate output shape
            expected_shape = (len(texts), self.model.get_sentence_embedding_dimension())
            if embeddings.shape != expected_shape:
                logger.error(f"Unexpected embedding shape: {embeddings.shape}, expected {expected_shape}")
                raise EmbeddingError(
                    f"Generated embeddings have unexpected shape: {embeddings.shape}"
                )
            
            logger.info(f"Successfully generated {len(texts)} embeddings")
            return embeddings
            
        except (ValueError, EmbeddingError):
            # Re-raise our custom exceptions
            raise
        except Exception as e:
            logger.error(f"Unexpected error generating batch embeddings: {e}")
            raise EmbeddingError(
                f"Failed to generate batch embeddings: {str(e)}"
            ) from e


# Streamlit caching decorator for model loading
try:
    import streamlit as st
    
    @st.cache_resource
    def get_embedding_generator(model_name: str = "all-MiniLM-L6-v2") -> EmbeddingGenerator:
        """
        Get a cached instance of EmbeddingGenerator with error handling.
        
        This function uses Streamlit's cache_resource decorator to ensure
        the model is loaded only once and reused across all sessions.
        This significantly improves performance by avoiding repeated model loading.
        
        Args:
            model_name: Name of the sentence-transformers model
            
        Returns:
            Cached EmbeddingGenerator instance
            
        Raises:
            ModelLoadError: If model loading fails
            
        Requirements: 7.1 - Load ML models once using caching mechanisms
        """
        try:
            return EmbeddingGenerator(model_name)
        except ModelLoadError:
            # Re-raise model load errors
            raise
        except Exception as e:
            logger.error(f"Unexpected error creating embedding generator: {e}")
            raise ModelLoadError(
                f"Failed to initialize embedding generator: {str(e)}"
            ) from e
    
except ImportError:
    # Streamlit not available (e.g., in tests), provide fallback
    def get_embedding_generator(model_name: str = "all-MiniLM-L6-v2") -> EmbeddingGenerator:
        """
        Get an instance of EmbeddingGenerator (non-cached fallback).
        
        Args:
            model_name: Name of the sentence-transformers model
            
        Returns:
            EmbeddingGenerator instance
            
        Raises:
            ModelLoadError: If model loading fails
        """
        try:
            return EmbeddingGenerator(model_name)
        except ModelLoadError:
            # Re-raise model load errors
            raise
        except Exception as e:
            logger.error(f"Unexpected error creating embedding generator: {e}")
            raise ModelLoadError(
                f"Failed to initialize embedding generator: {str(e)}"
            ) from e
