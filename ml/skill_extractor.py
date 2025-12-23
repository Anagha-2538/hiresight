"""
Skill extraction module using spaCy NER and pattern matching.
Extracts technical and professional skills from job descriptions and resumes.
"""

import re
from typing import List, Set
import logging
import spacy
from spacy.language import Language
import streamlit as st


logger = logging.getLogger(__name__)


class SkillExtractionError(Exception):
    """Base exception for skill extraction errors."""
    pass


class ModelLoadError(SkillExtractionError):
    """Exception raised when spaCy model loading fails."""
    pass


# Comprehensive skill taxonomy for common technical and professional skills
SKILL_TAXONOMY = {
    # Programming Languages
    "python", "java", "javascript", "typescript", "c++", "c#", "ruby", "php",
    "go", "golang", "rust", "swift", "kotlin", "scala", "r", "matlab",
    "perl", "shell", "bash", "powershell", "sql", "html", "css",
    
    # Web Frameworks & Libraries
    "react", "angular", "vue", "vue.js", "node.js", "express", "django",
    "flask", "fastapi", "spring", "spring boot", "asp.net", ".net", "rails",
    "laravel", "jquery", "bootstrap", "tailwind", "next.js", "nuxt.js",
    
    # Data Science & ML
    "machine learning", "deep learning", "neural networks", "tensorflow",
    "pytorch", "keras", "scikit-learn", "pandas", "numpy", "scipy",
    "matplotlib", "seaborn", "plotly", "jupyter", "data analysis",
    "data visualization", "statistics", "nlp", "computer vision",
    "natural language processing", "transformers", "bert", "gpt",
    
    # Databases
    "postgresql", "mysql", "mongodb", "redis", "elasticsearch", "cassandra",
    "dynamodb", "oracle", "sql server", "sqlite", "neo4j", "firebase",
    "database design", "database administration", "nosql",
    
    # Cloud & DevOps
    "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "k8s",
    "jenkins", "gitlab", "github actions", "ci/cd", "terraform", "ansible",
    "cloudformation", "linux", "unix", "nginx", "apache", "microservices",
    
    # Tools & Technologies
    "git", "github", "gitlab", "bitbucket", "jira", "confluence", "slack",
    "vscode", "intellij", "eclipse", "postman", "swagger", "rest api",
    "graphql", "websockets", "grpc", "kafka", "rabbitmq", "spark",
    
    # Mobile Development
    "ios", "android", "react native", "flutter", "xamarin", "swift",
    "objective-c", "mobile development",
    
    # Professional Skills
    "leadership", "communication", "teamwork", "problem solving",
    "project management", "agile", "scrum", "kanban", "collaboration",
    "critical thinking", "analytical skills", "time management",
    "presentation", "mentoring", "coaching", "stakeholder management",
    
    # Methodologies
    "agile methodology", "waterfall", "test driven development", "tdd",
    "behavior driven development", "bdd", "continuous integration",
    "continuous deployment", "devops", "pair programming",
    
    # Security
    "cybersecurity", "security", "encryption", "authentication",
    "authorization", "oauth", "jwt", "ssl", "tls", "penetration testing",
    
    # Other Technical Skills
    "api development", "api design", "system design", "architecture",
    "distributed systems", "scalability", "performance optimization",
    "debugging", "testing", "unit testing", "integration testing",
    "automation", "scripting", "data structures", "algorithms",
}


@st.cache_resource
def load_spacy_model(model_name: str = "en_core_web_sm") -> Language:
    """
    Load spaCy model with caching and error handling.
    
    Args:
        model_name: Name of the spaCy model to load
        
    Returns:
        Loaded spaCy Language model
        
    Raises:
        ModelLoadError: If model loading fails
    """
    try:
        logger.info(f"Loading spaCy model: {model_name}")
        model = spacy.load(model_name)
        logger.info(f"Successfully loaded spaCy model: {model_name}")
        return model
        
    except OSError as e:
        # Model not found, attempt to download it
        logger.warning(f"spaCy model {model_name} not found, attempting to download")
        try:
            import subprocess
            result = subprocess.run(
                ["python", "-m", "spacy", "download", model_name],
                check=True,
                capture_output=True,
                text=True
            )
            logger.info(f"Successfully downloaded spaCy model: {model_name}")
            return spacy.load(model_name)
            
        except subprocess.CalledProcessError as download_error:
            logger.error(f"Failed to download spaCy model {model_name}: {download_error}")
            raise ModelLoadError(
                f"Failed to load or download spaCy model '{model_name}'. "
                "Please run: python -m spacy download en_core_web_sm"
            ) from download_error
        except Exception as download_error:
            logger.error(f"Unexpected error downloading spaCy model: {download_error}")
            raise ModelLoadError(
                f"Failed to download spaCy model: {str(download_error)}"
            ) from download_error
            
    except Exception as e:
        logger.error(f"Unexpected error loading spaCy model {model_name}: {e}")
        raise ModelLoadError(
            f"Failed to load spaCy model '{model_name}': {str(e)}"
        ) from e


class SkillExtractor:
    """
    Extract technical and professional skills from text using spaCy NER and pattern matching.
    """
    
    def __init__(self, model_name: str = "en_core_web_sm"):
        """
        Initialize the SkillExtractor with a spaCy model.
        
        Args:
            model_name: Name of the spaCy model to use
            
        Raises:
            ModelLoadError: If spaCy model loading fails
        """
        try:
            self.nlp = load_spacy_model(model_name)
            self.skill_taxonomy = SKILL_TAXONOMY
            logger.info("SkillExtractor initialized successfully")
        except ModelLoadError:
            # Re-raise model load errors
            raise
        except Exception as e:
            logger.error(f"Unexpected error initializing SkillExtractor: {e}")
            raise ModelLoadError(
                f"Failed to initialize skill extractor: {str(e)}"
            ) from e
        
    def extract_skills(self, text: str) -> List[str]:
        """
        Extract skills from text using NER and pattern matching with error handling.
        
        This method:
        1. Uses spaCy NER to identify technical terms and organizations (often tech names)
        2. Applies pattern matching against skill taxonomy
        3. Normalizes skill names (lowercase, deduplication)
        
        Args:
            text: Job description or resume text
            
        Returns:
            List of extracted skill strings (normalized and deduplicated)
            
        Raises:
            ValueError: If text is not a string
            SkillExtractionError: If skill extraction fails
        """
        # Validate input
        if not isinstance(text, str):
            logger.error(f"Text must be string, got {type(text)}")
            raise ValueError(f"Text must be a string, got {type(text)}")
        
        if not text or not text.strip():
            logger.debug("Empty text provided for skill extraction")
            return []
        
        try:
            # Normalize text for processing
            text_lower = text.lower()
            
            # Extract skills using multiple methods
            extracted_skills: Set[str] = set()
            
            # Method 1: Pattern matching against skill taxonomy
            for skill in self.skill_taxonomy:
                # Use word boundaries to avoid partial matches
                pattern = r'\b' + re.escape(skill) + r'\b'
                if re.search(pattern, text_lower):
                    extracted_skills.add(skill)
            
            # Method 2: spaCy NER for technical terms
            doc = self.nlp(text)
            
            # Extract entities that might be skills (ORG, PRODUCT, GPE for tech companies/products)
            for ent in doc.ents:
                if ent.label_ in ["ORG", "PRODUCT", "GPE"]:
                    skill_candidate = ent.text.lower().strip()
                    # Check if it matches known skills
                    if skill_candidate in self.skill_taxonomy:
                        extracted_skills.add(skill_candidate)
            
            # Method 3: Extract noun chunks that might be skills
            for chunk in doc.noun_chunks:
                chunk_text = chunk.text.lower().strip()
                if chunk_text in self.skill_taxonomy:
                    extracted_skills.add(chunk_text)
            
            # Method 4: Look for common skill patterns (e.g., "experience with X", "proficient in X")
            skill_patterns = [
                r'experience (?:with|in) ([a-z0-9\s\.\+\#]+)',
                r'proficient (?:with|in) ([a-z0-9\s\.\+\#]+)',
                r'knowledge of ([a-z0-9\s\.\+\#]+)',
                r'skilled in ([a-z0-9\s\.\+\#]+)',
                r'expertise in ([a-z0-9\s\.\+\#]+)',
                r'familiar with ([a-z0-9\s\.\+\#]+)',
            ]
            
            for pattern in skill_patterns:
                matches = re.finditer(pattern, text_lower)
                for match in matches:
                    potential_skill = match.group(1).strip()
                    # Check if it's in our taxonomy
                    if potential_skill in self.skill_taxonomy:
                        extracted_skills.add(potential_skill)
                    # Also check individual words in the match
                    for word in potential_skill.split():
                        if word in self.skill_taxonomy and len(word) > 2:
                            extracted_skills.add(word)
            
            # Normalize and deduplicate
            normalized_skills = self._normalize_skills(extracted_skills)
            
            logger.debug(f"Extracted {len(normalized_skills)} skills from text")
            return sorted(list(normalized_skills))
            
        except (ValueError, SkillExtractionError):
            # Re-raise our custom exceptions
            raise
        except Exception as e:
            logger.error(f"Unexpected error extracting skills: {e}")
            # Return empty list rather than failing completely
            logger.warning("Returning empty skill list due to extraction error")
            return []
    
    def _normalize_skills(self, skills: Set[str]) -> Set[str]:
        """
        Normalize skill names by handling common variations.
        
        Args:
            skills: Set of extracted skills
            
        Returns:
            Normalized set of skills
        """
        normalized = set()
        
        for skill in skills:
            # Already lowercase from extraction
            skill = skill.strip()
            
            # Skip very short skills (likely noise)
            if len(skill) < 2:
                continue
            
            # Handle common variations
            skill_normalized = skill
            
            # Normalize common variations
            variations = {
                "node.js": "node.js",
                "nodejs": "node.js",
                "vue.js": "vue.js",
                "vuejs": "vue.js",
                "next.js": "next.js",
                "nextjs": "next.js",
                "react.js": "react",
                "reactjs": "react",
                "k8s": "kubernetes",
                "postgres": "postgresql",
                "mongo": "mongodb",
            }
            
            skill_normalized = variations.get(skill, skill)
            normalized.add(skill_normalized)
        
        return normalized
