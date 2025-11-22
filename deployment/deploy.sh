#!/bin/bash

# TutorFlow Deployment Script

set -e

ENVIRONMENT=${1:-dev}
STACK_NAME="tutorflow-$ENVIRONMENT"
REGION="us-east-1"

echo "Deploying TutorFlow to $ENVIRONMENT environment..."

# Deploy CloudFormation stack
echo "Creating/updating CloudFormation stack..."
aws cloudformation deploy \
  --template-file cloudformation.yaml \
  --stack-name $STACK_NAME \
  --parameter-overrides Environment=$ENVIRONMENT \
  --capabilities CAPABILITY_IAM \
  --region $REGION

# Get stack outputs
echo "Getting stack outputs..."
STUDENTS_TABLE=$(aws cloudformation describe-stacks \
  --stack-name $STACK_NAME \
  --region $REGION \
  --query 'Stacks[0].Outputs[?OutputKey==`StudentsTableName`].OutputValue' \
  --output text)

WORK_HISTORY_TABLE=$(aws cloudformation describe-stacks \
  --stack-name $STACK_NAME \
  --region $REGION \
  --query 'Stacks[0].Outputs[?OutputKey==`WorkHistoryTableName`].OutputValue' \
  --output text)

echo "Students Table: $STUDENTS_TABLE"
echo "Work History Table: $WORK_HISTORY_TABLE"

# Build and deploy backend
echo "Building backend..."
cd ../backend
pip install -r requirements.txt

# Create deployment package
echo "Creating deployment package..."
zip -r tutorflow-backend.zip . -x "*.pyc" "__pycache__/*" "*.git*"

# Build frontend
echo "Building frontend..."
cd ../frontend
npm install
npm run build

echo "Deployment complete!"
echo "Next steps:"
echo "1. Configure AWS credentials"
echo "2. Update .env file with table names"
echo "3. Deploy Lambda functions"
echo "4. Upload frontend to S3"