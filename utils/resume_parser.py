"""
Resume parsing utilities for extracting text from PDF and text files.

This module provides functionality to parse resumes in various formats
and extract their text content for further processing.
"""

import io
from typing import Optional
from pathlib import Path
import logging

try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

try:
    import pdfplumber
except ImportError:
    pdfplumber = None


logger = logging.getLogger(__name__)


class ResumeParsingError(Exception):
    """Custom exception for resume parsing errors."""
    pass


class FileSizeError(ResumeParsingError):
    """Exception raised when file size exceeds limit."""
    pass


class FileFormatError(ResumeParsingError):
    """Exception raised when file format is invalid."""
    pass


class EmptyContentError(ResumeParsingError):
    """Exception raised when file content is empty."""
    pass


def parse_resume(file_content: bytes, filename: str, max_size_mb: int = 5) -> str:
    """
    Parse resume content from PDF or text files with comprehensive validation.
    
    This function attempts to extract text from resume files in PDF or text format.
    It validates file size, format, and content, handling various error cases gracefully.
    
    Args:
        file_content: Raw bytes content of the uploaded file
        filename: Name of the file (used to determine file type)
        max_size_mb: Maximum allowed file size in megabytes (default: 5MB)
        
    Returns:
        Extracted text content from the resume
        
    Raises:
        FileSizeError: If file size exceeds the maximum limit
        FileFormatError: If file format is unsupported
        EmptyContentError: If file content is empty or no text can be extracted
        ResumeParsingError: For other parsing errors (corrupted files, etc.)
        
    Requirements: 2.2 - Parse resume content and extract text
    """
    # Validate file content exists
    if not file_content:
        logger.error(f"Empty file content for: {filename}")
        raise EmptyContentError("File content is empty. Please upload a valid file.")
    
    # Validate file size
    file_size_mb = len(file_content) / (1024 * 1024)
    if file_size_mb > max_size_mb:
        logger.warning(f"File size {file_size_mb:.2f}MB exceeds limit of {max_size_mb}MB: {filename}")
        raise FileSizeError(
            f"File size ({file_size_mb:.1f}MB) exceeds the maximum limit of {max_size_mb}MB. "
            "Please upload a smaller file."
        )
    
    # Validate filename
    if not filename or not filename.strip():
        logger.error("Invalid filename provided")
        raise FileFormatError("Invalid filename. Please provide a valid file.")
    
    # Determine file type from extension
    try:
        file_extension = Path(filename).suffix.lower()
    except Exception as e:
        logger.error(f"Error extracting file extension from {filename}: {e}")
        raise FileFormatError(f"Invalid filename format: {filename}")
    
    # Validate file format
    supported_formats = ['.pdf', '.txt', '.text']
    if not file_extension:
        logger.error(f"No file extension found: {filename}")
        raise FileFormatError(
            "File has no extension. Please upload a file with .pdf or .txt extension."
        )
    
    if file_extension not in supported_formats:
        logger.error(f"Unsupported file format: {file_extension} for {filename}")
        raise FileFormatError(
            f"Unsupported file format: {file_extension}. "
            f"Supported formats: {', '.join(supported_formats)}"
        )
    
    # Parse based on file type
    try:
        if file_extension == '.pdf':
            text = _parse_pdf(file_content, filename)
        else:  # .txt or .text
            text = _parse_text(file_content)
    except (FileSizeError, FileFormatError, EmptyContentError):
        # Re-raise our custom exceptions
        raise
    except Exception as e:
        logger.error(f"Unexpected error parsing {filename}: {e}")
        raise ResumeParsingError(
            f"An unexpected error occurred while parsing the file: {str(e)}"
        )
    
    # Validate extracted text is non-empty
    if not text or not text.strip():
        logger.warning(f"No text extracted from: {filename}")
        raise EmptyContentError(
            "No text content could be extracted from the resume. "
            "The file may be empty, image-based, or corrupted. "
            "Please ensure the file contains readable text."
        )
    
    # Validate minimum text length (at least 50 characters for a valid resume)
    if len(text.strip()) < 50:
        logger.warning(f"Insufficient text content ({len(text.strip())} chars) in: {filename}")
        raise EmptyContentError(
            f"Resume content is too short ({len(text.strip())} characters). "
            "Please upload a complete resume with sufficient information."
        )
    
    logger.info(f"Successfully parsed resume: {filename} ({len(text)} characters)")
    return text.strip()


def _parse_pdf(file_content: bytes, filename: str) -> str:
    """
    Parse PDF file and extract text content with robust error handling.
    
    Attempts to use pdfplumber first (better text extraction), 
    falls back to PyPDF2 if needed.
    
    Args:
        file_content: Raw bytes content of the PDF file
        filename: Name of the file (for error messages)
        
    Returns:
        Extracted text from PDF
        
    Raises:
        ResumeParsingError: If PDF is corrupted or cannot be parsed
    """
    # Check if PDF libraries are available
    if not pdfplumber and not PyPDF2:
        logger.error("No PDF parsing library available")
        raise ResumeParsingError(
            "PDF parsing is not available. "
            "Please contact support or try uploading a text file instead."
        )
    
    text_parts = []
    pdfplumber_error = None
    
    # Try pdfplumber first (generally better text extraction)
    if pdfplumber:
        try:
            with pdfplumber.open(io.BytesIO(file_content)) as pdf:
                # Validate PDF has pages
                if not pdf.pages:
                    logger.warning(f"PDF has no pages: {filename}")
                    raise EmptyContentError(
                        f"PDF file '{filename}' contains no pages."
                    )
                
                # Extract text from each page
                for page_num, page in enumerate(pdf.pages, 1):
                    try:
                        page_text = page.extract_text()
                        if page_text and page_text.strip():
                            text_parts.append(page_text)
                    except Exception as e:
                        logger.warning(f"Error extracting text from page {page_num} of {filename}: {e}")
                        # Continue to next page
                        continue
            
            if text_parts:
                logger.info(f"Successfully extracted text using pdfplumber from {filename}")
                return "\n".join(text_parts)
            
        except EmptyContentError:
            # Re-raise empty content errors
            raise
        except Exception as e:
            # Store error and try PyPDF2 as fallback
            pdfplumber_error = e
            logger.warning(f"pdfplumber failed for {filename}: {e}, trying PyPDF2")
    
    # Fallback to PyPDF2
    if PyPDF2:
        try:
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
            
            # Check if PDF is encrypted
            if pdf_reader.is_encrypted:
                logger.error(f"PDF is encrypted: {filename}")
                raise ResumeParsingError(
                    f"PDF file '{filename}' is password-protected. "
                    "Please upload an unencrypted PDF."
                )
            
            # Validate PDF has pages
            if len(pdf_reader.pages) == 0:
                logger.warning(f"PDF has no pages: {filename}")
                raise EmptyContentError(
                    f"PDF file '{filename}' contains no pages."
                )
            
            # Extract text from each page
            for page_num, page in enumerate(pdf_reader.pages, 1):
                try:
                    page_text = page.extract_text()
                    if page_text and page_text.strip():
                        text_parts.append(page_text)
                except Exception as e:
                    logger.warning(f"Error extracting text from page {page_num} of {filename}: {e}")
                    # Continue to next page
                    continue
            
            if text_parts:
                logger.info(f"Successfully extracted text using PyPDF2 from {filename}")
                return "\n".join(text_parts)
                
        except (EmptyContentError, ResumeParsingError):
            # Re-raise our custom exceptions
            raise
        except PyPDF2.errors.PdfReadError as e:
            logger.error(f"PDF read error for {filename}: {e}")
            raise ResumeParsingError(
                f"PDF file '{filename}' appears to be corrupted or invalid. "
                "Please try re-saving the PDF or converting it to a text file."
            )
        except Exception as e:
            logger.error(f"Unexpected error parsing PDF {filename}: {e}")
            raise ResumeParsingError(
                f"Error parsing PDF file '{filename}': {str(e)}"
            )
    
    # If we get here, extraction failed with both libraries
    error_msg = f"Could not extract text from PDF file '{filename}'. "
    if pdfplumber_error:
        error_msg += f"The file may be image-based, corrupted, or use an unsupported PDF format. "
    error_msg += "Please try converting the PDF to text or using a different file."
    
    logger.error(f"All PDF parsing attempts failed for {filename}")
    raise ResumeParsingError(error_msg)


def _parse_text(file_content: bytes) -> str:
    """
    Parse text file and extract content with robust encoding detection.
    
    Attempts multiple encodings to handle different text file formats.
    
    Args:
        file_content: Raw bytes content of the text file
        
    Returns:
        Decoded text content
        
    Raises:
        ResumeParsingError: If text cannot be decoded
    """
    # Try common encodings in order of likelihood
    encodings = ['utf-8', 'utf-16', 'utf-16-le', 'utf-16-be', 'latin-1', 'cp1252', 'iso-8859-1']
    
    last_error = None
    for encoding in encodings:
        try:
            text = file_content.decode(encoding)
            # Validate that decoded text contains printable characters
            if text and any(c.isprintable() or c.isspace() for c in text):
                logger.info(f"Successfully decoded text file using {encoding}")
                return text
        except (UnicodeDecodeError, AttributeError, LookupError) as e:
            last_error = e
            continue
    
    # If all encodings failed, provide helpful error message
    logger.error(f"Failed to decode text file with all attempted encodings: {last_error}")
    raise ResumeParsingError(
        "Could not decode text file. The file may be corrupted or use an unsupported encoding. "
        "Please ensure the file is a valid text file (UTF-8, UTF-16, or Latin-1 encoding)."
    )
