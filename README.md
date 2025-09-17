# Financial Document Q&A Assistant

A Streamlit-based application that processes financial documents (PDF/Excel) and provides an interactive Q&A system using RAG (Retrieval Augmented Generation) with Ollama local LLMs.

## Features

- **Document Processing**: Extract text and tables from PDF and Excel files
- **Vector Search**: FAISS-based similarity search for relevant content
- **Natural Language Q&A**: Ask questions about financial data in plain English
- **Local LLM**: Uses Ollama for privacy-focused inference
- **Interactive UI**: Clean Streamlit interface with chat functionality

## Quick Start Guide

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/financial_qa_app.git
cd financial_qa_app
```

### 2. Set Up Python Environment

```bash
# Create a virtual environment (recommended)
python -m venv env

# Activate the virtual environment
# On Windows:
env\Scripts\activate
# On macOS/Linux:
source env/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note for Windows Users:** You may need to install additional system dependencies:

- Install Java for camelot-py (PDF table extraction)
- Install Microsoft Visual C++ Build Tools for some packages

### 4. Install and Set Up Ollama

1. **Download Ollama**:

   - Go to [https://ollama.ai](https://ollama.ai)
   - Download the installer for your OS (Windows/macOS/Linux)
   - Follow the installation instructions

2. **Start Ollama Service**:

   ```bash
   # Open a new terminal window and run:
   ollama serve
   ```

   This will start the Ollama API server on port 11434.

3. **Pull the Language Model**:
   ```bash
   # In a separate terminal window:
   ollama pull llama3.2
   ```
   This downloads the model (~5GB, one-time setup). You'll see a progress bar during download.

### 5. Run the Application

```bash
# Make sure your virtual environment is activated
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`.

## Project Structure

```
financial_qa_app/
├── app.py                # Main Streamlit entry point
├── requirements.txt      # Dependencies
├── README.md            # Setup instructions
├── modules/
│   ├── extractor.py     # PDF & Excel extraction logic
│   ├── vectorstore.py   # FAISS index: build, search
│   ├── qa.py           # RAG pipeline (retriever + Ollama)
│   └── ui.py           # UI helper functions
└── data/               # Uploaded documents storage
```

## Usage

1. **Upload Document**: Use the sidebar to upload PDF or Excel files containing financial statements
2. **View Extracted Data**: Review extracted tables and text in the left panel
3. **Ask Questions**: Use natural language to query your financial data:
   - "What is the total revenue?"
   - "Show me the expenses breakdown"
   - "What is the net profit margin?"
   - "Compare Q1 vs Q2 performance"

## Supported Document Types

- **PDF**: Financial statements with text and tables
- **Excel**: Multi-sheet workbooks (.xlsx, .xls)
- **Content**: Income statements, balance sheets, cash flow statements

## Configuration Options

### Changing the LLM Model

You can use a different Ollama model by:

1. Pulling the model:

   ```bash
   ollama pull mistral
   ```

2. Updating `modules/qa.py`:
   ```python
   # Change this line in the __init__ method
   def __init__(self, vectorstore, model_name: str = "mistral", ...):
   ```

### Advanced Settings

Edit these files to customize behavior:

- **Vector Embeddings**: `modules/vectorstore.py`

  ```python
  # Change embedding model or chunk size
  self.text_splitter = RecursiveCharacterTextSplitter(
      chunk_size=512,  # Adjust for memory/performance tradeoff
      chunk_overlap=100
  )
  ```

- **Prompt Template**: `modules/qa.py`
  ```python
  # Modify the prompt template to adjust response style
  def _create_prompt_template(self) -> PromptTemplate:
      # Edit template string for different prompt styles
  ```

## Troubleshooting Guide

### Ollama Connection Issues

**Problem**: "Ollama is not running" error

**Solutions**:

1. Check if Ollama service is running:

   ```bash
   # On Windows
   curl http://localhost:11434/api/version
   ```

2. Start or restart Ollama:

   ```bash
   # In a separate terminal
   ollama serve
   ```

3. Verify model is downloaded:
   ```bash
   ollama list
   ```

### Memory/Performance Issues

If you encounter out-of-memory errors with large documents:

1. Reduce chunk size in `modules/vectorstore.py`
2. Process smaller documents
3. Use a lighter LLM model:
   ```bash
   ollama pull gemma:1b
   ```
   Then update the model name in `modules/qa.py`

## Technical Architecture

The system uses a modular RAG (Retrieval Augmented Generation) architecture:

1. **Document Processing Pipeline**:

   - **Text Extraction**: Uses `pdfplumber` for PDF text extraction
   - **Table Extraction**: Uses `camelot-py` to identify and extract tabular data
   - **Excel Processing**: Uses `pandas` with `openpyxl` for spreadsheet analysis

2. **Vector Database**:

   - **Text Chunking**: Splits documents into semantic chunks (~512 characters)
   - **Embedding Generation**: Uses HuggingFace's sentence-transformers model
   - **Similarity Search**: Uses Facebook AI FAISS for efficient vector search
   - **Local Storage**: Saves vectors for reuse and persistence

3. **Question Answering**:

   - **Context Retrieval**: Finds relevant chunks using semantic search
   - **Prompt Engineering**: Contextualizes queries for financial domain
   - **LLM Processing**: Uses Ollama for on-device inference
   - **Source Attribution**: Provides references to document sections

4. **User Interface**:
   - **Interactive Chat**: Streamlit-based conversation interface
   - **Document Preview**: Displays extracted content for verification
   - **Confidence Levels**: Indicates reliability of generated responses

## System Requirements

- **Processor**: Modern multi-core CPU (4+ cores recommended)
- **Memory**:
  - Minimum: 8GB RAM
  - Recommended: 16GB+ RAM for larger documents
- **Storage**:
  - ~10GB for application and dependencies
  - ~5GB for LLM model files
- **Operating System**:
  - Windows 10/11
  - macOS 10.15+
  - Linux (Ubuntu 20.04+ or similar)
- **Python**: Version 3.9+ (3.10 recommended)


### Directory Structure Explained

- **modules/extractor.py**: Document parsing and extraction logic
  - PDF text and table extraction
  - Excel multi-sheet processing
- **modules/vectorstore.py**: Vector database management
  - Text chunking and embedding
  - FAISS index management
  - Similarity search implementation
- **modules/qa.py**: Question-answering pipeline
  - Ollama API integration
  - Context formatting and prompt engineering
  - Response generation and confidence scoring
- **modules/ui.py**: User interface components
  - Streamlit layout and components
  - Source display and chat interface
  - Document preview rendering

### Testing

```bash
# Test document extraction with sample files
python -m modules.extractor path/to/document.pdf

# Test vector search capabilities
python -m modules.vectorstore

# Verify Ollama connection and model availability
python -m modules.qa
```

## Support & Troubleshooting

For issues and questions:

1. **Check Prerequisites**:

   - Verify Ollama is running with `curl http://localhost:11434/api/version`
   - Confirm model is downloaded with `ollama list`
   - Check all Python dependencies are installed

2. **Common Issues**:

   - **"No module found" errors**: Reinstall dependencies or check virtual environment
   - **"Failed to connect to Ollama"**: Ensure Ollama service is running
   - **Memory errors**: Reduce document size or chunk parameters
   - **Slow performance**: Try a smaller LLM model or optimize chunking

3. **Getting Help**:
   - Check the issue tracker on GitHub
   - Provide detailed error messages and system information
   - Include sample documents (with sensitive data removed)
