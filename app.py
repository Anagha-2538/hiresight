"""
HireSight - Job Market Intelligence and Resume Matching Platform

Main Streamlit application entry point.
Provides a multi-page interface for job listings, resume matching, and market insights.
"""

import streamlit as st
import logging
from typing import Optional

# Import database and ML components
from db.database import DatabaseManager
from ml.skill_extractor import SkillExtractor, load_spacy_model
from ml.embeddings import EmbeddingGenerator, get_embedding_generator
from ml.matcher import ResumeJobMatcher

# Import UI pages
from ui.job_listings import render_job_listings_page
from ui.resume_match import render_resume_match_page
from ui.insights import render_insights_page

# Import configuration
from config.settings import settings


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Page configuration
st.set_page_config(
    page_title="HireSight - Job Market Intelligence",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "HireSight - AI-powered job market intelligence and resume matching platform"
    }
)


@st.cache_resource
def initialize_database() -> DatabaseManager:
    """
    Initialize database connection with caching and comprehensive error handling.
    
    This ensures the database connection pool is created only once
    and reused across all sessions.
    
    Returns:
        DatabaseManager instance with connection pool
    """
    try:
        from db.database import DatabaseConnectionError, DatabaseError
        
        db_manager = DatabaseManager()
        logger.info("Database connection initialized successfully")
        return db_manager
        
    except DatabaseConnectionError as e:
        logger.error(f"Database connection failed: {e}")
        st.error(
            "⚠️ **Database Connection Failed**\n\n"
            "Could not connect to the database. Please check:\n"
            "- Database server is running\n"
            "- Connection settings are correct\n"
            "- Network connectivity\n\n"
            f"Error: {str(e)}"
        )
        st.stop()
        
    except DatabaseError as e:
        logger.error(f"Database initialization error: {e}")
        st.error(
            "⚠️ **Database Initialization Error**\n\n"
            f"Error: {str(e)}\n\n"
            "Please check your database configuration and try again."
        )
        st.stop()
        
    except Exception as e:
        logger.error(f"Unexpected error initializing database: {e}")
        st.error(
            "⚠️ **Unexpected Error**\n\n"
            "An unexpected error occurred while connecting to the database.\n\n"
            f"Error: {str(e)}\n\n"
            "Please contact support if this problem persists."
        )
        st.exception(e)
        st.stop()


@st.cache_resource
def initialize_ml_models() -> tuple[SkillExtractor, EmbeddingGenerator, ResumeJobMatcher]:
    """
    Initialize ML models with caching and comprehensive error handling.
    
    This ensures models are loaded only once at startup and reused
    across all sessions, improving performance significantly.
    
    Returns:
        Tuple of (SkillExtractor, EmbeddingGenerator, ResumeJobMatcher)
    """
    try:
        from ml.skill_extractor import ModelLoadError as SpacyModelLoadError
        from ml.embeddings import ModelLoadError as EmbeddingModelLoadError
        
        # Load spaCy model
        logger.info("Loading spaCy model...")
        try:
            skill_extractor = SkillExtractor(model_name=settings.SPACY_MODEL)
        except SpacyModelLoadError as e:
            logger.error(f"Failed to load spaCy model: {e}")
            st.error(
                "⚠️ **spaCy Model Loading Failed**\n\n"
                f"Could not load the spaCy model '{settings.SPACY_MODEL}'.\n\n"
                "**To fix this, run:**\n"
                "```\n"
                "python -m spacy download en_core_web_sm\n"
                "```\n\n"
                f"Error: {str(e)}"
            )
            st.stop()
        
        # Load Sentence-BERT model
        logger.info("Loading Sentence-BERT model...")
        try:
            embedding_generator = get_embedding_generator(
                model_name=settings.SENTENCE_TRANSFORMER_MODEL
            )
        except EmbeddingModelLoadError as e:
            logger.error(f"Failed to load Sentence-BERT model: {e}")
            st.error(
                "⚠️ **Sentence-BERT Model Loading Failed**\n\n"
                f"Could not load the embedding model '{settings.SENTENCE_TRANSFORMER_MODEL}'.\n\n"
                "This may be due to:\n"
                "- Missing sentence-transformers package\n"
                "- No internet connection (first-time download)\n"
                "- Insufficient disk space\n\n"
                f"Error: {str(e)}"
            )
            st.stop()
        
        # Initialize matcher
        try:
            matcher = ResumeJobMatcher(skill_extractor, embedding_generator)
        except Exception as e:
            logger.error(f"Failed to initialize matcher: {e}")
            st.error(
                "⚠️ **Matcher Initialization Failed**\n\n"
                f"Error: {str(e)}"
            )
            st.stop()
        
        logger.info("All ML models loaded successfully")
        return skill_extractor, embedding_generator, matcher
        
    except Exception as e:
        logger.error(f"Unexpected error initializing ML models: {e}")
        st.error(
            "⚠️ **Unexpected Error Loading ML Models**\n\n"
            "An unexpected error occurred while loading the ML models.\n\n"
            f"Error: {str(e)}\n\n"
            "Please ensure all dependencies are installed:\n"
            "```\n"
            "pip install -r requirements.txt\n"
            "python -m spacy download en_core_web_sm\n"
            "```"
        )
        st.exception(e)
        st.stop()


def initialize_session_state():
    """
    Initialize Streamlit session state variables.
    
    Session state is used to cache resume data within a user session,
    allowing reuse across page navigation without recomputation.
    """
    # Resume caching (Requirements 2.3, 7.5)
    if "resume_text" not in st.session_state:
        st.session_state.resume_text = None
    if "resume_embedding" not in st.session_state:
        st.session_state.resume_embedding = None
    if "resume_skills" not in st.session_state:
        st.session_state.resume_skills = None
    if "resume_filename" not in st.session_state:
        st.session_state.resume_filename = None
    
    # Page navigation state
    if "current_page" not in st.session_state:
        st.session_state.current_page = "Job Listings"


def render_header():
    """
    Render application header with branding and navigation.
    """
    st.markdown(
        """
        <style>
        .main-header {
            text-align: center;
            padding: 1rem 0 2rem 0;
            background: linear-gradient(90deg, #1976d2 0%, #42a5f5 100%);
            color: white;
            border-radius: 10px;
            margin-bottom: 2rem;
        }
        .main-header h1 {
            margin: 0;
            font-size: 2.5rem;
            font-weight: 700;
        }
        .main-header p {
            margin: 0.5rem 0 0 0;
            font-size: 1.1rem;
            opacity: 0.95;
        }
        </style>
        <div class="main-header">
            <h1>🎯 HireSight</h1>
            <p>AI-Powered Job Market Intelligence & Resume Matching</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_sidebar():
    """
    Render sidebar with navigation and information.
    
    Returns:
        Selected page name
    """
    with st.sidebar:
        st.markdown("## 📋 Navigation")
        
        # Page selection
        page = st.radio(
            "Select a page:",
            options=["Job Listings", "Resume Match", "Market Insights"],
            index=0,
            key="page_selector"
        )
        
        st.markdown("---")
        
        # About section
        st.markdown("## ℹ️ About")
        st.markdown(
            """
            **HireSight** helps you make informed career decisions by:
            
            - 🔍 **Browse Jobs**: Explore opportunities with detailed insights
            - 📄 **Match Resume**: See how well you fit specific roles
            - 📊 **Market Trends**: Understand in-demand skills and salaries
            
            Upload your resume to get personalized match scores and skill gap analysis.
            """
        )
        
        st.markdown("---")
        
        # Session info
        if st.session_state.resume_filename:
            st.markdown("## 📎 Current Resume")
            st.success(f"✅ {st.session_state.resume_filename}")
            if st.button("Clear Resume", use_container_width=True):
                st.session_state.resume_text = None
                st.session_state.resume_embedding = None
                st.session_state.resume_skills = None
                st.session_state.resume_filename = None
                st.rerun()
        
        st.markdown("---")
        
        # Footer
        st.markdown(
            """
            <div style="text-align: center; font-size: 0.8rem; color: #666;">
                <p>Built with Streamlit, spaCy, and Sentence-BERT</p>
                <p>© 2024 HireSight</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        return page


def apply_custom_styling():
    """
    Apply custom CSS styling for professional appearance.
    """
    st.markdown(
        """
        <style>
        /* Main container styling */
        .main {
            padding: 1rem 2rem;
        }
        
        /* Card styling for containers */
        .stContainer {
            background-color: #f8f9fa;
            border-radius: 8px;
            padding: 1rem;
            margin: 0.5rem 0;
        }
        
        /* Button styling */
        .stButton > button {
            border-radius: 8px;
            font-weight: 500;
            transition: all 0.3s ease;
        }
        
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        }
        
        /* File uploader styling */
        .stFileUploader {
            border: 2px dashed #1976d2;
            border-radius: 8px;
            padding: 1rem;
        }
        
        /* Metric styling */
        .stMetric {
            background-color: white;
            padding: 1rem;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
        }
        
        /* Progress bar styling */
        .stProgress > div > div {
            background-color: #1976d2;
        }
        
        /* Expander styling */
        .streamlit-expanderHeader {
            background-color: #e3f2fd;
            border-radius: 8px;
            font-weight: 500;
        }
        
        /* Tab styling */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
        }
        
        .stTabs [data-baseweb="tab"] {
            border-radius: 8px 8px 0 0;
            padding: 0.5rem 1rem;
            font-weight: 500;
        }
        
        /* Sidebar styling */
        .css-1d391kg {
            background-color: #f8f9fa;
        }
        
        /* Hide Streamlit branding */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        
        /* Responsive design */
        @media (max-width: 768px) {
            .main {
                padding: 0.5rem 1rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True
    )


def main():
    """
    Main application entry point.
    
    Initializes all components and renders the selected page.
    """
    # Apply custom styling
    apply_custom_styling()
    
    # Render header
    render_header()
    
    # Initialize session state
    initialize_session_state()
    
    # Initialize database connection (cached)
    db_manager = initialize_database()
    
    # Initialize ML models (cached)
    skill_extractor, embedding_generator, matcher = initialize_ml_models()
    
    # Render sidebar and get selected page
    selected_page = render_sidebar()
    
    # Store current page in session state
    st.session_state.current_page = selected_page
    
    # Render selected page with error handling
    try:
        from db.database import DatabaseError, DatabaseConnectionError, DatabaseQueryError
        
        if selected_page == "Job Listings":
            render_job_listings_page(db_manager)
        
        elif selected_page == "Resume Match":
            render_resume_match_page(db_manager, matcher, embedding_generator)
        
        elif selected_page == "Market Insights":
            render_insights_page(db_manager)
    
    except DatabaseConnectionError as e:
        logger.error(f"Database connection error on page {selected_page}: {e}")
        st.error(
            "⚠️ **Database Connection Lost**\n\n"
            "The connection to the database was lost. This may be temporary.\n\n"
            "**Please try:**\n"
            "- Refreshing the page\n"
            "- Checking your network connection\n"
            "- Contacting support if the problem persists\n\n"
            f"Error: {str(e)}"
        )
        
    except DatabaseQueryError as e:
        logger.error(f"Database query error on page {selected_page}: {e}")
        st.error(
            "⚠️ **Database Query Failed**\n\n"
            "Failed to retrieve data from the database.\n\n"
            "**Please try:**\n"
            "- Refreshing the page\n"
            "- Trying again in a moment\n\n"
            f"Error: {str(e)}"
        )
        
    except DatabaseError as e:
        logger.error(f"Database error on page {selected_page}: {e}")
        st.error(
            "⚠️ **Database Error**\n\n"
            f"A database error occurred: {str(e)}\n\n"
            "Please try refreshing the page or contact support."
        )
        
    except Exception as e:
        logger.error(f"Unexpected error rendering page {selected_page}: {e}")
        st.error(
            "⚠️ **Unexpected Error**\n\n"
            "An unexpected error occurred while loading the page.\n\n"
            "**Please try:**\n"
            "- Refreshing the page\n"
            "- Navigating to a different page\n"
            "- Contacting support if the problem persists\n\n"
            f"Error: {str(e)}"
        )
        
        # Show detailed error in expander for debugging
        with st.expander("Technical Details"):
            st.exception(e)


if __name__ == "__main__":
    main()
