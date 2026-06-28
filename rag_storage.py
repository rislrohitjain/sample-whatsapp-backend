import json
import os
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import OllamaEmbeddings
from langchain_core.documents import Document

def load_documents_from_json(file_path):
    """Loads JSON data and converts it into LangChain Document objects."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Could not find the data file at {file_path}")
        
    with open(file_path, "r", encoding="utf-8") as f:
        raw_data = json.load(f)
    
    # Dynamically convert your 2000+ JSON records into LangChain Documents
    documents = [
        Document(
            page_content=item["page_content"], 
            metadata=item.get("metadata", {})
        )
        for item in raw_data
    ]
    return documents

def build_vector_db():
    # Initialize offline embedding model
    embeddings = OllamaEmbeddings(model="nomic-embed-text")

    # Load your 2000+ records cleanly from the external file
    print("📂 Loading data from JSON file...")
    rsos_documents = load_documents_from_json("data.json")
    print(f"📋 Loaded {len(rsos_documents)} documents successfully.")

    # Save the vector database entirely on your local drive inside a folder named 'chroma_db'
    print("⏳ Processing and embedding data locally. Please wait...")
    Chroma.from_documents(
        documents=rsos_documents, 
        embedding=embeddings, 
        persist_directory="./chroma_db"
    )
    print("✅ Local Vector Database built successfully inside './chroma_db'.")

if __name__ == "__main__":
    build_vector_db()