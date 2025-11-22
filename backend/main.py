from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import boto3
import json
from datetime import datetime

from ai_tutor import TutorAgent
from models import StudentWork, TutorResponse, PracticeQuestion

app = FastAPI(title="TutorFlow API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize AWS services
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')

# Initialize AI Tutor
tutor = TutorAgent(bedrock, dynamodb)

@app.post("/api/submit-work", response_model=TutorResponse)
async def submit_work(work: StudentWork):
    """Process student work and provide intelligent feedback"""
    try:
        response = await tutor.analyze_work(work)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/get-hint")
async def get_hint(student_id: str, problem_id: str, current_step: int):
    """Get adaptive hint for current step"""
    try:
        hint = await tutor.generate_hint(student_id, problem_id, current_step)
        return {"hint": hint}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/generate-practice", response_model=List[PracticeQuestion])
async def generate_practice(student_id: str, topic: str, difficulty: int):
    """Generate personalized practice questions"""
    try:
        questions = await tutor.generate_practice_questions(student_id, topic, difficulty)
        return questions
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/student-progress/{student_id}")
async def get_progress(student_id: str):
    """Get student learning progress and gaps"""
    try:
        progress = await tutor.get_student_progress(student_id)
        return progress
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)