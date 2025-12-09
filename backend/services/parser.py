import re
import logging
import warnings
from pathlib import Path
from typing import Dict, Any
from io import BytesIO
import pdfplumber

# Suppress pdfplumber font warnings
logging.getLogger("pdfminer").setLevel(logging.ERROR)
warnings.filterwarnings("ignore", category=UserWarning)

logger = logging.getLogger(__name__)


class PDFParserError(Exception):
    """Custom exception for PDF parsing errors"""
    pass


class PDFParser:
    """
    Parses PDF files and extracts normalized text suitable for chunking and embedding.
    Optimized for Slovak language and technical documentation.
    """
    
    def __init__(self):
        self.supported_extensions = ['.pdf']
    
    def parse_pdf(self, file_path: str) -> Dict[str, Any]:
        """
        Parse a PDF file and extract normalized text.
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            Dictionary containing:
                - text: Normalized text content
                - metadata: File metadata (page count, file name, etc.)
                - success: Boolean indicating parsing success
                
        Raises:
            PDFParserError: If parsing fails
        """
        file_path = Path(file_path)
        
        # Validate file
        if not file_path.exists():
            raise PDFParserError(f"File not found: {file_path}")
        
        if file_path.suffix.lower() not in self.supported_extensions:
            raise PDFParserError(f"Unsupported file type: {file_path.suffix}")
        
        try:
            # Extract text using pdfplumber
            with pdfplumber.open(str(file_path)) as pdf:
                # Gather metadata
                metadata = {
                    'file_name': file_path.name,
                    'page_count': len(pdf.pages),
                    'file_size': file_path.stat().st_size
                }
                
                # Add PDF metadata if available
                if pdf.metadata:
                    metadata.update({
                        'title': pdf.metadata.get('Title', ''),
                        'author': pdf.metadata.get('Author', ''),
                        'subject': pdf.metadata.get('Subject', ''),
                        'creator': pdf.metadata.get('Creator', '')
                    })
                
                # Extract text from all pages
                raw_text = []
                for page_num, page in enumerate(pdf.pages, start=1):
                    try:
                        page_text = page.extract_text()
                        if page_text:
                            raw_text.append(page_text)
                    except Exception as e:
                        logger.warning(f"Failed to extract text from page {page_num}: {e}")
                        continue
                
                if not raw_text:
                    raise PDFParserError("No text could be extracted from PDF")
                
                # Combine all pages
                combined_text = "\n".join(raw_text)
                
                # Normalize the text
                normalized_text = self._normalize_text(combined_text)
                
                logger.info(f"Successfully parsed {file_path.name}: {len(normalized_text)} characters")
                
                return {
                    'text': normalized_text,
                    'metadata': metadata,
                    'success': True
                }
        
        except Exception as e:
            raise PDFParserError(f"Failed to parse PDF: {e}")
    
    def _protect_special_patterns(self, text: str) -> tuple:
        """
        Protect emails, IP addresses, and URLs from being modified.
        First fixes broken domains (with spaces), then protects them.
        Returns the text with placeholders and a mapping to restore them later.
        """
        protected = {}
        counter = 0
        
        # Step 1: Fix broken domains/URLs that have spaces in them
        # Match: word followed by ". " (dot+space), then more words with optional dots
        broken_domain_pattern = r'([A-Za-z0-9][-A-Za-z0-9]*)\.\s+([A-Za-z0-9][-A-Za-z0-9]*(?:\.\s*[A-Za-z0-9][-A-Za-z0-9]*)*)'
        
        # Keep fixing until no more matches (handles multiple dots with spaces)
        prev_text = None
        max_iterations = 10
        iteration = 0
        while prev_text != text and iteration < max_iterations:
            prev_text = text
            text = re.sub(broken_domain_pattern, r'\1.\2', text)
            iteration += 1
        
        # Regex patterns for protection
        email_pattern = r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}'
        ip_pattern = r'(?:\d{1,3}\.){3}\d{1,3}'
        # Pattern for domains - catches www.xxx or any domain with at least 2 dots
        # No word boundaries to catch stuck domains like "sídlewww.slov-lex.sk"
        domain_pattern = r'(?:www\.)[A-Za-z0-9][-A-Za-z0-9.]*|[A-Za-z0-9][-A-Za-z0-9]*\.[A-Za-z0-9][-A-Za-z0-9]*\.[A-Za-z0-9][-A-Za-z0-9.]*'
        full_url_pattern = r'https?://[^\s]+'
        
        def replace_with_placeholder(match):
            nonlocal counter
            placeholder = f"__PROTECTED_{counter}__"
            protected[placeholder] = match.group(0)
            counter += 1
            return placeholder
        
        # Protect in order of specificity
        text = re.sub(email_pattern, replace_with_placeholder, text)
        text = re.sub(full_url_pattern, replace_with_placeholder, text)
        text = re.sub(ip_pattern, replace_with_placeholder, text)
        text = re.sub(domain_pattern, replace_with_placeholder, text)
        
        return text, protected
    
    def _restore_special_patterns(self, text: str, protected: Dict[str, str]) -> str:
        """
        Restore protected patterns back to the text with spaces around them.
        """
        for placeholder, original in protected.items():
            text = text.replace(placeholder, f" {original} ")
        
        # Clean up multiple spaces
        text = re.sub(r' +', ' ', text)
        
        return text
    
    def _normalize_text(self, text: str) -> str:
        """
        Normalize extracted text for better chunking and search.
        Optimized for Slovak language and technical documentation.
        Protects emails, IP addresses, and URLs from being split.
        """
        if not text:
            return ""
        
        # Step 1: Protect emails, IP addresses, and URLs
        text, protected_patterns = self._protect_special_patterns(text)
        
        # Remove null bytes and control characters (except newlines and tabs)
        text = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f-\x9f]', '', text)
        
        # Fix spacing around technical symbols commonly used in docs
        text = re.sub(r'\s*→\s*', ' → ', text)
        text = re.sub(r'\s*←\s*', ' ← ', text)
        text = re.sub(r'\s*⇒\s*', ' ⇒ ', text)
        text = re.sub(r'\s*∈\s*', ' ∈ ', text)
        
        # Normalize line breaks - preserve paragraph structure
        # Multiple empty lines → double newline (paragraph break)
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)
        
        # Detect section headers (lines starting with #)
        text = re.sub(r'#\s+', '\n\n# ', text)
        
        # Add paragraph breaks intelligently:
        # 1. After sentences ending with period/colon/exclamation/question mark
        #    followed by a line that starts with capital letter or number
        # 2. Before and after bullet points or numbered lists
        
        lines = text.split('\n')
        processed = []
        
        for i, line in enumerate(lines):
            line_stripped = line.strip()
            
            if not line_stripped:
                continue
            
            processed.append(line_stripped)
            
            # Check if we should add paragraph break after this line
            if i < len(lines) - 1:
                next_line = lines[i + 1].strip()
                
                if not next_line:
                    continue
                
                # Add break if current line ends sentence and next starts new thought
                ends_with_period = line_stripped.endswith(('.', ':', '!', '?'))
                next_starts_capital = next_line and next_line[0].isupper()
                next_is_bullet = next_line.startswith(('•', '-', '*', '◦'))
                next_is_numbered = re.match(r'^\d+\.', next_line)
                current_is_short = len(line_stripped) < 80  # Likely a header
                
                # Add paragraph break if:
                # - Sentence ends and next starts with capital (new paragraph)
                # - Next line is bullet/numbered list
                # - Current line is short (likely header) and next is normal text
                if (ends_with_period and next_starts_capital and not line_stripped.endswith(('tj.', 'napr.', 'atď.', 'resp.'))) or \
                   next_is_bullet or next_is_numbered or \
                   (current_is_short and next_starts_capital and not ends_with_period):
                    processed.append('')  # Empty line = paragraph break
        
        text = '\n'.join(processed)
        
        # Normalize whitespace within lines (multiple spaces/tabs → single space)
        text = re.sub(r'[ \t]+', ' ', text)
        
        # Fix hyphenation issues (words split across lines)
        # "algo- rithm" → "algorithm"
        text = re.sub(r'(\w+)-\s+(\w+)', r'\1\2', text)
        
        # Remove spaces before punctuation (but not in placeholders)
        text = re.sub(r'(?<!_)\s+([.,;:!?)\]])', r'\1', text)
        
        # Add space after punctuation if missing
        text = re.sub(r'([.!?])(?=[A-ZÁÉÍÓÚÝČĎŇĽŠŤŽŔÔa-záéíóúýčďňľšťžŕô])', r'\1 ', text)
        text = re.sub(r'([,:;])(?=[A-ZÁÉÍÓÚÝČĎŇĽŠŤŽŔÔa-záéíóúýčďňľšťžŕô])', r'\1 ', text)
        
        # Normalize quotes
        text = re.sub(r'[""„‟]', '"', text)
        text = re.sub(r"[''‚‛]", "'", text)
        
        # Clean up spaces around quotes
        text = re.sub(r'\s+"', ' "', text)
        text = re.sub(r'"\s+', '" ', text)
        
        # Collapse multiple spaces
        text = re.sub(r' +', ' ', text)
        
        # Ensure maximum 2 newlines between paragraphs
        text = re.sub(r'\n\n+', '\n\n', text)
        
        # Final cleanup - remove any remaining single newlines within paragraphs
        # (but keep double newlines)
        paragraphs = text.split('\n\n')
        cleaned_paragraphs = []
        
        for para in paragraphs:
            # Within each paragraph, replace single newlines with spaces
            para = para.replace('\n', ' ')
            # Clean up multiple spaces
            para = re.sub(r' +', ' ', para)
            para = para.strip()
            if para:
                cleaned_paragraphs.append(para)
        
        text = '\n\n'.join(cleaned_paragraphs)
        
        # Step 2: Restore protected patterns (emails, IPs, and URLs)
        text = self._restore_special_patterns(text, protected_patterns)
        
        # Remove empty lines at start/end
        text = text.strip()
        
        return text
    
    def parse_bytes(self, pdf_bytes: bytes, filename: str = "document.pdf") -> Dict[str, Any]:
        """
        Parse PDF from bytes (useful for uploaded files).
        """
        try:
            pdf_file = BytesIO(pdf_bytes)
            
            with pdfplumber.open(pdf_file) as pdf:
                # Gather metadata
                metadata = {
                    'file_name': filename,
                    'page_count': len(pdf.pages),
                    'file_size': len(pdf_bytes)
                }
                
                if pdf.metadata:
                    metadata.update({
                        'title': pdf.metadata.get('Title', ''),
                        'author': pdf.metadata.get('Author', ''),
                        'subject': pdf.metadata.get('Subject', '')
                    })
                
                # Extract text from all pages
                raw_text = []
                for page in pdf.pages:
                    try:
                        page_text = page.extract_text()
                        if page_text:
                            raw_text.append(page_text)
                    except Exception as e:
                        logger.warning(f"Failed to extract text from page: {e}")
                        continue
                
                if not raw_text:
                    raise PDFParserError("No text extracted from PDF bytes")
                
                # Combine and normalize
                combined_text = "\n".join(raw_text)
                normalized_text = self._normalize_text(combined_text)
                
                return {
                    'text': normalized_text,
                    'metadata': metadata,
                    'success': True
                }
        
        except Exception as e:
            raise PDFParserError(f"Failed to parse PDF bytes: {e}")


# Singleton instance
parser = PDFParser()


def parse_pdf_file(file_path: str) -> Dict[str, Any]:
    """
    Convenience function to parse a PDF file.
    """
    return parser.parse_pdf(file_path)


def parse_pdf_bytes(pdf_bytes: bytes, filename: str = "document.pdf") -> Dict[str, Any]:
    """
    Convenience function to parse PDF from bytes.
    """
    return parser.parse_bytes(pdf_bytes, filename)


def extract_text_from_file(file) -> str:
    """
    Simple function to extract text from uploaded file.
    Use this in controllers for easy PDF text extraction.
    """
    try:
        # Read file content
        pdf_bytes = file.read()
        filename = getattr(file, 'filename', 'document.pdf')
        
        # Parse and return just the text
        result = parser.parse_bytes(pdf_bytes, filename)
        return result['text']
        
    except Exception as e:
        raise PDFParserError(f"Failed to extract text from file: {e}")