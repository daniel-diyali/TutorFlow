#!/usr/bin/env python3
"""
Test script for TutorFlow AI Agent
Demonstrates core functionality without AWS dependencies
"""

import json
from datetime import datetime
from models import StudentWork, WorkStep, DifficultyLevel

# Mock AWS services for testing
class MockBedrockClient:
    def invoke_model(self, modelId, body):
        # Simulate Claude response
        request_data = json.loads(body)
        prompt = request_data['messages'][0]['content']
        
        if 'analyze this student' in prompt.lower():
            response = {
                "step_analyses": [
                    {
                        "step_content": "Set up equation: x^2 + 5x + 6 = 0",
                        "correctness": "correct",
                        "concepts": ["quadratic_equations", "standard_form"],
                        "misconceptions": []
                    },
                    {
                        "step_content": "Factor: (x + 2)(x + 3) = 0",
                        "correctness": "correct", 
                        "concepts": ["factoring", "zero_product_property"],
                        "misconceptions": []
                    }
                ]
            }
        elif 'generate helpful hint' in prompt.lower():
            response = "Think about what values of x would make each factor equal to zero. Remember the zero product property!"
        elif 'generate personalized feedback' in prompt.lower():
            response = {
                "main_feedback": "Great work! You correctly identified this as a quadratic equation and used factoring. Your steps show solid understanding of the standard form and factoring techniques.",
                "hint": "For the next step, consider what happens when each factor equals zero.",
                "encouragement": "You're doing excellent work with quadratic equations! Your systematic approach is exactly right.",
                "reasoning": "Factoring works here because we can find two numbers that multiply to 6 and add to 5."
            }
        elif 'generate 3 practice questions' in prompt.lower():
            response = {
                "questions": [
                    {
                        "content": "Solve: x^2 + 7x + 12 = 0",
                        "subject": "mathematics",
                        "difficulty": "intermediate",
                        "expected_steps": ["Identify as quadratic", "Factor", "Apply zero product property", "Solve for x"],
                        "learning_objectives": ["Quadratic factoring", "Zero product property"]
                    }
                ]
            }
        else:
            response = "Mock response"
        
        return {
            'body': MockResponseBody(json.dumps({
                'content': [{'text': json.dumps(response) if isinstance(response, dict) else response}]
            }))
        }

class MockResponseBody:
    def __init__(self, content):
        self.content = content
    
    def read(self):
        return self.content

class MockDynamoDBResource:
    def Table(self, name):
        return MockTable()

class MockTable:
    def get_item(self, Key):
        return {'Item': {
            'mastered_concepts': ['linear_equations', 'basic_algebra'],
            'struggling_concepts': [],
            'recommended_practice': ['quadratic_equations'],
            'overall_score': 0.75,
            'last_updated': datetime.now().isoformat()
        }}
    
    def put_item(self, Item):
        return {'ResponseMetadata': {'HTTPStatusCode': 200}}
    
    def query(self, **kwargs):
        return {'Items': []}

async def test_tutor_agent():
    """Test the TutorAgent with sample student work"""
    from ai_tutor import TutorAgent
    
    # Initialize with mock services
    mock_bedrock = MockBedrockClient()
    mock_dynamodb = MockDynamoDBResource()
    
    tutor = TutorAgent(mock_bedrock, mock_dynamodb)
    
    # Create sample student work
    steps = [
        WorkStep(
            step_number=1,
            content="I need to solve x^2 + 5x + 6 = 0",
            timestamp=datetime.now()
        ),
        WorkStep(
            step_number=2,
            content="This is a quadratic equation, so I'll try factoring",
            timestamp=datetime.now()
        ),
        WorkStep(
            step_number=3,
            content="I need two numbers that multiply to 6 and add to 5: 2 and 3",
            timestamp=datetime.now()
        ),
        WorkStep(
            step_number=4,
            content="So (x + 2)(x + 3) = 0",
            timestamp=datetime.now()
        )
    ]
    
    work = StudentWork(
        student_id="test_student",
        problem_id="quadratic_001",
        subject="mathematics",
        topic="quadratic_equations",
        steps=steps,
        final_answer="x = -2 or x = -3"
    )
    
    print("🎓 Testing TutorFlow AI Agent")
    print("=" * 50)
    
    # Test work analysis
    print("\n📝 Analyzing student work...")
    response = await tutor.analyze_work(work)
    
    print(f"✅ Feedback: {response.feedback}")
    print(f"🎉 Encouragement: {response.encouragement}")
    print(f"📊 Difficulty Adjustment: {response.difficulty_adjustment}")
    print(f"🔍 Conceptual Gaps: {len(response.conceptual_gaps)}")
    
    # Test hint generation
    print("\n💡 Generating adaptive hint...")
    hint = await tutor.generate_hint("test_student", "quadratic_001", 5)
    print(f"💭 Hint: {hint}")
    
    # Test practice question generation
    print("\n📚 Generating practice questions...")
    questions = await tutor.generate_practice_questions("test_student", "quadratic_equations", 5)
    print(f"❓ Generated {len(questions)} practice questions")
    if questions:
        print(f"   Example: {questions[0].content}")
    
    # Test progress tracking
    print("\n📈 Getting student progress...")
    progress = await tutor.get_student_progress("test_student")
    print(f"🎯 Overall Score: {progress.overall_score * 100:.1f}%")
    print(f"✅ Mastered: {len(progress.mastered_concepts)} concepts")
    print(f"⚠️  Struggling: {len(progress.struggling_concepts)} concepts")
    
    print("\n🚀 TutorFlow AI Agent test completed successfully!")

if __name__ == "__main__":
    import asyncio
    asyncio.run(test_tutor_agent())