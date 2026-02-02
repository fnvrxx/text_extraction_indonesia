"""
Excel File Processor
"""
import pandas as pd
import openpyxl
from typing import Dict, List
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class ExcelProcessor:
    """Process Excel files and extract data"""
    
    def process_excel(self, file_path: str) -> Dict:
        """
        Extract data from Excel file
        
        Args:
            file_path: Path to Excel file
            
        Returns:
            Extraction results
        """
        logger.info(f"Processing Excel file: {file_path}")
        
        if not Path(file_path).exists():
            return {
                'success': False,
                'error': 'File not found'
            }
        
        try:
            # Load workbook
            wb = openpyxl.load_workbook(file_path, data_only=True)
            
            sheets_data = []
            
            for sheet_name in wb.sheetnames:
                logger.info(f"Processing sheet: {sheet_name}")
                
                # Read with pandas for easier data manipulation
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                
                # Convert to dict
                data = df.to_dict(orient='records')
                
                # Get sheet info
                ws = wb[sheet_name]
                
                sheet_info = {
                    'sheet_name': sheet_name,
                    'rows': len(df),
                    'columns': len(df.columns),
                    'column_names': list(df.columns),
                    'data': data,
                    'has_merged_cells': len(ws.merged_cells.ranges) > 0
                }
                
                sheets_data.append(sheet_info)
            
            logger.info(f"Extracted {len(sheets_data)} sheets from Excel")
            
            return {
                'success': True,
                'file_type': 'excel',
                'total_sheets': len(sheets_data),
                'sheets': sheets_data
            }
            
        except Exception as e:
            logger.error(f"Excel processing failed: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
