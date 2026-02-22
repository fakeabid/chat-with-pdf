from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

# Load the PDF
loader = PyPDFLoader("english.pdf")
pages = loader.load()

print(f"Total pages loaded: {len(pages)}")
print(f"\nFirst page preview:\n{pages[0].page_content[:300]}")

# Split into chunks
splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50,
)

chunks = splitter.split_documents(pages)

print(f"\nTotal chunks created: {len(chunks)}")
print(f"\nFirst chunk:\n{chunks[0].page_content}")
print(f"\nSecond chunk:\n{chunks[1].page_content}")
