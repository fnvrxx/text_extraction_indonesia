"""
Word Document Processor
"""
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from typing import Dict, List
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class WordProcessor:
    """Process Word documents and extract data"""
    
    def process_word(self, file_path: str) -> Dict:
        """
        Extract data from Word document
        
        Args:
            file_path: Path to Word file (.docx)
            
        Returns:
            Extraction results
        """
        logger.info(f"Processing Word document: {file_path}")
        
        if not Path(file_path).exists():
            return {
                'success': False,
                'error': 'File not found'
            }
        
        try:
            doc = Document(file_path)
            
            # Extract paragraphs
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append({
                        'text': para.text,
                        'style': para.style.name
                    })
            
            # Extract tables
            tables_data = []
            for i, table in enumerate(doc.tables):
                table_data = []
                
                for row in table.rows:
                    row_data = [cell.text for cell in row.cells]
                    table_data.append(row_data)
                
                tables_data.append({
                    'table_index': i,
                    'rows': len(table.rows),
                    'columns': len(table.columns),
                    'data': table_data
                })
            
            # Combine all text
            full_text = '\n\n'.join([p['text'] for p in paragraphs])
            
            logger.info(f"Extracted {len(paragraphs)} paragraphs and {len(tables_data)} tables")
            
            return {
                'success': True,
                'file_type': 'word',
                'total_paragraphs': len(paragraphs),
                'total_tables': len(tables_data),
                'paragraphs': paragraphs,
                'tables': tables_data,
                'full_text': full_text
            }
            
        except Exception as e:
            logger.error(f"Word processing failed: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
