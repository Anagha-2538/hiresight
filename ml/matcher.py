"""
Resume-Job matching module for computing similarity scores and identifying skill gaps.

This module provides functionality to:
1. Compute match scores between resumes and jobs using cosine similarity
2. Identify matched and missing skills between resume and job requirements
3. Apply fuzzy matching for skill comparison
"""

import numpy as np
from typing import Dict, List, Tuple
import logging
from sklearn.metrics.pairwise import cosine_similarity
from difflib import SequenceMatcher

from ml.skill_extractor import SkillExtractor
from ml.embeddings import EmbeddingGenerator


logger = logging.getLogger(__name__)


class MatchingError(Exception):
    """Base exception for matching errors."""
    pass


class ResumeJobMatcher:
    """
    Compute resume-job match scores and identify skill gaps.
    
    This class combines embedding-based semantic similarity with
    skill-based matching to provide comprehensive match analysis.
    """
    
    def __init__(self, skill_extractor: SkillExtractor, 
                 embedding_generator: EmbeddingGenerator):
        """
        Initialize the matcher with skill extractor and embedding generator.
        
        Args:
            skill_extractor: SkillExtractor instance for extracting skills
            embedding_generator: EmbeddingGenerator instance for computing embeddings
        """
        self.skill_extractor = skill_extractor
        self.embedding_generator = embedding_generator
        
    def compute_match_score(self, resume_embedding: np.ndarray, 
                           job_embedding: np.ndarray) -> float:
        """
        Compute cosine similarity between resume and job embeddings with validation.
        
        The match score represents semantic similarity between the resume
        and job description, normalized to a 0-1 range.
        
        Args:
            resume_embedding: Vector representation of resume (384-dim)
            job_embedding: Vector representation of job description (384-dim)
            
        Returns:
            Match score between 0 and 1, where:
            - 0 indicates no similarity
            - 1 indicates perfect similarity
            
        Raises:
            ValueError: If embeddings are invalid
            MatchingError: If similarity computation fails
        """
        # Validate inputs
        if not isinstance(resume_embedding, np.ndarray):
            logger.error(f"Resume embedding must be numpy array, got {type(resume_embedding)}")
            raise ValueError(f"Resume embedding must be numpy array, got {type(resume_embedding)}")
        
        if not isinstance(job_embedding, np.ndarray):
            logger.error(f"Job embedding must be numpy array, got {type(job_embedding)}")
            raise ValueError(f"Job embedding must be numpy array, got {type(job_embedding)}")
        
        if resume_embedding.size == 0:
            logger.error("Resume embedding is empty")
            raise ValueError("Resume embedding cannot be empty")
        
        if job_embedding.size == 0:
            logger.error("Job embedding is empty")
            raise ValueError("Job embedding cannot be empty")
        
        try:
            # Ensure embeddings are 2D arrays for sklearn
            if resume_embedding.ndim == 1:
                resume_embedding = resume_embedding.reshape(1, -1)
            if job_embedding.ndim == 1:
                job_embedding = job_embedding.reshape(1, -1)
            
            # Validate dimensions match
            if resume_embedding.shape[1] != job_embedding.shape[1]:
                logger.error(
                    f"Embedding dimension mismatch: resume={resume_embedding.shape[1]}, "
                    f"job={job_embedding.shape[1]}"
                )
                raise ValueError(
                    f"Embedding dimensions must match: "
                    f"resume={resume_embedding.shape[1]}, job={job_embedding.shape[1]}"
                )
            
            # Compute cosine similarity
            similarity = cosine_similarity(resume_embedding, job_embedding)[0][0]
            
            # Normalize to 0-1 range
            # Cosine similarity is already in [-1, 1], but for text embeddings
            # it's typically in [0, 1] range. We ensure it's clamped to [0, 1]
            normalized_score = float(np.clip(similarity, 0.0, 1.0))
            
            logger.debug(f"Computed match score: {normalized_score:.3f}")
            return normalized_score
            
        except (ValueError, MatchingError):
            # Re-raise our custom exceptions
            raise
        except Exception as e:
            logger.error(f"Unexpected error computing match score: {e}")
            raise MatchingError(
                f"Failed to compute match score: {str(e)}"
            ) from e
    
    def identify_skill_gaps(self, resume_text: str, 
                           job_skills: List[str]) -> Dict[str, List[str]]:
        """
        Identify matched and missing skills between resume and job with validation.
        
        This method:
        1. Extracts skills from the resume text
        2. Compares resume skills with job skills using fuzzy matching
        3. Returns matched skills (present in both) and missing skills (only in job)
        
        Args:
            resume_text: Full text content of the resume
            job_skills: List of skills extracted from job description
            
        Returns:
            Dictionary with two keys:
            - "matched_skills": List of skills present in both resume and job
            - "missing_skills": List of skills in job but not in resume
            
        Raises:
            ValueError: If inputs are invalid
            MatchingError: If skill gap identification fails
        """
        # Validate inputs
        if not isinstance(resume_text, str):
            logger.error(f"Resume text must be string, got {type(resume_text)}")
            raise ValueError(f"Resume text must be a string, got {type(resume_text)}")
        
        if not isinstance(job_skills, list):
            logger.error(f"Job skills must be list, got {type(job_skills)}")
            raise ValueError(f"Job skills must be a list, got {type(job_skills)}")
        
        try:
            # Extract skills from resume
            resume_skills = self.skill_extractor.extract_skills(resume_text)
        
            # Find matched and missing skills using fuzzy matching
            matched_skills = []
            missing_skills = []
            
            for job_skill in job_skills:
                # Validate job_skill is a string
                if not isinstance(job_skill, str):
                    logger.warning(f"Skipping non-string job skill: {type(job_skill)}")
                    continue
                
                # Check if this job skill matches any resume skill
                is_matched = False
                
                for resume_skill in resume_skills:
                    if self._fuzzy_match_skills(job_skill, resume_skill):
                        matched_skills.append(job_skill)
                        is_matched = True
                        break
                
                if not is_matched:
                    missing_skills.append(job_skill)
            
            logger.debug(
                f"Skill gap analysis: {len(matched_skills)} matched, "
                f"{len(missing_skills)} missing"
            )
            
            return {
                "matched_skills": matched_skills,
                "missing_skills": missing_skills
            }
            
        except (ValueError, MatchingError):
            # Re-raise our custom exceptions
            raise
        except Exception as e:
            logger.error(f"Unexpected error identifying skill gaps: {e}")
            # Return empty results rather than failing completely
            logger.warning("Returning empty skill gap results due to error")
            return {
                "matched_skills": [],
                "missing_skills": job_skills if isinstance(job_skills, list) else []
            }
    
    def _fuzzy_match_skills(self, skill1: str, skill2: str, 
                           threshold: float = 0.85) -> bool:
        """
        Determine if two skills match using fuzzy string matching.
        
        This handles variations in skill naming, such as:
        - "Python" vs "python"
        - "JavaScript" vs "javascript"
        - "React.js" vs "React"
        - "PostgreSQL" vs "Postgres"
        
        Args:
            skill1: First skill string
            skill2: Second skill string
            threshold: Similarity threshold (0-1) for considering a match
            
        Returns:
            True if skills match (exact or fuzzy), False otherwise
        """
        # Normalize both skills
        skill1_norm = skill1.lower().strip()
        skill2_norm = skill2.lower().strip()
        
        # Exact match
        if skill1_norm == skill2_norm:
            return True
        
        # Check if one is a substring of the other (handles "React" vs "React.js")
        if skill1_norm in skill2_norm or skill2_norm in skill1_norm:
            return True
        
        # Fuzzy matching using SequenceMatcher
        similarity = SequenceMatcher(None, skill1_norm, skill2_norm).ratio()
        
        return similarity >= threshold

