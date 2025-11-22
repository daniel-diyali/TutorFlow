import json
import boto3
import os
from datetime import datetime

bedrock = boto3.client('bedrock-runtime', region_name='us-east-1')
dynamodb = boto3.resource('dynamodb', region_name='us-east-1')

def lambda_handler(event, context):
    try:
        body = json.loads(event['body']) if isinstance(event.get('body'), str) else event
        
        content = body['content']
        topic = body['topic']
        step_number = body['step_number']
        student_id = body.get('student_id', 'anonymous')
        
        analysis = analyze_step_with_ai(content, topic, step_number)
        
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
    prompt = f"""Analyze this student step for {topic}:
Step {step_number}: "{content}"

Respond with JSON:
{{
    "status": "correct|needs_help|partial",
    "feedback": "Brief encouraging feedback with emoji",
    "hint": "Optional hint if needed"
}}"""
    
    try:
        response = bedrock.invoke_model(
            modelId="anthropic.claude-3-5-haiku-20241022-v1:0",
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 300,
                "messages": [{"role": "user", "content": prompt}]
            })
        )
        
        result = json.loads(response['body'].read())
        ai_response = result['content'][0]['text']
        return json.loads(ai_response)
        
    except Exception as e:
        return {
            "status": "continue",
            "feedback": f"🤔 Working on {topic}. Keep going!",
            "hint": "Take it step by step."
        }