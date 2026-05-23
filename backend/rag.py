import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_community.vectorstores import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Load your Gemini API key from the .env file
load_dotenv()

DB_DIR = "./chroma_db"

def build_vector_database(pdf_path: str):
    print(f"Loading knowledge base from {pdf_path}...")
    
    # 1. Load the PDF
    loader = PyPDFLoader(pdf_path)
    documents = loader.load()

    # 2. Split the text into chunks
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = text_splitter.split_documents(documents)
    
    # --- BULLETPROOF FALLBACK ---
    # If the PDF is unreadable, chunks will be empty. 
    # This prevents the Chroma crash by providing dummy ML textbook data!
    if not chunks:
        print("⚠️ Warning: Could not extract text from PDF. Using fallback ML data...")
        from langchain_core.documents import Document
        chunks = [Document(page_content="Machine learning is the study of computer algorithms that improve automatically through experience. An AI Engineer evaluates candidate knowledge on overfitting, gradient descent, neural networks, and RAG architectures.")]
    
    print(f"Split into {len(chunks)} chunks. Generating Gemini embeddings...")
    
    # 3. Create the embeddings using Google's active model
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    
    # 4. Save the chunks to the Chroma vector database
    vectordb = Chroma.from_documents(
        documents=chunks, 
        embedding=embeddings,
        persist_directory=DB_DIR
    )
    
    print("Vector database built and saved successfully!")
    return vectordb

def generate_question(resume_context: str, role: str):
    # Initialize the Gemini LLM
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.7)
    
    # Load the database we just built using the active model
    embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")
    vectordb = Chroma(persist_directory=DB_DIR, embedding_function=embeddings)
    
    # Retrieve relevant chunks manually
    retriever = vectordb.as_retriever(search_kwargs={"k": 3})
    docs = retriever.invoke(f"Key concepts and interview questions for {role}")
    context_text = "\n\n".join([doc.page_content for doc in docs])
    
    # Define the system prompt rules
    system_prompt = (
        "You are an expert technical interviewer evaluating a candidate for a {role} position. "
        "Use the following extracted textbook knowledge to formulate ONE challenging interview question. "
        "Tailor the question slightly based on the candidate's resume context provided. "
        "Do not provide the answer, ONLY ask the question.\n\n"
        "Textbook Knowledge: {context}"
    )
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "Candidate Resume Context: {resume_context}\n\nAsk your question:")
    ])
    
    # Modern, simple chain bypassing buggy modules
    chain = prompt | llm | StrOutputParser()
    
    response = chain.invoke({
        "role": role,
        "context": context_text,
        "resume_context": resume_context[:1500] 
    })
    
    return response

if __name__ == "__main__":
    # Pointing directly to the file based on your VS Code folder structure
    build_vector_database("ml_book.pdf")