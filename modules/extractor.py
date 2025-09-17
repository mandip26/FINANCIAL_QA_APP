import pdfplumber
import camelot
import pandas as pd
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

class DocumentExtractor:
    @staticmethod
    def extract_pdf_text(filepath: str) -> str:
        try:
            all_text = ""
            with pdfplumber.open(filepath) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        all_text += text + "\n"
            return all_text
        except Exception as e:
            logger.error(f"Error extracting PDF text: {str(e)}")
            return ""
    
    @staticmethod
    def extract_pdf_tables(filepath: str) -> List[pd.DataFrame]:
        try:
            tables = camelot.read_pdf(filepath, pages='all', flavor='lattice')
            if len(tables) == 0:
                tables = camelot.read_pdf(filepath, pages='all', flavor='stream')
            
            dataframes = []
            for table in tables:
                df = table.df
                df = df.dropna(how='all').dropna(axis=1, how='all')
                if not df.empty:
                    dataframes.append(df)
            
            return dataframes
        except Exception as e:
            logger.error(f"Error extracting PDF tables: {str(e)}")
            return []
    
    @staticmethod
    def extract_excel_data(filepath: str) -> Dict[str, pd.DataFrame]:
        try:
            excel_data = pd.read_excel(filepath, sheet_name=None)
            
            cleaned_data = {}
            for sheet_name, df in excel_data.items():
                df = df.dropna(how='all').dropna(axis=1, how='all')
                if not df.empty:
                    cleaned_data[sheet_name] = df
            
            return cleaned_data
        except Exception as e:
            logger.error(f"Error extracting Excel data: {str(e)}")
            return {}

def extract_document(filepath: str) -> Dict[str, Any]:
    extractor = DocumentExtractor()
    extracted_data = {
        'filepath': filepath,
        'text_content': '',
        'tables': [],
        'excel_sheets': {},
        'file_type': filepath.lower().split('.')[-1]
    }
    
    try:
        if filepath.lower().endswith('.pdf'):
            extracted_data['text_content'] = extractor.extract_pdf_text(filepath)
            
            extracted_data['tables'] = extractor.extract_pdf_tables(filepath)
            
        elif filepath.lower().endswith(('.xlsx', '.xls')):
            extracted_data['excel_sheets'] = extractor.extract_excel_data(filepath)

            text_parts = []
            for sheet_name, df in extracted_data['excel_sheets'].items():
                text_parts.append(f"\n--- Sheet: {sheet_name} ---\n")
                text_parts.append(df.to_string())
            
            extracted_data['text_content'] = '\n'.join(text_parts)
        
        else:
            raise ValueError(f"Unsupported file type: {filepath.split('.')[-1]}")
    
    except Exception as e:
        logger.error(f"Error extracting document {filepath}: {str(e)}")
        raise
    
    return extracted_data