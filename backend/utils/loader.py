import re
from PyPDF2 import PdfReader
from tqdm import tqdm
from langchain.text_splitter import RecursiveCharacterTextSplitter

def load_pdf_text(pdf_path: str) -> str:
    """Load and extract text from PDF with progress tracking"""
    reader = PdfReader(pdf_path)
    text = ""
    print(f"📖 Processing {len(reader.pages)} pages...")
    for page in tqdm(reader.pages):
        text += page.extract_text()
    return clean_text(text)

def clean_text(text: str) -> str:
    """Clean and normalize text"""
    text = re.sub(r'\s+', ' ', text)  # Remove extra whitespace
    text = re.sub(r'[^\x00-\x7F]+', ' ', text)  # Remove non-ASCII
    return text.strip()

def chunk_text(text: str, 
              chunk_size: int = 500,
              chunk_overlap: int = 50) -> list[str]:
    """Split text into manageable chunks"""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len
    )
    return splitter.split_text(text)