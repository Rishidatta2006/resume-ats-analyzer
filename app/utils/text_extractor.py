import os
from docx import Document
from PyPDF2 import PdfReader
from typing import Optional
import logging
import sys
import zipfile

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class TextExtractor:
    @staticmethod
    def extract_text(file_path: str) -> Optional[str]:
        """
        Extract text from a file based on its extension.
        Only supports PDF and DOCX files.
        """
        logger.info(f"Attempting to extract text from: {file_path}")
        
        if not os.path.exists(file_path):
            logger.error(f"File not found: {file_path}")
            return None

        file_ext = os.path.splitext(file_path)[1].lower()
        logger.info(f"File extension: {file_ext}")
        
        if file_ext not in ['.pdf', '.docx']:
            logger.error(f"Unsupported file type: {file_ext}. Only PDF and DOCX files are supported.")
            return None
        
        try:
            if file_ext == '.pdf':
                return TextExtractor._extract_pdf(file_path)
            elif file_ext == '.docx':
                return TextExtractor._extract_docx(file_path)
        except Exception as e:
            logger.error(f"Error extracting text from {file_path}: {str(e)}", exc_info=True)
            return None

    @staticmethod
    def _extract_pdf(file_path: str) -> str:
        """Extract text from a PDF file."""
        logger.info(f"Extracting text from PDF: {file_path}")
        try:
            text = []
            with open(file_path, 'rb') as file:
                pdf_reader = PdfReader(file)
                if len(pdf_reader.pages) == 0:
                    logger.error("PDF file has no pages")
                    return ""
                
                logger.info(f"PDF has {len(pdf_reader.pages)} pages")
                
                for page_num, page in enumerate(pdf_reader.pages, 1):
                    try:
                        page_text = page.extract_text()
                        if page_text:
                            text.append(page_text)
                            logger.debug(f"Successfully extracted text from page {page_num}")
                        else:
                            logger.warning(f"No text found on page {page_num}")
                    except Exception as e:
                        logger.warning(f"Error extracting text from page {page_num}: {str(e)}")
                        continue
                
                if not text:
                    logger.error("No text could be extracted from PDF")
                    return ""
                
                logger.info("Successfully extracted text from PDF")
                return '\n'.join(text)
        except Exception as e:
            logger.error(f"Error processing PDF file: {str(e)}", exc_info=True)
            return ""

    @staticmethod
    def _extract_docx(file_path: str) -> str:
        """Extract text from a DOCX file."""
        logger.info(f"Extracting text from DOCX: {file_path}")
        try:
            # Validate DOCX file structure
            if not zipfile.is_zipfile(file_path):
                logger.error("File is not a valid DOCX file (not a zip file)")
                return ""
            
            # Try to open the document
            try:
                doc = Document(file_path)
            except Exception as e:
                logger.error(f"Error opening DOCX file: {str(e)}")
                return ""
            
            # Extract text from paragraphs
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text)
            
            if not paragraphs:
                logger.error("No text found in DOCX file")
                return ""
            
            logger.info(f"Found {len(paragraphs)} paragraphs with text")
            return '\n'.join(paragraphs)
        except Exception as e:
            logger.error(f"Error processing DOCX file: {str(e)}", exc_info=True)
            return "" 