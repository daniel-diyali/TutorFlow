import json
import boto3
import os
from datetime import datetime

bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')

def analyze_step(event, context):
    print(f"Received event: {json.dumps(event)}")
    try:
        # Handle both API Gateway and direct invocation
        if 'body' in event and event['body']:
            body = json.loads(event['body']) if isinstance(event['body'], str) else event['body']
        else:
            body = event
        
        content = body['content']
        topic = body['topic']
        step_number = body['step_number']
        student_id = body.get('student_id', 'anonymous')
        
        analysis = analyze_step_with_ai(content, topic, step_number)
        store_step_analysis(student_id, content, topic, step_number, analysis)
        
        return {
            'statusCode': 200,
            'headers': {
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Methods': 'POST, OPTIONS',
                'Access-Control-Allow-Headers': 'Content-Type'
            },
            'body': json.dumps(analysis)
        }
        
    except Exception as e:
        return {
            'statusCode': 500,
            'headers': {'Access-Control-Allow-Origin': '*'},
            'body': json.dumps({'error': str(e)})
        }

def analyze_step_with_ai(content, topic, step_number):
    prompt = f"""
    You are an expert tutor analyzing a student's work step-by-step. 
    
    Topic: {topic}
    Step Number: {step_number}
    Student's Step: "{content}"
    
    Analyze this step and respond with JSON:
    {{
        "status": "correct|needs_help|partial|redirect|almost|continue",
        "feedback": "Immediate encouraging feedback with emoji",
        "hint": "Optional specific hint if student needs guidance",
        "next_guidance": "What should they do next if correct",
        "validation": "Optional tip for checking their work"
    }}
    
    Rules:
    - Be encouraging and specific
    - Use emojis to make it engaging
    - If incorrect, guide them without giving the answer
    - If correct, acknowledge and guide next step
    - Keep feedback concise but helpful
    """
    
    try:
        response = bedrock.invoke_model(
            modelId="anthropic.claude-3-5-sonnet-20240620-v1:0",
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 500,
                "messages": [{"role": "user", "content": prompt}]
            })
        )
        
        result = json.loads(response['body'].read())
        ai_response = result['content'][0]['text']
        return json.loads(ai_response)
        
    except Exception as e:
        return {
            "status": "continue",
            "feedback": f"🤔 I see you're working on {topic}. Keep going!",
            "hint": "Take it step by step and think about what comes next."
        }

def store_step_analysis(student_id, content, topic, step_number, analysis):
    try:
        table = dynamodb.Table(os.environ['WORK_HISTORY_TABLE'])
        table.put_item(
            Item={
                'student_id': student_id,
                'timestamp': datetime.now().isoformat(),
                'step_number': step_number,
                'content': content,
                'topic': topic,
                'analysis': analysis
            }
        )
    except Exception as e:
        print(f"Error storing step: {e}")