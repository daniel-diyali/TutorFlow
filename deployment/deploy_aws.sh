#!/bin/bash

set -e

ENVIRONMENT=${1:-dev}
STACK_NAME="tutorflow-$ENVIRONMENT"
REGION="us-east-1"

echo "🚀 Deploying TutorFlow to AWS..."

# Deploy CloudFormation stack
echo "📦 Creating infrastructure..."
aws cloudformation deploy \
  --template-file cloudformation.yaml \
  --stack-name $STACK_NAME \
  --parameter-overrides Environment=$ENVIRONMENT \
  --capabilities CAPABILITY_IAM \
  --region $REGION

# Get outputs
echo "📋 Getting stack outputs..."
API_URL=$(aws cloudformation describe-stacks \
  --stack-name $STACK_NAME \
  --region $REGION \
  --query 'Stacks[0].Outputs[?OutputKey==`APIGatewayURL`].OutputValue' \
  --output text)

STUDENTS_TABLE=$(aws cloudformation describe-stacks \
  --stack-name $STACK_NAME \
  --region $REGION \
  --query 'Stacks[0].Outputs[?OutputKey==`StudentsTableName`].OutputValue' \
  --output text)

WORK_TABLE=$(aws cloudformation describe-stacks \
  --stack-name $STACK_NAME \
  --region $REGION \
  --query 'Stacks[0].Outputs[?OutputKey==`WorkHistoryTableName`].OutputValue' \
  --output text)

echo "✅ Infrastructure deployed!"
echo "🌐 API Gateway URL: $API_URL"
echo "📊 Students Table: $STUDENTS_TABLE"
echo "📝 Work History Table: $WORK_TABLE"

# Package and deploy Lambda functions
echo "📦 Packaging Lambda functions..."
cd ../backend/lambda_functions

# Package analyze_step function
zip -r analyze_step.zip analyze_step.py
aws lambda update-function-code \
  --function-name "tutorflow-analyze-step-$ENVIRONMENT" \
  --zip-file fileb://analyze_step.zip \
  --region $REGION

# Package feedback function
zip -r get_feedback.zip get_feedback.py
aws lambda update-function-code \
  --function-name "tutorflow-feedback-$ENVIRONMENT" \
  --zip-file fileb://get_feedback.zip \
  --region $REGION

echo "⚡ Lambda functions deployed!"

# Create API Gateway resources and methods
echo "🔗 Setting up API Gateway..."

API_ID=$(aws apigateway get-rest-apis \
  --query "items[?name=='tutorflow-api-$ENVIRONMENT'].id" \
  --output text \
  --region $REGION)

# Get root resource ID
ROOT_ID=$(aws apigateway get-resources \
  --rest-api-id $API_ID \
  --query 'items[?path==`/`].id' \
  --output text \
  --region $REGION)

# Create /analyze-step resource
ANALYZE_RESOURCE_ID=$(aws apigateway create-resource \
  --rest-api-id $API_ID \
  --parent-id $ROOT_ID \
  --path-part "analyze-step" \
  --query 'id' \
  --output text \
  --region $REGION 2>/dev/null || \
  aws apigateway get-resources \
  --rest-api-id $API_ID \
  --query 'items[?pathPart==`analyze-step`].id' \
  --output text \
  --region $REGION)

# Create POST method for analyze-step
aws apigateway put-method \
  --rest-api-id $API_ID \
  --resource-id $ANALYZE_RESOURCE_ID \
  --http-method POST \
  --authorization-type NONE \
  --region $REGION 2>/dev/null || true

# Integrate with Lambda
LAMBDA_ARN="arn:aws:lambda:$REGION:$(aws sts get-caller-identity --query Account --output text):function:tutorflow-analyze-step-$ENVIRONMENT"

aws apigateway put-integration \
  --rest-api-id $API_ID \
  --resource-id $ANALYZE_RESOURCE_ID \
  --http-method POST \
  --type AWS_PROXY \
  --integration-http-method POST \
  --uri "arn:aws:apigateway:$REGION:lambda:path/2015-03-31/functions/$LAMBDA_ARN/invocations" \
  --region $REGION

# Add Lambda permission
aws lambda add-permission \
  --function-name "tutorflow-analyze-step-$ENVIRONMENT" \
  --statement-id "api-gateway-invoke-$(date +%s)" \
  --action lambda:InvokeFunction \
  --principal apigateway.amazonaws.com \
  --source-arn "arn:aws:execute-api:$REGION:$(aws sts get-caller-identity --query Account --output text):$API_ID/*/*" \
  --region $REGION 2>/dev/null || true

# Deploy API
aws apigateway create-deployment \
  --rest-api-id $API_ID \
  --stage-name prod \
  --region $REGION

echo "🎉 TutorFlow deployed successfully!"
echo "🔗 API Endpoint: $API_URL/prod/analyze-step"
echo ""
echo "Next steps:"
echo "1. Update frontend API URL to: $API_URL/prod"
echo "2. Test the real-time tutoring with AWS Bedrock!"