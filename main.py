import hashlib
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from dotenv import load_dotenv

# Schemas and Services
from schemas import ATSAnalysisResponse, RewriteRequest, RewriteResponse
from services.pdf_parser import extract_text_from_pdf
from services.matcher import calculate_match_score
# --- UPDATED: Added generate_optimized_resume to imports ---
from services.llm_analyzer import analyze_skill_gap, rewrite_resume_bullet, generate_optimized_resume

# Database Imports
from database import engine, Base, get_db
from models import ScanRecord

# Load environment variables
load_dotenv()

# Automatically create tables in Supabase if they do not exist
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI ATS Scanner API",
    description="Analyzes resumes against job descriptions with caching and database persistence."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows your local HTML file to access the API
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-Memory Cache Dictionary
analysis_cache = {}

def get_cache_key(resume_text: str, job_description: str) -> str:
    """Creates a unique SHA-256 hash fingerprint for the input combination."""
    combined_string = f"{resume_text}|{job_description}"
    return hashlib.sha256(combined_string.encode('utf-8')).hexdigest()

@app.get("/")
def health_check():
    return {"status": "ok", "message": "ATS Scanner API is running with Supabase"}

@app.post("/analyze-resume", response_model=ATSAnalysisResponse)
async def analyze_resume(
    job_description: str = Form(..., description="Paste the full job description text here"),
    file: UploadFile = File(..., description="Upload resume in PDF format"),
    db: Session = Depends(get_db)  # Database session injected here
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload a PDF.")
        
    try:
        # Extract text from uploaded PDF
        file_bytes = await file.read()
        resume_text = extract_text_from_pdf(file_bytes)
        
        if not resume_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text. The PDF might be scanned or image-based.")

        # Check Cache Before Calling AI
        cache_key = get_cache_key(resume_text, job_description)
        if cache_key in analysis_cache:
            print("CACHE HIT! Returning saved data instantly.")
            return analysis_cache[cache_key]
        
        print("CACHE MISS! Calling Gemini API...")

        # Semantic matching with embeddings
        score = calculate_match_score(resume_text, job_description)
        
        # Gap analysis with Gemini
        gap_analysis = analyze_skill_gap(resume_text, job_description)
        
        # Formatted output response
        final_response = ATSAnalysisResponse(
            match_score=score,
            missing_keywords=gap_analysis.missing_keywords,
            improvement_plan=gap_analysis.improvement_plan
        )
        
        # Save the result to Supabase
        db_record = ScanRecord(
            match_score=score,
            job_description=job_description[:1000], # Store up to 1000 chars to save space
            missing_keywords=", ".join(gap_analysis.missing_keywords),
            improvement_plan=gap_analysis.improvement_plan
        )
        db.add(db_record)
        db.commit()
        db.refresh(db_record)
        print(f"Record successfully written to Supabase! ID: {db_record.id}")

        # Save to cache
        analysis_cache[cache_key] = final_response
        return final_response
        
    except Exception as e:
        db.rollback() # Roll back DB transaction if something fails
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

@app.post("/rewrite-bullet", response_model=RewriteResponse)
async def api_rewrite_bullet(request: RewriteRequest):
    try:
        return rewrite_resume_bullet(request.bullet_point, request.missing_keywords)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Rewrite processing error: {str(e)}")

# --- NEW: Generate Optimized Resume Endpoint ---
@app.post("/generate-resume")
async def api_generate_resume(
    job_description: str = Form(...),
    file: UploadFile = File(...)
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload a PDF.")
        
    try:
        file_bytes = await file.read()
        resume_text = extract_text_from_pdf(file_bytes)
        
        if not resume_text.strip():
            raise HTTPException(status_code=400, detail="Could not extract text.")

        optimized_html = generate_optimized_resume(resume_text, job_description)
        
        return {"optimized_html": optimized_html}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation error: {str(e)}")