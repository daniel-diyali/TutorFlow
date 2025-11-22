import boto3
from botocore.exceptions import ClientError

def create_dynamodb_tables():
    """Create required DynamoDB tables"""
    dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
    
    # Students table
    try:
        students_table = dynamodb.create_table(
            TableName='tutorflow_students',
            KeySchema=[
                {'AttributeName': 'student_id', 'KeyType': 'HASH'}
            ],
            AttributeDefinitions=[
                {'AttributeName': 'student_id', 'AttributeType': 'S'}
            ],
            BillingMode='PAY_PER_REQUEST'
        )
        print("Created students table")
    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceInUseException':
            print("Students table already exists")
        else:
            raise
    
    # Work history table
    try:
        work_table = dynamodb.create_table(
            TableName='tutorflow_work_history',
            KeySchema=[
                {'AttributeName': 'student_id', 'KeyType': 'HASH'},
                {'AttributeName': 'timestamp', 'KeyType': 'RANGE'}
            ],
            AttributeDefinitions=[
                {'AttributeName': 'student_id', 'AttributeType': 'S'},
                {'AttributeName': 'timestamp', 'AttributeType': 'S'}
            ],
            BillingMode='PAY_PER_REQUEST'
        )
        print("Created work history table")
    except ClientError as e:
        if e.response['Error']['Code'] == 'ResourceInUseException':
            print("Work history table already exists")
        else:
            raise

def setup_bedrock_access():
    """Verify Bedrock access and model availability"""
    bedrock = boto3.client('bedrock', region_name='us-east-1')
    
    try:
        models = bedrock.list_foundation_models()
        claude_models = [m for m in models['modelSummaries'] if 'claude' in m['modelId'].lower()]
        
        if claude_models:
            print(f"Bedrock access verified. Available Claude models: {len(claude_models)}")
            return True
        else:
            print("No Claude models available in Bedrock")
            return False
    except ClientError as e:
        print(f"Bedrock access error: {e}")
        return False

if __name__ == "__main__":
    print("Setting up AWS resources for TutorFlow...")
    create_dynamodb_tables()
    setup_bedrock_access()
    print("AWS setup complete!")