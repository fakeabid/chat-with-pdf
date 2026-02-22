from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings, OllamaLLM
from langchain_chroma import Chroma
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
import shutil
import time
import os

app = FastAPI()

# This allows your React frontend to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variable to hold the RAG chain
# Once a PDF is uploaded, this gets built and reused for all questions
rag_chain = None

embeddings = OllamaEmbeddings(model="llama3.2")
llm = OllamaLLM(model="llama3.2")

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

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

def build_rag_chain(pdf_path: str):
    # Load and chunk the PDF
    loader = PyPDFLoader(pdf_path)
    pages = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    chunks = splitter.split_documents(pages)

    # Delete old vectorstore and rebuild fresh
    if os.path.exists("./chroma_db"):
        shutil.rmtree("./chroma_db")

    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory="./chroma_db"
    )

    retriever = vectorstore.as_retriever(search_kwargs={"k": 5})

    chain = (
        {"context": retriever | format_docs, "input": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    return chain


# Endpoint 1: Upload a PDF
@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    global rag_chain

    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed.")

    # Save the uploaded file temporarily
    temp_path = f"./temp_{file.filename}"
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Build the RAG chain from the uploaded PDF
    rag_chain = build_rag_chain(temp_path)

    # Clean up the temp file
    os.remove(temp_path)

    return {"message": f"'{file.filename}' uploaded and processed successfully."}

# Endpoint 2: Ask a question
class QuestionRequest(BaseModel):
    question: str

@app.post("/ask")
async def ask_question(request: QuestionRequest):
    global rag_chain

    if rag_chain is None:
        raise HTTPException(status_code=400, detail="No PDF uploaded yet. Please upload a PDF first.")

    def stream_response():
        for chunk in rag_chain.stream(request.question):
            yield chunk
            time.sleep(0.02)

    return StreamingResponse(stream_response(), media_type="text/plain")