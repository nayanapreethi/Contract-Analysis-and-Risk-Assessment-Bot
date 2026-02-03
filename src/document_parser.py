"""
Document Parser Module
Handles parsing of PDF, DOCX, and TXT files
"""
import os
import re
from pathlib import Path
from typing import Optional, Dict, Any, Union
from dataclasses import dataclass
from datetime import datetime
import io

try:
    import PyPDF2
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False

try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False


@dataclass
class ParsedDocument:
    """Represents a parsed document"""
    filename: str
    file_type: str
    text: str
    page_count: int
    word_count: int
    char_count: int
    metadata: Dict[str, Any]
    parse_timestamp: datetime
    parse_success: bool
    error_message: Optional[str] = None


class DocumentParser:
    """Main document parser class"""
    
    SUPPORTED_EXTENSIONS = {'.pdf', '.docx', '.doc', '.txt'}
    
    def __init__(self):
        self.last_error = None
    
    def parse(self, file_path: Union[str, Path] = None, 
              file_content: bytes = None, 
              filename: str = None) -> ParsedDocument:
        """
        Parse a document from file path or content
        
        Args:
            file_path: Path to the file
            file_content: Raw file content as bytes
            filename: Original filename (required if using file_content)
        
        Returns:
            ParsedDocument object
        """
        try:
            if file_path:
                file_path = Path(file_path)
                filename = file_path.name
                extension = file_path.suffix.lower()
                
                with open(file_path, 'rb') as f:
                    file_content = f.read()
            elif file_content and filename:
                extension = Path(filename).suffix.lower()
            else:
                raise ValueError("Either file_path or (file_content and filename) must be provided")
            
            if extension not in self.SUPPORTED_EXTENSIONS:
                raise ValueError(f"Unsupported file type: {extension}")
            
            # Parse based on file type
            if extension == '.pdf':
                text, page_count, metadata = self._parse_pdf(file_content)
            elif extension in ['.docx', '.doc']:
                text, page_count, metadata = self._parse_docx(file_content)
            elif extension == '.txt':
                text, page_count, metadata = self._parse_txt(file_content)
            else:
                raise ValueError(f"Unsupported file type: {extension}")
            
            # Clean the extracted text
            text = self._clean_text(text)
            
            return ParsedDocument(
                filename=filename,
                file_type=extension,
                text=text,
                page_count=page_count,
                word_count=len(text.split()),
                char_count=len(text),
                metadata=metadata,
                parse_timestamp=datetime.now(),
                parse_success=True
            )
            
        except Exception as e:
            self.last_error = str(e)
            return ParsedDocument(
                filename=filename or "unknown",
                file_type=extension if 'extension' in locals() else "unknown",
                text="",
                page_count=0,
                word_count=0,
                char_count=0,
                metadata={},
                parse_timestamp=datetime.now(),
                parse_success=False,
                error_message=str(e)
            )
    
    def _parse_pdf(self, content: bytes) -> tuple:
        """Parse PDF file content"""
        text_parts = []
        page_count = 0
        metadata = {}
        
        # Try pdfplumber first (better for complex layouts)
        if PDFPLUMBER_AVAILABLE:
            try:
                with pdfplumber.open(io.BytesIO(content)) as pdf:
                    page_count = len(pdf.pages)
                    metadata = pdf.metadata or {}
                    
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text_parts.append(page_text)
                
                if text_parts:
                    return '\n\n'.join(text_parts), page_count, metadata
            except Exception:
                pass  # Fall back to PyPDF2
        
        # Fall back to PyPDF2
        if PYPDF2_AVAILABLE:
            try:
                pdf_reader = PyPDF2.PdfReader(io.BytesIO(content))
                page_count = len(pdf_reader.pages)
                
                if pdf_reader.metadata:
                    metadata = {
                        'title': pdf_reader.metadata.get('/Title', ''),
                        'author': pdf_reader.metadata.get('/Author', ''),
                        'creator': pdf_reader.metadata.get('/Creator', ''),
                        'creation_date': str(pdf_reader.metadata.get('/CreationDate', '')),
                    }
                
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
                
                return '\n\n'.join(text_parts), page_count, metadata
            except Exception as e:
                raise ValueError(f"Failed to parse PDF: {str(e)}")
        
        raise ValueError("No PDF parsing library available. Install PyPDF2 or pdfplumber.")
    
    def _parse_docx(self, content: bytes) -> tuple:
        """Parse DOCX file content"""
        if not DOCX_AVAILABLE:
            raise ValueError("python-docx library not available. Install it with: pip install python-docx")
        
        try:
            doc = Document(io.BytesIO(content))
            
            text_parts = []
            
            # Extract paragraphs
            for para in doc.paragraphs:
                if para.text.strip():
                    text_parts.append(para.text)
            
            # Extract tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = ' | '.join(cell.text.strip() for cell in row.cells if cell.text.strip())
                    if row_text:
                        text_parts.append(row_text)
            
            # Get metadata
            metadata = {}
            if doc.core_properties:
                metadata = {
                    'title': doc.core_properties.title or '',
                    'author': doc.core_properties.author or '',
                    'created': str(doc.core_properties.created) if doc.core_properties.created else '',
                    'modified': str(doc.core_properties.modified) if doc.core_properties.modified else '',
                }
            
            # Estimate page count (rough estimate based on content)
            text = '\n\n'.join(text_parts)
            page_count = max(1, len(text) // 3000)  # Rough estimate
            
            return text, page_count, metadata
            
        except Exception as e:
            raise ValueError(f"Failed to parse DOCX: {str(e)}")
    
    def _parse_txt(self, content: bytes) -> tuple:
        """Parse TXT file content"""
        # Try different encodings
        encodings = ['utf-8', 'utf-16', 'latin-1', 'cp1252']
        
        text = None
        for encoding in encodings:
            try:
                text = content.decode(encoding)
                break
            except UnicodeDecodeError:
                continue
        
        if text is None:
            raise ValueError("Failed to decode text file with supported encodings")
        
        # Estimate page count
        page_count = max(1, len(text) // 3000)
        
        metadata = {
            'encoding': encoding,
            'size_bytes': len(content)
        }
        
        return text, page_count, metadata
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize extracted text"""
        if not text:
            return ""
        
        # Remove null characters
        text = text.replace('\x00', '')
        
        # Normalize line endings
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        
        # Remove excessive newlines
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Remove excessive spaces
        text = re.sub(r' {2,}', ' ', text)
        
        # Remove leading/trailing whitespace from lines
        lines = [line.strip() for line in text.split('\n')]
        text = '\n'.join(lines)
        
        # Remove form feed characters
        text = text.replace('\f', '\n')
        
        return text.strip()
    
    def get_supported_extensions(self) -> set:
        """Return set of supported file extensions"""
        return self.SUPPORTED_EXTENSIONS.copy()
    
    def is_supported(self, filename: str) -> bool:
        """Check if a file type is supported"""
        extension = Path(filename).suffix.lower()
        return extension in self.SUPPORTED_EXTENSIONS


class DocumentChunker:
    """Utility class for chunking large documents"""
    
    def __init__(self, chunk_size: int = 4000, overlap: int = 200):
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def chunk_text(self, text: str) -> list:
        """
        Split text into overlapping chunks
        
        Args:
            text: Input text to chunk
        
        Returns:
            List of text chunks
        """
        if len(text) <= self.chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + self.chunk_size
            
            # Try to break at sentence boundary
            if end < len(text):
                # Look for sentence ending
                for sep in ['. ', '.\n', '? ', '?\n', '! ', '!\n']:
                    last_sep = text[start:end].rfind(sep)
                    if last_sep != -1:
                        end = start + last_sep + len(sep)
                        break
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            start = end - self.overlap
        
        return chunks
    
    def chunk_by_sections(self, text: str) -> list:
        """
        Split text by section headers
        
        Args:
            text: Input text to chunk
        
        Returns:
            List of (section_title, section_text) tuples
        """
        # Common section header patterns
        section_patterns = [
            r'^(\d+\.?\s+[A-Z][A-Za-z\s]+)$',  # "1. DEFINITIONS"
            r'^(ARTICLE\s+\d+[:\s]+.+)$',  # "ARTICLE 1: DEFINITIONS"
            r'^(SECTION\s+\d+[:\s]+.+)$',  # "SECTION 1: DEFINITIONS"
            r'^(CLAUSE\s+\d+[:\s]+.+)$',  # "CLAUSE 1: DEFINITIONS"
            r'^([A-Z][A-Z\s]+)$',  # "DEFINITIONS" (all caps)
        ]
        
        sections = []
        current_title = "Preamble"
        current_text = []
        
        for line in text.split('\n'):
            is_header = False
            
            for pattern in section_patterns:
                match = re.match(pattern, line.strip())
                if match:
                    # Save previous section
                    if current_text:
                        sections.append((current_title, '\n'.join(current_text)))
                    
                    current_title = match.group(1).strip()
                    current_text = []
                    is_header = True
                    break
            
            if not is_header:
                current_text.append(line)
        
        # Add last section
        if current_text:
            sections.append((current_title, '\n'.join(current_text)))
        
        return sections


def create_parser() -> DocumentParser:
    """Factory function to create document parser"""
    return DocumentParser()


def create_chunker(chunk_size: int = 4000, overlap: int = 200) -> DocumentChunker:
    """Factory function to create document chunker"""
    return DocumentChunker(chunk_size, overlap)
