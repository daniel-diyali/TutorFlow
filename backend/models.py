from pydantic import BaseModel
from typing import List, Dict, Optional, Any
from datetime import datetime
from enum import Enum

class DifficultyLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

class WorkStep(BaseModel):
    step_number: int
    content: str
    timestamp: datetime
    is_correct: Optional[bool] = None

class StudentWork(BaseModel):
    student_id: str
    problem_id: str
    subject: str
    topic: str
    steps: List[WorkStep]
    final_answer: Optional[str] = None

class ConceptualGap(BaseModel):
    concept: str
    severity: float  # 0-1 scale
    evidence: List[str]
    suggested_resources: List[str]

class TutorResponse(BaseModel):
    feedback: str
    conceptual_gaps: List[ConceptualGap]
    next_hint: Optional[str] = None
    encouragement: str
    reasoning_explanation: Optional[str] = None
    difficulty_adjustment: int  # -1, 0, 1

class PracticeQuestion(BaseModel):
    question_id: str
    content: str
    subject: str
    topic: str
    difficulty: DifficultyLevel
    expected_steps: List[str]
    learning_objectives: List[str]

class StudentProgress(BaseModel):
    student_id: str
    mastered_concepts: List[str]
    struggling_concepts: List[ConceptualGap]
    recommended_practice: List[str]
    overall_score: float
    last_updated: datetime