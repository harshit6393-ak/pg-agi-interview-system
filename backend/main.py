from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import shutil
import os
import PyPDF2

# Import our new RAG brain!
from rag import generate_question

app = FastAPI(title="AI Interview System API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("temp_resumes", exist_ok=True)

def extract_text_from_pdf(file_path: str) -> str:
    text = ""
    try:
        with open(file_path, "rb") as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                if page.extract_text():
                    text += page.extract_text() + "\n"
        return text
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return ""

@app.get("/api/health")
async def health_check():
    return {"status": "Backend is running flawlessly"}

@app.post("/api/upload-resume")
async def upload_resume(role: str = Form(...), file: UploadFile = File(...)):
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    
    file_path = f"temp_resumes/{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # 1. Parse the candidate's resume
    resume_text = extract_text_from_pdf(file_path)
    
    # 2. Ask Gemini to generate a question using the Vector DB!
    print(f"Generating interview question for {role}...")
    try:
        question = generate_question(resume_text, role)
    except Exception as e:
        print(f"AI Generation Error: {e}")
        question = f"Could you tell me about your experience and why you are a good fit for the {role} position?"
        
    return {
        "message": "Success", 
        "filename": file.filename, 
        "role": role,
        "question": question # Send the AI question back to React!
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)