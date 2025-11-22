# TutorFlow Architecture

## System Overview

TutorFlow is an intelligent tutoring system that provides step-by-step guidance through **teaching**, not just answering. Built entirely on AWS services for scalability and reliability.

## Core Components

### 1. AI Tutor Agent (`ai_tutor.py`)
- **ReasoningChain**: Custom implementation for step-by-step work analysis
- **TutorAgent**: Main orchestrator using AWS Bedrock (Claude 3 Sonnet)
- **Gap Analysis**: Identifies conceptual weaknesses from work patterns
- **Adaptive Hints**: Context-aware guidance without giving away answers
- **Difficulty Scaling**: Adjusts problem complexity based on performance

### 2. Work Tracing System
- **Step Tracking**: Monitors each step in student's problem-solving process
- **Timestamp Analysis**: Tracks thinking patterns and time spent
- **Correctness Detection**: AI-powered evaluation of each step
- **Misconception Identification**: Spots common errors and knowledge gaps

### 3. AWS Infrastructure
```
Frontend (React/TS) → API Gateway → Lambda → Bedrock (Claude 3)
                                         ↓
                                   DynamoDB (Student Data)
```

#### AWS Services Used:
- **Bedrock**: Claude 3 Sonnet for reasoning and feedback generation
- **DynamoDB**: Student progress and work history storage
- **Lambda**: Serverless API endpoints
- **API Gateway**: RESTful API management
- **CloudFormation**: Infrastructure as Code

### 4. Frontend Architecture
- **React/TypeScript**: Modern, type-safe UI
- **Material-UI**: Professional, accessible components
- **Work Tracker**: Real-time step input and visualization
- **Feedback Display**: Rich formatting with hints and explanations

## Key Features

### 🔍 Work Tracing
- Captures every step of student's reasoning
- Identifies where students get stuck
- Tracks problem-solving patterns over time

### 🧠 Conceptual Gap Analysis
- AI analyzes work to identify knowledge gaps
- Severity scoring (0-1 scale) for each gap
- Targeted resource recommendations

### 💡 Adaptive Hints
- Context-aware guidance based on current step
- Never gives away the answer directly
- Builds on what student already knows
- Addresses specific misconceptions

### 📚 Practice Generation
- Personalized questions targeting weak areas
- Difficulty adjustment based on performance
- Learning objective alignment

### 📊 Progress Tracking
- Mastered vs struggling concepts
- Overall performance scoring
- Recommended practice areas

## Reasoning Chain Implementation

```python
# Custom reasoning chain for step analysis
class ReasoningChain:
    async def analyze_work_steps(self, work):
        # 1. Parse each step
        # 2. Evaluate correctness
        # 3. Identify concepts used
        # 4. Detect misconceptions
        # 5. Generate targeted feedback
```

## Data Models

### StudentWork
- Steps with timestamps
- Subject/topic classification
- Final answer (optional)

### TutorResponse
- Educational feedback
- Conceptual gaps with severity
- Adaptive hints
- Encouragement messages
- Difficulty adjustments

### ConceptualGap
- Concept name
- Severity score (0-1)
- Evidence from work
- Suggested resources

## Deployment

### Local Development
```bash
# Backend
cd backend
pip install -r requirements.txt
python test_tutor.py  # Test without AWS
python -m uvicorn main:app --reload

# Frontend
cd frontend
npm install
npm start
```

### AWS Deployment
```bash
cd deployment
./deploy.sh dev  # Creates infrastructure
# Then deploy Lambda functions and frontend
```

## Security & Privacy
- No PII stored in examples
- AWS IAM roles with minimal permissions
- Student data encrypted at rest (DynamoDB)
- HTTPS-only communication

## Scalability
- Serverless architecture (Lambda + DynamoDB)
- Pay-per-request pricing
- Auto-scaling based on demand
- CloudFront CDN for global performance

## Why This Beats Traditional Tutoring

1. **24/7 Availability**: Always ready to help
2. **Personalized**: Adapts to each student's learning style
3. **Patient**: Never gets frustrated, always encouraging
4. **Comprehensive**: Tracks progress across all topics
5. **Scalable**: Can help unlimited students simultaneously
6. **Data-Driven**: Uses AI to identify optimal teaching moments

## Next Steps for Enhancement

1. **Multi-modal Input**: Support for handwritten work, diagrams
2. **Voice Integration**: Speech-to-text for verbal explanations
3. **Collaborative Learning**: Peer interaction features
4. **Advanced Analytics**: Learning pattern insights for educators
5. **Mobile App**: Native iOS/Android applications