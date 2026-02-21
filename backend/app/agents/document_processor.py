"""
Document Processor Agent - Handles various input formats
"""
import aiohttp
import io
from typing import Optional
from pathlib import Path
from PIL import Image
import PyPDF2
from docx import Document
from bs4 import BeautifulSoup
import html2text
import pytesseract
import base64

from app.agents.base import BaseAgent
from app.models.schemas import AgentContext, InputType
from app.core.config import settings


class DocumentProcessorAgent(BaseAgent):
    """Agent responsible for processing different document formats"""
    
    def __init__(self):
        super().__init__("DocumentProcessor")
        self.html_converter = html2text.HTML2Text()
        self.html_converter.ignore_links = False
        self.html_converter.ignore_images = False
    
    async def execute(self, context: AgentContext) -> AgentContext:
        """Process document based on input type"""
        
        # Check if we have multiple files
        if context.metadata.get('files'):
            # Process multiple files
            all_content = []
            files = context.metadata.get('files', [])
            
            for idx, file_info in enumerate(files, 1):
                file_path = file_info['path']
                file_type = file_info.get('type', '')
                filename = file_info['filename']
                
                # Additional safety: detect file type from actual file path
                actual_path = Path(file_path)
                if not actual_path.exists():
                    self.logger.error(f"File not found: {file_path}")
                    continue
                
                # Use actual file extension for routing (most reliable)
                actual_extension = actual_path.suffix.lower()
                
                self.logger.info(f"Processing file {idx}/{len(files)}: {filename} (extension: {actual_extension})")
                
                # Process based on actual file extension
                if actual_extension == '.pdf':
                    content = await self._process_pdf(file_path)
                elif actual_extension == '.docx':
                    content = await self._process_docx(file_path)
                elif actual_extension in ['.png', '.jpg', '.jpeg', '.gif', '.bmp']:
                    content = await self._process_image(file_path)
                elif actual_extension == '.txt':
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                else:
                    self.logger.warning(f"Unknown file type: {actual_extension} for {filename}")
                    continue
                
                if content:
                    all_content.append(f"=== Document: {filename} ===\n{content}\n")
            
            # Combine all content
            context.processed_content = "\n\n".join(all_content)
            self.logger.info(f"Processed {len(files)} files, combined content length: {len(context.processed_content)}")
            
        elif context.input_type == InputType.TEXT:
            context.processed_content = context.raw_content
            
        elif context.input_type == InputType.PDF:
            context.processed_content = await self._process_pdf(context.raw_content)
            
        elif context.input_type == InputType.DOCX:
            context.processed_content = await self._process_docx(context.raw_content)
            
        elif context.input_type == InputType.IMAGE:
            context.processed_content = await self._process_image(context.raw_content)
            
        elif context.input_type == InputType.URL:
            context.processed_content = await self._process_url(context.raw_content)
            
        elif context.input_type == InputType.FIGMA:
            context.processed_content = await self._process_figma(
                context.metadata.get('figma_file_key')
            )
        
        self.logger.info(
            f"Processed {context.input_type} input, "
            f"content length: {len(context.processed_content or '')}"
        )
        
        return context
    
    async def _process_pdf(self, file_path: str) -> str:
        """Extract text from PDF"""
        try:
            text_content = []
            
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text = page.extract_text()
                    if text.strip():
                        text_content.append(f"--- Page {page_num + 1} ---\n{text}")
            
            return "\n\n".join(text_content)
            
        except Exception as e:
            self.logger.error(f"Error processing PDF: {str(e)}")
            raise ValueError(f"Failed to process PDF: {str(e)}")
    
    async def _process_docx(self, file_path: str) -> str:
        """Extract text from DOCX"""
        try:
            doc = Document(file_path)
            text_content = []
            
            # Extract paragraphs
            for para in doc.paragraphs:
                if para.text.strip():
                    text_content.append(para.text)
            
            # Extract tables
            for table in doc.tables:
                for row in table.rows:
                    row_data = [cell.text.strip() for cell in row.cells]
                    text_content.append(" | ".join(row_data))
            
            return "\n\n".join(text_content)
            
        except Exception as e:
            self.logger.error(f"Error processing DOCX: {str(e)}")
            raise ValueError(f"Failed to process DOCX: {str(e)}")
    
    async def _process_image(self, file_path: str) -> str:
        """Extract text from image using OCR"""
        try:
            # Set tesseract path if configured
            if settings.TESSERACT_CMD:
                pytesseract.pytesseract.tesseract_cmd = settings.TESSERACT_CMD
            
            image = Image.open(file_path)
            
            # Perform OCR
            text = pytesseract.image_to_string(image)
            
            if not text.strip():
                self.logger.warning("No text extracted from image")
                return "No text content found in image"
            
            return text
            
        except Exception as e:
            self.logger.error(f"Error processing image: {str(e)}")
            # If OCR fails, return a message indicating it's an image
            return f"[Image file - OCR processing failed: {str(e)}]"
    
    async def _process_url(self, url: str) -> str:
        """Scrape and extract text from URL"""
        try:
            # Validate URL parameter
            if not url or not isinstance(url, str):
                raise ValueError(f"Invalid URL parameter: {type(url).__name__}. Expected string, got: {url}")
            
            url = url.strip()
            if not url.startswith(('http://', 'https://')):
                raise ValueError(f"URL must start with http:// or https://. Got: {url}")
            
            self.logger.info(f"Fetching URL: {url}")
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=30) as response:
                    if response.status != 200:
                        raise ValueError(f"Failed to fetch URL: HTTP {response.status}")
                    
                    html_content = await response.text()
            
            self.logger.info(f"Successfully fetched {len(html_content)} bytes from URL")
            
            # Parse HTML
            soup = BeautifulSoup(html_content, 'lxml')
            
            # Remove script and style elements
            for element in soup(['script', 'style', 'nav', 'footer', 'header']):
                element.decompose()
            
            # Get text
            text = soup.get_text(separator='\n', strip=True)
            
            # Clean up whitespace
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            text = '\n'.join(lines)
            
            self.logger.info(f"Extracted {len(text)} characters from URL")
            
            return text
            
        except aiohttp.ClientError as e:
            self.logger.error(f"Network error processing URL {url}: {str(e)}")
            raise ValueError(f"Failed to fetch URL: {str(e)}")
        except Exception as e:
            self.logger.error(f"Error processing URL {url}: {str(e)}")
            raise ValueError(f"Failed to process URL: {str(e)}")
    
    async def _process_figma(self, file_key: str) -> str:
        """
        Extract design information from Figma
        Note: Requires FIGMA_ACCESS_TOKEN in settings
        """
        try:
            if not settings.FIGMA_ACCESS_TOKEN:
                raise ValueError("Figma access token not configured")
            
            # Figma API endpoint
            url = f"https://api.figma.com/v1/files/{file_key}"
            
            headers = {
                'X-Figma-Token': settings.FIGMA_ACCESS_TOKEN
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, headers=headers) as response:
                    if response.status != 200:
                        raise ValueError(f"Figma API error: {response.status}")
                    
                    data = await response.json()
            
            # Extract relevant information
            extracted_info = []
            extracted_info.append(f"Design: {data.get('name', 'Untitled')}")
            
            # Process document structure
            document = data.get('document', {})
            extracted_info.append(self._extract_figma_nodes(document))
            
            return "\n\n".join(extracted_info)
            
        except Exception as e:
            self.logger.error(f"Error processing Figma: {str(e)}")
            raise ValueError(f"Failed to process Figma design: {str(e)}")
    
    def _extract_figma_nodes(self, node: dict, level: int = 0) -> str:
        """Recursively extract information from Figma nodes"""
        info = []
        indent = "  " * level
        
        node_type = node.get('type', 'UNKNOWN')
        node_name = node.get('name', 'Unnamed')
        
        info.append(f"{indent}- {node_type}: {node_name}")
        
        # Extract text content if present
        if 'characters' in node:
            info.append(f"{indent}  Text: {node['characters']}")
        
        # Process children recursively
        if 'children' in node:
            for child in node['children']:
                info.append(self._extract_figma_nodes(child, level + 1))
        
        return "\n".join(info)