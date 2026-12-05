from pydantic import BaseModel, Field
from typing import List

# Schema for Gemini's structured response
class SkillGapReport(BaseModel):
    missing_keywords: List[str] = Field(
        description="List of required skills or tools from the job description missing in the resume."
    )
    improvement_plan: str = Field(
        description="A concise 2-3 sentence actionable plan to help the candidate qualify."
    )

# Final response returned to the client
class ATSAnalysisResponse(BaseModel):
    match_score: float
    missing_keywords: List[str]
    improvement_plan: str

# --- NEW: Schemas for the Magic AI Rewriter ---
class RewriteRequest(BaseModel):
    bullet_point: str
    missing_keywords: List[str]

class RewriteResponse(BaseModel):
    rewritten_bullets: List[str]