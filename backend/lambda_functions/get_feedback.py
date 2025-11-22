import json
import boto3
import os
from datetime import datetime

bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')

def lambda_handler(event, context):
    try:
        body = json.loads(event['body']) if isinstance(event.get('body'), str) else event
        
        student_id = body['student_id']
        topic = body['topic']
        steps = body['steps']
        
        feedback = generate_comprehensive_feedback(student_id, topic, steps)
        
        return {
            'statusCode': 200,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Methods': 'POST, OPTIONS',
                'Access-Control-Allow-Headers': 'Content-Type'
            },
            'body': json.dumps(feedback)
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({'error': str(e)})
        }

def generate_comprehensive_feedback(student_id, topic, steps):
    steps_text = "\n".join([f"Step {i+1}: {step}" for i, step in enumerate(steps)])
    
    prompt = f"""
    You are an expert tutor providing comprehensive feedback on a student's complete work.
    
    Topic: {topic}
    Student's Work:
    {steps_text}
    
    Provide detailed feedback in JSON format:
    {{
        "overall_feedback": "Comprehensive assessment of their work",
        "strengths": ["What they did well"],
        "areas_for_improvement": ["Specific areas to work on"],
        "conceptual_gaps": [
            {{
                "concept": "specific concept name",
                "severity": 0.0-1.0,
                "evidence": ["why you think this is a gap"],
                "suggested_resources": ["specific resources to help"]
            }}
        ],
        "next_steps": "What they should practice next",
        "encouragement": "Motivational message",
        "difficulty_adjustment": -1|0|1
    }}
    
    Be thorough, encouraging, and educational.
    """
    
    try:
        response = bedrock.invoke_model(
            modelId="anthropic.claude-3-5-haiku-20241022-v1:0",
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 1000,
                "messages": [{"role": "user", "content": prompt}]
            })
        )
        
        result = json.loads(response['body'].read())
        ai_response = result['content'][0]['text']
        feedback = json.loads(ai_response)
        
        # Store comprehensive feedback
        store_feedback(student_id, topic, steps, feedback)
        
        return feedback
        
    except Exception as e:
        return {
            "overall_feedback": f"Great work on {topic}! You're making progress.",
            "strengths": ["Systematic approach", "Clear thinking"],
            "areas_for_improvement": ["Continue practicing"],
            "conceptual_gaps": [],
            "next_steps": "Keep practicing similar problems",
            "encouragement": "You're doing well! Keep it up!",
            "difficulty_adjustment": 0
        }

def store_feedback(student_id, topic, steps, feedback):
    try:
        table = dynamodb.Table(os.environ['WORK_HISTORY_TABLE'])
        table.put_item(
            Item={
                'student_id': student_id,
                'timestamp': datetime.now().isoformat(),
                'type': 'comprehensive_feedback',
                'topic': topic,
                'steps_count': len(steps),
                'feedback': feedback
            }
        )
    except Exception as e:
        print(f"Error storing feedback: {e}")