"""
Export Service - Convert extracted data to Excel
"""
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from typing import Dict, List
import logging
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)


class ExportService:
    """Export extracted data to Excel format"""
    
    def export_to_excel(
        self,
        data: Dict,
        output_path: str,
        include_metadata: bool = True
    ) -> Dict:
        """
        Export extraction results to Excel
        
        Args:
            data: Extraction results from any processor
            output_path: Path for output Excel file
            include_metadata: Include metadata sheet
            
        Returns:
            Export status
        """
        logger.info(f"Exporting data to Excel: {output_path}")
        
        try:
            wb = Workbook()
            wb.remove(wb.active)  # Remove default sheet
            
            # Determine data type and process accordingly
            if data.get('pdf_type'):
                self._export_pdf_data(wb, data)
            elif data.get('file_type') == 'excel':
                self._export_excel_data(wb, data)
            elif data.get('file_type') == 'word':
                self._export_word_data(wb, data)
            else:
                # Generic export
                self._export_generic_data(wb, data)
            
            # Add metadata sheet
            if include_metadata:
                self._add_metadata_sheet(wb, data)
            
            # Save workbook
            wb.save(output_path)
            logger.info(f"Excel file saved successfully: {output_path}")
            
            return {
                'success': True,
                'output_path': output_path,
                'sheets_created': len(wb.sheetnames)
            }
            
        except Exception as e:
            logger.error(f"Export failed: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _export_pdf_data(self, wb: Workbook, data: Dict):
        """Export PDF extraction data"""
        for page in data.get('pages', []):
            page_num = page['page_number']
            ws = wb.create_sheet(f"Page_{page_num}")
            
            # Add headers
            ws['A1'] = 'Extracted Text'
            ws['A1'].font = Font(bold=True, size=12)
            
            # Add text
            ws['A2'] = page.get('text', '')
            ws['A2'].alignment = Alignment(wrap_text=True, vertical='top')
            
            # If there are tables, add them
            if 'tables' in page and page['tables']:
                row_offset = 5
                for i, table in enumerate(page['tables']):
                    ws[f'A{row_offset}'] = f'Table {i + 1}'
                    ws[f'A{row_offset}'].font = Font(bold=True)
                    row_offset += 1
                    
                    # Add table data
                    for row_data in table:
                        for col_idx, cell_value in enumerate(row_data):
                            ws.cell(row_offset, col_idx + 1, cell_value)
                        row_offset += 1
                    row_offset += 2
            
            # Adjust column width
            ws.column_dimensions['A'].width = 100
    
    def _export_excel_data(self, wb: Workbook, data: Dict):
        """Export Excel data (re-export)"""
        for sheet in data.get('sheets', []):
            ws = wb.create_sheet(sheet['sheet_name'])
            
            # Add column headers
            for col_idx, col_name in enumerate(sheet['column_names'], 1):
                cell = ws.cell(1, col_idx, col_name)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color='CCCCCC', fill_type='solid')
            
            # Add data
            for row_idx, row_data in enumerate(sheet['data'], 2):
                for col_idx, col_name in enumerate(sheet['column_names'], 1):
                    ws.cell(row_idx, col_idx, row_data.get(col_name, ''))
    
    def _export_word_data(self, wb: Workbook, data: Dict):
        """Export Word document data"""
        # Text sheet
        ws_text = wb.create_sheet("Text_Content")
        ws_text['A1'] = 'Paragraph'
        ws_text['B1'] = 'Style'
        ws_text['A1'].font = Font(bold=True)
        ws_text['B1'].font = Font(bold=True)
        
        for idx, para in enumerate(data.get('paragraphs', []), 2):
            ws_text[f'A{idx}'] = para['text']
            ws_text[f'B{idx}'] = para['style']
        
        ws_text.column_dimensions['A'].width = 80
        ws_text.column_dimensions['B'].width = 20
        
        # Tables sheets
        for table in data.get('tables', []):
            ws_table = wb.create_sheet(f"Table_{table['table_index'] + 1}")
            
            for row_idx, row_data in enumerate(table['data'], 1):
                for col_idx, cell_value in enumerate(row_data, 1):
                    ws_table.cell(row_idx, col_idx, cell_value)
    
    def _export_generic_data(self, wb: Workbook, data: Dict):
        """Export generic data"""
        ws = wb.create_sheet("Extracted_Data")
        
        # Convert dict to readable format
        row = 1
        for key, value in data.items():
            ws[f'A{row}'] = str(key)
            ws[f'B{row}'] = str(value)
            ws[f'A{row}'].font = Font(bold=True)
            row += 1
        
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 80
    
    def _add_metadata_sheet(self, wb: Workbook, data: Dict):
        """Add metadata sheet with extraction info"""
        ws = wb.create_sheet("Metadata", 0)  # Insert as first sheet
        
        # Title
        ws['A1'] = 'Document Extraction Metadata'
        ws['A1'].font = Font(bold=True, size=14)
        
        # Metadata
        metadata = [
            ('Extraction Date', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
            ('Source Type', data.get('pdf_type') or data.get('file_type', 'Unknown')),
            ('Total Pages/Sheets', data.get('total_pages') or data.get('total_sheets', 'N/A')),
            ('Success', 'Yes' if data.get('success') else 'No'),
        ]
        
        # Add OCR confidence if available
        if 'pages' in data:
            avg_conf = []
            for page in data['pages']:
                if 'confidence' in page:
                    avg_conf.append(page['confidence'])
            if avg_conf:
                metadata.append(('Average OCR Confidence', f"{sum(avg_conf)/len(avg_conf):.2f}%"))
        
        row = 3
        for key, value in metadata:
            ws[f'A{row}'] = key
            ws[f'B{row}'] = value
            ws[f'A{row}'].font = Font(bold=True)
            row += 1
        
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 40
