from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings, OllamaLLM
from langchain_chroma import Chroma
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

# Step 1: Load and chunk the PDF
loader = PyPDFLoader("document.pdf")
pages = loader.load()

splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)
chunks = splitter.split_documents(pages)

# Step 2: Load the vectorstore
embeddings = OllamaEmbeddings(model="llama3.2")
vectorstore = Chroma(
    embedding_function=embeddings,
    persist_directory="./chroma_db"
)

# Step 3: Set up the LLM
llm = OllamaLLM(model="llama3.2")

# Step 4: Define the prompt
# This is what the LLM sees - {context} gets filled with retrieved chunks
# and {input} gets filled with the user's question
system_prompt = (
    "Use the following context to answer the question. "
    "If the answer isn't in the context, say you don't know. "
    "Keep the answer concise.\n\n"
    "Context: {context}"
)
prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),
    ("human", "{input}")
])

# Step 5: Build the chain
retriever = vectorstore.as_retriever(search_kwargs={"k": 5})

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

rag_chain = (
    {"context": retriever | format_docs, "input": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)

# Step 6: Ask a question
query = "Describe Harry's relationship with Professor Snape."

docs = retriever.invoke(query)
print("--- Retrieved chunks ---")
for i, doc in enumerate(docs):
    print(f"\nChunk {i+1}:\n{doc.page_content[:300]}")

answer = rag_chain.invoke(query)

print(f"Question: {query}")
print(f"\nAnswer: {answer}")