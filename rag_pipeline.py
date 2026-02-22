from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma

# Step 1: Load the PDF
loader = PyPDFLoader("Harry Potter Book 1 .pdf")
pages = loader.load()
print(f"Loaded {len(pages)} pages")

# Step 2: Split into chunks
splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)
chunks = splitter.split_documents(pages)
print(f"Created {len(chunks)} chunks")

# Step 3: Embed and store in ChromaDB
# This converts each chunk into a vector and stores it
print("Embedding chunks... this may take a minute")
embeddings = OllamaEmbeddings(model="llama3.2")
vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory="./chroma_db"
)
print("Stored in ChromaDB successfully")
