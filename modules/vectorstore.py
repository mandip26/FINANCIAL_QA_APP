import os
from typing import List, Dict, Any
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
import pandas as pd
import logging

logger = logging.getLogger(__name__)

class VectorStore:   
    def __init__(self, embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.embedding_model = embedding_model
        self.embeddings = HuggingFaceEmbeddings(model_name=embedding_model)
        self.vectorstore = None
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=512,
            chunk_overlap=100,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
    
    def create_from_data(self, extracted_data: Dict[str, Any]) -> None:
        try:
            documents = self._prepare_documents(extracted_data)
            if not documents:
                raise ValueError("No documents to process")
            
            # Split documents into chunks
            chunks = self.text_splitter.split_documents(documents)
            
            # Create FAISS vectorstore
            self.vectorstore = FAISS.from_documents(chunks, self.embeddings)
            logger.info(f"Created vectorstore with {len(chunks)} chunks")
            
        except Exception as e:
            logger.error(f"Error creating vectorstore: {str(e)}")
            raise
    
    def _prepare_documents(self, extracted_data: Dict[str, Any]) -> List[Document]:
        documents = []
        
        # Process text content
        if extracted_data.get('text_content'):
            doc = Document(
                page_content=extracted_data['text_content'],
                metadata={
                    'source': extracted_data.get('filepath', 'unknown'),
                    'type': 'text'
                }
            )
            documents.append(doc)
        
        if extracted_data.get('tables'):
            for i, table in enumerate(extracted_data['tables']):
                if isinstance(table, pd.DataFrame) and not table.empty:
                    table_text = self._dataframe_to_text(table, f"Table {i+1}")
                    doc = Document(
                        page_content=table_text,
                        metadata={
                            'source': extracted_data.get('filepath', 'unknown'),
                            'type': 'table',
                            'table_id': i
                        }
                    )
                    documents.append(doc)
        
        if extracted_data.get('excel_sheets'):
            for sheet_name, df in extracted_data['excel_sheets'].items():
                if isinstance(df, pd.DataFrame) and not df.empty:
                    sheet_text = self._dataframe_to_text(df, sheet_name)
                    doc = Document(
                        page_content=sheet_text,
                        metadata={
                            'source': extracted_data.get('filepath', 'unknown'),
                            'type': 'excel_sheet',
                            'sheet_name': sheet_name
                        }
                    )
                    documents.append(doc)
        
        return documents
    
    def _dataframe_to_text(self, df: pd.DataFrame, title: str) -> str:
        # Convert dataframe to searchable text format
        text_parts = [f"\n--- {title} ---"]
        
        # Add column headers
        headers = df.columns.tolist()
        text_parts.append("Columns: " + ", ".join(str(h) for h in headers))
        
        # Process each row
        for idx, row in df.iterrows():
            row_text = []
            for col, val in row.items():
                # Skip empty/NA values
                if pd.notna(val) and str(val).strip():
                    row_text.append(f"{col}: {val}")
            
            # Only add non-empty rows
            if row_text:
                text_parts.append(f"Entry {idx}: " + " | ".join(row_text))
        
        numeric_cols = df.select_dtypes(include=['number']).columns
        if len(numeric_cols) > 0:
            text_parts.append("\nSummary Statistics:")
            for col in numeric_cols:
                if df[col].notna().sum() > 0:
                    stats = f"{col}: Sum={df[col].sum():.2f}, Mean={df[col].mean():.2f}, Max={df[col].max():.2f}, Min={df[col].min():.2f}"
                    text_parts.append(stats)
        
        return "\n".join(text_parts)
    
    def search(self, query: str, k: int = 3) -> List[Document]:
        if not self.vectorstore:
            raise ValueError("Vectorstore not initialized")
        
        return self.vectorstore.similarity_search(query, k=k)
    
    def save(self, path: str) -> None:
        if self.vectorstore:
            full_path = os.path.join("data", path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            self.vectorstore.save_local(full_path)
    
    def load(self, path: str) -> None:
        if os.path.exists(path):
            self.vectorstore = FAISS.load_local(
                path, 
                self.embeddings, 
                allow_dangerous_deserialization=True
            )