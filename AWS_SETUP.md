# AWS Setup for TutorFlow

## Prerequisites

1. **AWS CLI installed and configured**
```bash
aws configure
# Enter your AWS Access Key ID, Secret Access Key, Region (us-east-1), and output format (json)
```

2. **AWS Bedrock Model Access**
- Go to AWS Console → Bedrock → Model Access
- Request access to **Claude 3 Sonnet** model
- Wait for approval (usually instant for Claude models)

## Deployment Steps

### 1. Deploy Infrastructure
```bash
cd deployment
./deploy_aws.sh dev
```

This creates:
- ✅ DynamoDB tables for student data
- ✅ Lambda functions for real-time analysis
- ✅ API Gateway for frontend communication
- ✅ IAM roles with proper permissions

### 2. Update Frontend Configuration

After deployment, update the API URL in your frontend:

```bash
# Get your API Gateway URL from deployment output
export REACT_APP_API_URL="https://your-api-id.execute-api.us-east-1.amazonaws.com/prod"
```

### 3. Test the System

```bash
# Start frontend
cd frontend
npm start

# Visit http://localhost:3000
# Try solving a quadratic equation step by step
# Watch real-time AI feedback powered by Claude 3!
```

## What You Get

### 🧠 **Real-Time AI Tutoring**
- **Claude 3 Sonnet** analyzes each step as students type
- Immediate feedback with emojis and encouragement
- Context-aware hints that don't give away answers

### 📊 **Student Analytics**
- Every step stored in DynamoDB
- Learning pattern analysis
- Progress tracking over time

### ⚡ **Serverless Scale**
- Auto-scaling Lambda functions
- Pay only for what you use
- Global availability through AWS

## Cost Estimate

**For 1000 students doing 10 problems each per month:**

- **Bedrock (Claude 3)**: ~$50/month
- **Lambda**: ~$10/month  
- **DynamoDB**: ~$5/month
- **API Gateway**: ~$3/month

**Total: ~$68/month** for 10,000 AI tutoring sessions

## Security Features

- ✅ IAM roles with minimal permissions
- ✅ CORS configured for your domain
- ✅ No student PII in logs
- ✅ Encrypted data at rest (DynamoDB)

## Monitoring

View real-time metrics in AWS Console:
- **CloudWatch**: Lambda performance and errors
- **DynamoDB**: Request metrics and capacity
- **Bedrock**: Model usage and costs

## Next Steps

1. **Custom Domain**: Add your own domain to API Gateway
2. **Authentication**: Add Cognito for user management  
3. **Caching**: Add ElastiCache for faster responses
4. **Mobile**: Deploy as mobile app with AWS Amplify

## Troubleshooting

**Common Issues:**

1. **Bedrock Access Denied**
   - Ensure you've requested Claude 3 model access
   - Check IAM permissions include `bedrock:InvokeModel`

2. **CORS Errors**
   - Update API Gateway CORS settings
   - Redeploy API after changes

3. **Lambda Timeout**
   - Increase timeout in CloudFormation template
   - Monitor CloudWatch logs for performance

**Support:**
- AWS Documentation: https://docs.aws.amazon.com/bedrock/
- TutorFlow Issues: Create GitHub issue with error details