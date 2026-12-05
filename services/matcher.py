import os
import math
from google import genai

def get_embedding(text: str, client: genai.Client) -> list[float]:
    """Fetches text embeddings using the Gemini API."""
    # We truncate the text slightly to ensure we don't hit free-tier API payload limits
    truncated_text = text[:8000] 
    
    response = client.models.embed_content(
        model='gemini-embedding-001',
        contents=truncated_text
    )
    return response.embeddings[0].values

def calculate_match_score(resume_text: str, job_description: str) -> float:
    """Computes Cosine Similarity using Gemini Embeddings and pure Python."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable is missing.")
        
    client = genai.Client(api_key=api_key)
    
    # 1. Get the mathematical vectors from Gemini
    vec_resume = get_embedding(resume_text, client)
    vec_job = get_embedding(job_description, client)
    
    # 2. Calculate pure Python Cosine Similarity (No PyTorch required)
    dot_product = sum(a * b for a, b in zip(vec_resume, vec_job))
    magnitude_resume = math.sqrt(sum(a * a for a in vec_resume))
    magnitude_job = math.sqrt(sum(b * b for b in vec_job))
    
    # Protect against division by zero
    if magnitude_resume == 0 or magnitude_job == 0:
        return 0.0
        
    similarity = dot_product / (magnitude_resume * magnitude_job)
    
    # Convert to a clean percentage
    percentage = round(similarity * 100, 2)
    return max(0.0, percentage)