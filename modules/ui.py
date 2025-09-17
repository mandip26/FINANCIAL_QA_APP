import streamlit as st
import pandas as pd
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

def display_chat_interface(qa_system):
    """Display the chat interface for asking questions."""
    
    if not qa_system.check_ollama_connection():
        st.error("❌ Ollama is not running. Please start Ollama service.")
        st.info("Run `ollama serve` in terminal, then refresh this page.")
        return
    
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])
            if message["role"] == "assistant" and "sources" in message:
                display_sources(message["sources"])
    
    if prompt := st.chat_input("Ask about the financial data..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)
        
        with st.chat_message("assistant"):
            with st.spinner("Analyzing document..."):
                result = qa_system.ask(prompt)
                
                st.write(result["answer"])
                
                confidence_color = {
                    "high": "🟢",
                    "medium": "🟡", 
                    "low": "🔴",
                    "error": "⚠️"
                }
                st.caption(f"Confidence: {confidence_color.get(result['confidence'], '❓')} {result['confidence']}")
                
                if result["sources"]:
                    display_sources(result["sources"])
                
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": result["answer"],
                    "sources": result["sources"],
                    "confidence": result["confidence"]
                })

def display_sources(sources):
    """Display source documents in an expandable section."""
    if not sources:
        return
        
    with st.expander(f"📚 View {len(sources)} source(s)"):
        for i, doc in enumerate(sources):
            st.subheader(f"Source {i+1}")
            st.text(f"Type: {doc.metadata.get('type', 'Unknown')}")
            
            content = doc.page_content
            if len(content) > 500:
                content = content[:500] + "..."
            st.text_area(f"Content {i+1}", content, height=100, key=f"source_{i}_{hash(content[:50])}")
            
            if i < len(sources) - 1:
                st.divider()

def display_extracted_data(extracted_data: Dict[str, Any]):
    
    st.subheader("📄 File Information")
    st.text(f"Type: {extracted_data.get('file_type', 'Unknown').upper()}")
    
    if extracted_data.get('text_content'):
        text_preview = extracted_data['text_content'][:300] + "..." if len(extracted_data['text_content']) > 300 else extracted_data['text_content']
        
        with st.expander("📝 Text Content Preview"):
            st.text(text_preview)
    
    if extracted_data.get('tables'):
        st.subheader(f"📊 Tables ({len(extracted_data['tables'])})")
        for i, table in enumerate(extracted_data['tables']):
            if isinstance(table, pd.DataFrame) and not table.empty:
                with st.expander(f"Table {i+1}"):
                    # Convert all object columns to string to avoid PyArrow conversion issues
                    safe_df = table.copy()
                    for col in safe_df.select_dtypes(include=['object']):
                        safe_df[col] = safe_df[col].astype(str)
                    st.dataframe(safe_df, width='stretch')
    
    if extracted_data.get('excel_sheets'):
        st.subheader(f"📈 Excel Sheets ({len(extracted_data['excel_sheets'])})")
        
        sheet_names = list(extracted_data['excel_sheets'].keys())
        selected_sheet = st.selectbox("Select sheet to view:", sheet_names)
        
        if selected_sheet:
            df = extracted_data['excel_sheets'][selected_sheet]
            
            # Convert all object columns to string to avoid PyArrow conversion issues
            safe_df = df.copy()
            for col in safe_df.select_dtypes(include=['object']):
                safe_df[col] = safe_df[col].astype(str)
            
            st.dataframe(safe_df, width='stretch')
            
            numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
            if numeric_cols:
                with st.expander("📊 Summary Statistics"):
                    st.dataframe(df[numeric_cols].describe())

def display_model_status():
    """Display Ollama model status."""
    st.subheader("🤖 Model Status")
    
    st.info("Model: Ollama (Local)")
    st.success("✅ Ready for questions")

def show_sample_questions():
    """Show sample questions users can ask."""
    st.subheader("💡 Sample Questions")
    
    # Common financial analysis questions
    sample_questions = [
        "What's our total revenue this period?",
        "Break down our major expenses",
        "What's the bottom line profit/loss?",
        "Show the cash flow summary",
        "Give me an overview of our assets",
        "How do revenues compare to expenses?",
        "What's our current gross margin?",
        "Show key financial metrics"
    ]
    
    cols = st.columns(2)
    for i, question in enumerate(sample_questions):
        with cols[i % 2]:
            if st.button(question, key=f"sample_q_{i}"):
                st.session_state.messages.append({"role": "user", "content": question})
                st.rerun()