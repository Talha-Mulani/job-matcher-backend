from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv
import google.generativeai as genai
import json
import re

# Import the scraper
from LOVABLE_SCRAPER import scrape_indeed_jobs

load_dotenv()

app = FastAPI(title="Job Matcher API")

# Configure CORS - Allow all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with your Lovable domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# Pydantic Models
class ScrapeRequest(BaseModel):
    role: str
    location: str

class JobResponse(BaseModel):
    id: str
    title: str
    company: str
    location: str
    salary: Optional[str] = None
    posted_date: Optional[str] = None
    url: str
    description: str

class AnalyzeRequest(BaseModel):
    resume: str
    job_description: str

class AnalyzeResponse(BaseModel):
    match_score: int
    skills_to_improve: List[str]
    great_matches: List[str]
    analysis_summary: str

# Routes
@app.get("/")
async def root():
    return {"message": "Job Matcher API - Ready to help you find the perfect job!"}

@app.post("/api/scrape", response_model=List[JobResponse])
async def scrape_jobs(request: ScrapeRequest):
    """
    Scrape jobs from Indeed based on role and location
    """
    try:
        if not request.role or not request.location:
            raise HTTPException(status_code=400, detail="Role and location are required")
        
        # Scrape jobs (limit to 10 for quick results)
        jobs = await scrape_indeed_jobs(request.role, request.location, max_jobs=10)
        
        if not jobs:
            raise HTTPException(status_code=404, detail="No jobs found. Try different keywords or location.")
        
        return jobs
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scraping error: {str(e)}")

@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze_match(request: AnalyzeRequest):
    """
    Analyze resume match with job description using Gemini AI
    """
    try:
        if not GEMINI_API_KEY:
            raise HTTPException(status_code=500, detail="Gemini API key not configured")
        
        if not request.resume or not request.job_description:
            raise HTTPException(status_code=400, detail="Resume and job description are required")
        
        # Truncate inputs to avoid token limits
        resume = request.resume[:10000]
        job_desc = request.job_description[:5000]
        
        # Create the prompt
        prompt = f"""You are an expert career advisor and job matching specialist. Analyze the following resume and job description to provide a detailed match analysis.

**Resume:**
{resume}

**Job Description:**
{job_desc}

Provide your analysis in the following JSON format:
{{
  "match_score": <integer 0-100>,
  "skills_to_improve": [<list of 3-5 specific skills to improve>],
  "great_matches": [<list of 3-5 strengths that match well>],
  "analysis_summary": "<2-3 sentence summary>"
}}

**Scoring Criteria:**
- Technical skills match: 40%
- Experience level match: 30%
- Education/qualifications: 15%
- Domain/industry fit: 15%

Be honest and constructive. Return ONLY the JSON object, no additional text."""

        # Call Gemini
        model = genai.GenerativeModel("gemini-2.0-flash-exp")
        response = model.generate_content(prompt)
        
        # Parse response
        response_text = response.text.strip()
        
        # Remove markdown code blocks if present
        response_text = re.sub(r'```json\s*|\s*```', '', response_text)
        
        try:
            analysis_data = json.loads(response_text)
        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            return AnalyzeResponse(
                match_score=50,
                skills_to_improve=["Unable to parse AI response - please try again"],
                great_matches=["Generic match"],
                analysis_summary="Analysis incomplete. Please retry."
            )
        
        return AnalyzeResponse(
            match_score=analysis_data.get("match_score", 50),
            skills_to_improve=analysis_data.get("skills_to_improve", [])[:5],
            great_matches=analysis_data.get("great_matches", [])[:5],
            analysis_summary=analysis_data.get("analysis_summary", "")
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis error: {str(e)}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    gemini_status = "configured" if GEMINI_API_KEY else "not configured"
    return {
        "status": "healthy",
        "gemini_api": gemini_status
    }

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
