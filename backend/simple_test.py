#!/usr/bin/env python3
"""
Simple TutorFlow test without AWS dependencies
"""

import json
from datetime import datetime
from models import StudentWork, WorkStep, TutorResponse, ConceptualGap

def test_models():
    """Test the data models work correctly"""
    print("🎓 Testing TutorFlow Models")
    print("=" * 40)
    
    # Create sample work steps
    steps = [
        WorkStep(
            step_number=1,
            content="Set up equation: x^2 + 5x + 6 = 0",
            timestamp=datetime.now()
        ),
        WorkStep(
            step_number=2,
            content="Factor: (x + 2)(x + 3) = 0",
            timestamp=datetime.now()
        ),
        WorkStep(
            step_number=3,
            content="Solve: x = -2 or x = -3",
            timestamp=datetime.now()
        )
    ]
    
    # Create student work
    work = StudentWork(
        student_id="test_student",
        problem_id="quad_001",
        subject="mathematics",
        topic="quadratic_equations",
        steps=steps,
        final_answer="x = -2 or x = -3"
    )
    
    print(f"✅ Created work with {len(work.steps)} steps")
    print(f"📝 Topic: {work.topic}")
    print(f"🎯 Final answer: {work.final_answer}")
    
    # Create sample gaps
    gaps = [
        ConceptualGap(
            concept="factoring_techniques",
            severity=0.3,
            evidence=["Took longer than expected on factoring step"],
            suggested_resources=["Khan Academy: Factoring Quadratics"]
        )
    ]
    
    # Create tutor response
    response = TutorResponse(
        feedback="Great work! You correctly identified this as a quadratic and used factoring effectively.",
        conceptual_gaps=gaps,
        next_hint="Remember to check your solutions by substituting back into the original equation.",
        encouragement="You're mastering quadratic equations! Keep up the systematic approach.",
        reasoning_explanation="Factoring works because we found two numbers (2,3) that multiply to 6 and add to 5.",
        difficulty_adjustment=1
    )
    
    print(f"💬 Feedback: {response.feedback[:50]}...")
    print(f"🎉 Encouragement: {response.encouragement[:50]}...")
    print(f"📊 Difficulty adjustment: {response.difficulty_adjustment}")
    print(f"🔍 Found {len(response.conceptual_gaps)} gaps")
    
    if response.conceptual_gaps:
        gap = response.conceptual_gaps[0]
        print(f"   Gap: {gap.concept} (severity: {gap.severity})")
    
    print("\n🚀 All models working correctly!")
    
    # Demonstrate the core tutoring logic
    print("\n🧠 Core Tutoring Logic Demo")
    print("=" * 40)
    
    def analyze_step_correctness(step_content):
        """Simple step analysis logic"""
        correct_indicators = [
            "equation", "factor", "solve", "x =", "quadratic",
            "multiply", "add", "zero", "property"
        ]
        
        content_lower = step_content.lower()
        matches = sum(1 for indicator in correct_indicators if indicator in content_lower)
        
        if matches >= 2:
            return "correct"
        elif matches == 1:
            return "partially_correct"
        else:
            return "needs_guidance"
    
    def generate_adaptive_hint(step_content, correctness):
        """Generate contextual hints"""
        if "equation" in step_content.lower() and correctness == "correct":
            return "Great start! Now think about how to solve this quadratic equation."
        elif "factor" in step_content.lower():
            return "Good approach! What two numbers multiply to give the constant term and add to give the middle coefficient?"
        elif correctness == "needs_guidance":
            return "Let's break this down step by step. What type of equation are you working with?"
        else:
            return "You're on the right track! Keep going with your systematic approach."
    
    # Analyze each step
    for i, step in enumerate(work.steps, 1):
        correctness = analyze_step_correctness(step.content)
        hint = generate_adaptive_hint(step.content, correctness)
        
        print(f"\nStep {i}: {step.content}")
        print(f"   Analysis: {correctness}")
        print(f"   Hint: {hint}")
    
    print(f"\n✨ TutorFlow successfully analyzed {len(work.steps)} steps!")
    print("🎯 Ready for AWS integration and advanced AI features!")

if __name__ == "__main__":
    test_models()