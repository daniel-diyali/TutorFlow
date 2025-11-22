#!/usr/bin/env python3
"""
Mock TutorFlow server for testing without AWS
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
import json
import asyncio
from datetime import datetime

app = FastAPI(title="TutorFlow Mock API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import models
from models import StudentWork, TutorResponse, ConceptualGap, PracticeQuestion, DifficultyLevel, StudentProgress

class RealTimeTutor:
    def __init__(self):
        self.step_patterns = {
            'quadratic_equations': {
                'setup': ['x^2', 'x²', '= 0', 'equation'],
                'factoring': ['factor', '(', ')', 'multiply'],
                'solving': ['x =', 'zero', 'property', 'solution']
            },
            'linear_equations': {
                'setup': ['x +', 'x -', '= '],
                'isolate': ['subtract', 'add', 'divide', 'multiply'],
                'solution': ['x =', 'answer']
            }
        }
        
    def analyze_step_realtime(self, step_content: str, topic: str, step_number: int) -> dict:
        content = step_content.lower().strip()
        
        # Real-time step analysis
        if topic == 'quadratic_equations':
            return self._analyze_quadratic_step(content, step_number)
        elif topic == 'linear_equations':
            return self._analyze_linear_step(content, step_number)
        else:
            return self._analyze_general_step(content, step_number)
    
    def _analyze_quadratic_step(self, content: str, step_num: int) -> dict:
        if step_num == 1:
            if any(x in content for x in ['x^2', 'x²', '= 0']):
                return {
                    'status': 'correct',
                    'feedback': '✅ Perfect! You correctly identified this as a quadratic equation.',
                    'next_guidance': 'Now think about how to solve it. Can you factor this?'
                }
            else:
                return {
                    'status': 'needs_help',
                    'feedback': '🤔 Let me help you get started. What type of equation is this?',
                    'hint': 'Look at the highest power of x. What do we call equations with x²?'
                }
        
        elif step_num == 2:
            if any(x in content for x in ['factor', '(', ')']):
                if '(' in content and ')' in content:
                    return {
                        'status': 'correct',
                        'feedback': '🎯 Excellent factoring! You found the right approach.',
                        'next_guidance': 'Now use the zero product property to find the solutions.'
                    }
                else:
                    return {
                        'status': 'partial',
                        'feedback': '👍 Good thinking about factoring!',
                        'hint': 'What two numbers multiply to give the constant term and add to give the middle coefficient?'
                    }
            else:
                return {
                    'status': 'redirect',
                    'feedback': '💡 I see a different approach. For quadratics, factoring is often the easiest method.',
                    'hint': 'Try to write this as (x + a)(x + b) = 0'
                }
        
        elif step_num >= 3:
            if any(x in content for x in ['x =', 'x=']):
                return {
                    'status': 'correct',
                    'feedback': '🌟 Perfect! You applied the zero product property correctly.',
                    'validation': 'Always good to check: substitute your answers back into the original equation!'
                }
            else:
                return {
                    'status': 'almost',
                    'feedback': '🔍 You\'re so close! What values of x make each factor equal to zero?',
                    'hint': 'If (x + a)(x + b) = 0, then x + a = 0 OR x + b = 0'
                }
        
        return {'status': 'continue', 'feedback': 'Keep going! You\'re on the right track.'}
    
    def _analyze_linear_step(self, content: str, step_num: int) -> dict:
        if 'x =' in content or 'x=' in content:
            return {
                'status': 'correct',
                'feedback': '✅ Great! You isolated x correctly.',
                'validation': 'Check your answer by substituting back into the original equation.'
            }
        elif any(x in content for x in ['add', 'subtract', 'divide', 'multiply']):
            return {
                'status': 'correct',
                'feedback': '👍 Good algebraic manipulation!',
                'next_guidance': 'Continue isolating x on one side.'
            }
        else:
            return {
                'status': 'guide',
                'feedback': '🎯 Think about what operation will help isolate x.',
                'hint': 'What\'s the opposite operation of what\'s being done to x?'
            }
    
    def _analyze_general_step(self, content: str, step_num: int) -> dict:
        return {
            'status': 'encourage',
            'feedback': f'📝 I see you\'re working on step {step_num}. Tell me more about your thinking!',
            'hint': 'Break down what you\'re trying to accomplish in this step.'
        }

realtime_tutor = RealTimeTutor()
connected_students: Dict[str, WebSocket] = {}

@app.websocket("/ws/{student_id}")
async def websocket_endpoint(websocket: WebSocket, student_id: str):
    await websocket.accept()
    connected_students[student_id] = websocket
    
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message['type'] == 'step_input':
                # Real-time analysis as student types
                analysis = realtime_tutor.analyze_step_realtime(
                    message['content'], 
                    message['topic'], 
                    message['step_number']
                )
                
                await websocket.send_text(json.dumps({
                    'type': 'instant_feedback',
                    'step_number': message['step_number'],
                    **analysis
                }))
                
    except WebSocketDisconnect:
        del connected_students[student_id]

@app.post("/api/analyze-step")
async def analyze_step(request: dict):
    """Analyze individual step for immediate feedback"""
    analysis = realtime_tutor.analyze_step_realtime(
        request['content'],
        request['topic'], 
        request['step_number']
    )
    return analysis

@app.post("/api/get-contextual-hint")
async def get_contextual_hint(request: dict):
    """Get contextual hint based on current step content"""
    content = request.get('content', '').lower()
    topic = request.get('topic', '')
    
    if topic == 'quadratic_equations':
        if 'x^2' in content or 'x²' in content:
            return {"hint": "Great start! Now think about factoring. What two numbers multiply to give the constant term?"}
        elif 'factor' in content:
            return {"hint": "Good approach! Remember: find two numbers that multiply to c and add to b in ax² + bx + c"}
        elif '(' in content:
            return {"hint": "Nice factoring! Now use the zero product property: if AB = 0, then A = 0 or B = 0"}
    
    return {"hint": "You're doing great! Take it step by step and think about what comes next."}

@app.post("/api/generate-practice", response_model=List[PracticeQuestion])
async def generate_practice(request: dict):
    """Generate personalized practice questions"""
    topic = request.get('topic', 'mathematics')
    
    questions = [
        PracticeQuestion(
            question_id="practice_1",
            content="Solve: x² + 7x + 12 = 0",
            subject="mathematics",
            topic=topic,
            difficulty=DifficultyLevel.INTERMEDIATE,
            expected_steps=["Identify quadratic", "Factor", "Apply zero product property", "Solve"],
            learning_objectives=["Quadratic factoring", "Zero product property"]
        ),
        PracticeQuestion(
            question_id="practice_2", 
            content="Factor: x² - 5x + 6",
            subject="mathematics",
            topic=topic,
            difficulty=DifficultyLevel.BEGINNER,
            expected_steps=["Find factors of 6", "Check sum equals -5", "Write factored form"],
            learning_objectives=["Factoring techniques", "Pattern recognition"]
        )
    ]
    
    return questions

@app.get("/api/student-progress/{student_id}")
async def get_progress(student_id: str):
    """Get student learning progress and gaps"""
    return StudentProgress(
        student_id=student_id,
        mastered_concepts=["linear_equations", "basic_algebra"],
        struggling_concepts=[
            ConceptualGap(
                concept="quadratic_factoring",
                severity=0.3,
                evidence=["Needs more practice"],
                suggested_resources=["Practice problems"]
            )
        ],
        recommended_practice=["quadratic_equations", "factoring"],
        overall_score=0.75,
        last_updated=datetime.now()
    )

@app.get("/")
async def root():
    return {"message": "TutorFlow Mock API is running!"}

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting TutorFlow Real-Time Server...")
    print("⚡ Real-time feedback as students work!")
    print("🎯 WebSocket support for instant tutoring")
    print("🌐 Visit http://localhost:3000 to test")
    uvicorn.run(app, host="0.0.0.0", port=8000)