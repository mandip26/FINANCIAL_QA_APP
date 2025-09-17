from typing import Dict, List, Any
from langchain.prompts import PromptTemplate
from langchain.schema import Document
import requests
import json
import logging

logger = logging.getLogger(__name__)

class FinancialQA:
    
    def __init__(self, vectorstore, model_name: str = "gemma3:1b", ollama_base_url: str = "http://localhost:11434"):
        self.vectorstore = vectorstore
        self.model_name = model_name
        self.ollama_base_url = ollama_base_url
        self.prompt_template = self._create_prompt_template()
    
    def _create_prompt_template(self) -> PromptTemplate:
        # Create a focused prompt template for financial analysis
        template = """You are analyzing financial documents and data. Answer questions using the given context.

        Important:
        - Include specific financial metrics and numbers when available
        - Be upfront if information isn't in the context
        - Pay attention to key metrics: revenue, costs, profits, cash flows etc.
        - Keep responses accurate and data-focused  
        - Reference relevant sections when citing data

        Context:
        {context}

        Question: {question}

        Answer:"""
        
        return PromptTemplate(
            template=template,
            input_variables=["context", "question"]
        )
    
    def _call_ollama(self, prompt: str) -> str:
        try:
            response = requests.post(
                f"{self.ollama_base_url}/api/generate",
                json={
                    "model": self.model_name,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.2,
                        "top_p": 0.9,
                        "max_tokens": 512
                    }
                },
                timeout=30
            )
            response.raise_for_status()
            return response.json()["response"]
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Ollama API error: {str(e)}")
            return f"Error connecting to Ollama: {str(e)}"
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
            return f"Unexpected error: {str(e)}"
    
    def ask(self, question: str) -> Dict[str, Any]:
        """Process question and return answer with sources."""
        try:
            # Retrieve relevant documents
            relevant_docs = self.vectorstore.search(question, k=3)
            
            if not relevant_docs:
                return {
                    "answer": "No relevant information found in the uploaded document.",
                    "sources": [],
                    "confidence": "low"
                }
            
            # Prepare context
            context = self._prepare_context(relevant_docs)
            
            # Generate prompt
            prompt = self.prompt_template.format(
                context=context,
                question=question
            )
            
            # Get answer from Ollama
            answer = self._call_ollama(prompt)
            
            return {
                "answer": answer,
                "sources": relevant_docs,
                "confidence": self._assess_confidence(relevant_docs, question)
            }
            
        except Exception as e:
            logger.error(f"Error in QA processing: {str(e)}")
            return {
                "answer": f"Error processing question: {str(e)}",
                "sources": [],
                "confidence": "error"
            }
    
    def _prepare_context(self, documents: List[Document]) -> str:
        """Prepare context from retrieved documents."""
        context_parts = []
        
        for i, doc in enumerate(documents, 1):
            doc_type = doc.metadata.get('type', 'unknown')
            source_info = f"Source {i} ({doc_type}):"
            
            content = doc.page_content.strip()
            if len(content) > 800:  # Truncate if too long
                content = content[:800] + "..."
            
            context_parts.append(f"{source_info}\n{content}")
        
        return "\n\n".join(context_parts)
    
    def _assess_confidence(self, documents: List[Document], question: str) -> str:
        """Assess confidence level based on retrieved documents."""
        if not documents:
            return "low"
        
        # Simple heuristic based on content similarity
        question_lower = question.lower()
        financial_keywords = [
            'revenue', 'profit', 'loss', 'income', 'expense', 'cost',
            'asset', 'liability', 'cash', 'flow', 'balance', 'statement',
            'sales', 'tax', 'interest', 'debt', 'equity', 'margin'
        ]
        
        keyword_matches = sum(1 for kw in financial_keywords if kw in question_lower)
        
        if keyword_matches >= 2 and len(documents) >= 2:
            return "high"
        elif keyword_matches >= 1:
            return "medium"
        else:
            return "low"
    
    def check_ollama_connection(self) -> bool:
        try:
            response = requests.get(f"{self.ollama_base_url}/api/version", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def list_available_models(self) -> List[str]:
        try:
            response = requests.get(f"{self.ollama_base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get("models", [])
                return [model["name"] for model in models]
            return []
        except:
            return []