import streamlit as st
import os
from modules.extractor import extract_document
from modules.vectorstore import VectorStore
from modules.qa import FinancialQA
from modules.ui import display_chat_interface, display_extracted_data
import tempfile

def main():
    st.set_page_config(
        page_title="Financial Document Q&A Assistant",
        page_icon="💰",
        layout="wide"
    )
    
    st.title("💰 Financial Document Q&A Assistant")
    st.markdown("Upload financial documents (PDF/Excel) and ask questions about the data")

    if 'vectorstore' not in st.session_state:
        st.session_state.vectorstore = None
    if 'qa_system' not in st.session_state:
        st.session_state.qa_system = None
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    if 'extracted_data' not in st.session_state:
        st.session_state.extracted_data = None

    with st.sidebar:
        st.header("📄 Document Upload")
        uploaded_file = st.file_uploader(
            "Choose a financial document",
            type=['pdf', 'xlsx', 'xls'],
            help="Upload PDF or Excel files containing financial statements"
        )
        
        if uploaded_file is not None:
            with st.spinner("Processing document..."):
                try:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
                        tmp_file.write(uploaded_file.getvalue())
                        tmp_file_path = tmp_file.name
                    
                    extracted_data = extract_document(tmp_file_path)
                    st.session_state.extracted_data = extracted_data
                    
                    vectorstore = VectorStore()
                    vectorstore.create_from_data(extracted_data)
                    vectorstore.save("vectorstore")
                    st.session_state.vectorstore = vectorstore
                    
                    st.session_state.qa_system = FinancialQA(vectorstore)
                    
                    os.unlink(tmp_file_path)
                    
                    st.success("✅ Document processed successfully!")
                    
                except Exception as e:
                    st.error(f"❌ Error processing document: {str(e)}")

    # Main content area
    if st.session_state.extracted_data is not None:
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.header("📊 Extracted Data")
            display_extracted_data(st.session_state.extracted_data)
        
        with col2:
            st.header("💬 Ask Questions")
            if st.session_state.qa_system is not None:
                display_chat_interface(st.session_state.qa_system)
            else:
                st.info("Please upload a document to start asking questions.")
    else:
        st.info("👆 Please upload a financial document using the sidebar to get started.")

if __name__ == "__main__":
    main()