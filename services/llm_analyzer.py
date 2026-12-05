import os
from google import genai
from google.genai import types
from schemas import SkillGapReport, RewriteResponse

def analyze_skill_gap(resume_text: str, job_description: str) -> SkillGapReport:
    """Uses Gemini to detect missing qualifications and propose improvements."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is missing.")

    client = genai.Client(api_key=api_key)
    
    prompt = f"""
    You are an expert technical hiring manager.
    Compare the candidate's resume with the target job description.
    Identify key missing skills, tools, or domain concepts, and suggest a short improvement plan.

    CRITICAL INSTRUCTION: You must return ONLY a raw, valid JSON object. 
    Do not include any conversational text like "Here is an evaluation". Do not include markdown formatting like ```json.
    
    Target Job Description:
    {job_description}

    Candidate Resume:
    {resume_text}
    """
    
    response = client.models.generate_content(
        model='gemini-3.8-flash',
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=SkillGapReport,
            temperature=0.2
        ),
    )
    
    # SAFETY CATCH: Extract only the JSON portion if Gemini includes extra text
    raw_text = response.text.strip()
    start_idx = raw_text.find('{')
    end_idx = raw_text.rfind('}')
    
    if start_idx != -1 and end_idx != -1:
        clean_json = raw_text[start_idx:end_idx+1]
    else:
        clean_json = raw_text # Fallback
        
    return SkillGapReport.model_validate_json(clean_json)

# --- Magic AI Rewriter Function ---
def rewrite_resume_bullet(bullet: str, keywords: list[str]) -> RewriteResponse:
    """Uses Gemini to rewrite a weak bullet point by incorporating missing keywords."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is missing.")

    client = genai.Client(api_key=api_key)
    
    prompt = f"""
    You are an expert technical recruiter and resume writer. 
    The candidate has this weak bullet point on their resume: "{bullet}"
    They are missing these key skills: {', '.join(keywords)}.
    
    Rewrite this bullet point to organically include relevant missing skills.
    Provide exactly 3 professional, impactful variations focusing on action verbs and quantifiable metrics.
    """
    
    response = client.models.generate_content(
        model='gemini-3.8-flash',
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=RewriteResponse,
            temperature=0.7 # Higher temperature for more creative variations
        )
    )
    
    return RewriteResponse.model_validate_json(response.text)

# --- NEW: Full Resume Generator ---
def generate_optimized_resume(resume_text: str, job_description: str) -> str:
    """Rewrites the entire resume to maximize ATS match for the specific job."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is missing.")

    client = genai.Client(api_key=api_key)
    
    prompt = f"""
    You are an expert technical resume writer. 
    Take the following candidate resume and rewrite it to perfectly align with the target job description.
    
    Rules:
    1. Organically integrate missing keywords from the job description.
    2. Enhance weak bullet points with strong action verbs and metrics.
    3. Output the final resume as clean, minimalist HTML.
    4. Use standard ATS-friendly formatting: a single column, standard headings (<h2>), and bulleted lists (<ul><li>).
    5. Do not include CSS styles, just raw semantic HTML tags.
    6. Retain all original personal details, education, and genuine experience, just optimize the presentation and phrasing.
    7. STRICT LENGTH LIMIT: Keep all bullet points concise and impactful so the entire resume easily fits on a single page. Do not ramble.
    
    Target Job:
    {job_description}
    
    Original Resume:
    {resume_text}
    """
    
    response = client.models.generate_content(
        model='gemini-3.8-flash',
        contents=prompt,
        config=types.GenerateContentConfig(
            max_output_tokens=8192, # <-- THIS ensures the PDF text doesn't cut off
            temperature=0.4 # Keep it professional and grounded
        )
    )
    
    # Strip any markdown formatting blocks if Gemini adds them
    clean_html = response.text.replace("```html", "").replace("```", "").strip()
    return clean_html