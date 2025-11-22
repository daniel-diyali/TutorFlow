import boto3
import json
from typing import List, Dict, Optional
from datetime import datetime
import numpy as np
from models import StudentWork, TutorResponse, ConceptualGap, PracticeQuestion, DifficultyLevel, StudentProgress

class ReasoningChain:
    """Custom reasoning chain implementation for step-by-step analysis"""
    
    def __init__(self, bedrock_client):
        self.bedrock = bedrock_client
        
    async def analyze_work_steps(self, work: StudentWork) -> Dict:
        """Analyze each step in student's work"""
        prompt = f"""
        Analyze this student's work step by step:
        Subject: {work.subject}
        Topic: {work.topic}
        
        Steps taken:
        {chr(10).join([f"{i+1}. {step.content}" for i, step in enumerate(work.steps)])}
        
        For each step, identify:
        1. Correctness (correct/incorrect/partially correct)
        2. Conceptual understanding demonstrated
        3. Common misconceptions revealed
        4. Missing knowledge gaps
        
        Return analysis in JSON format.
        """
        
        response = self.bedrock.invoke_model(
            modelId="anthropic.claude-3-5-sonnet-20241022-v2:0",
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 1000,
                "messages": [{"role": "user", "content": prompt}]
            })
        )
        
        result = json.loads(response['body'].read())
        return json.loads(result['content'][0]['text'])

class TutorAgent:
    """Main AI tutor agent using AWS services"""
    
    def __init__(self, bedrock_client, dynamodb_resource):
        self.bedrock = bedrock_client
        self.dynamodb = dynamodb_resource
        self.reasoning_chain = ReasoningChain(bedrock_client)
        
        # Initialize DynamoDB tables
        self.student_table = self.dynamodb.Table('tutorflow_students')
        self.work_table = self.dynamodb.Table('tutorflow_work_history')
        
    async def analyze_work(self, work: StudentWork) -> TutorResponse:
        """Main analysis function - traces work and provides feedback"""
        
        # Step 1: Analyze work using reasoning chain
        analysis = await self.reasoning_chain.analyze_work_steps(work)
        
        # Step 2: Identify conceptual gaps
        gaps = self._identify_gaps(analysis, work)
        
        # Step 3: Generate adaptive feedback
        feedback = await self._generate_feedback(work, analysis, gaps)
        
        # Step 4: Store work history
        await self._store_work_history(work, analysis)
        
        # Step 5: Determine difficulty adjustment
        difficulty_adj = self._calculate_difficulty_adjustment(analysis)
        
        return TutorResponse(
            feedback=feedback['main_feedback'],
            conceptual_gaps=gaps,
            next_hint=feedback.get('hint'),
            encouragement=feedback['encouragement'],
            reasoning_explanation=feedback.get('reasoning'),
            difficulty_adjustment=difficulty_adj
        )
    
    def _identify_gaps(self, analysis: Dict, work: StudentWork) -> List[ConceptualGap]:
        """Identify conceptual gaps from work analysis"""
        gaps = []
        
        for step_analysis in analysis.get('step_analyses', []):
            if step_analysis.get('misconceptions'):
                for misconception in step_analysis['misconceptions']:
                    gap = ConceptualGap(
                        concept=misconception['concept'],
                        severity=misconception['severity'],
                        evidence=[step_analysis['step_content']],
                        suggested_resources=misconception.get('resources', [])
                    )
                    gaps.append(gap)
        
        return gaps
    
    async def _generate_feedback(self, work: StudentWork, analysis: Dict, gaps: List[ConceptualGap]) -> Dict:
        """Generate personalized feedback using AWS Bedrock"""
        
        gaps_summary = "\n".join([f"- {gap.concept} (severity: {gap.severity})" for gap in gaps])
        
        prompt = f"""
        You are an expert tutor. Provide encouraging, educational feedback for this student's work.
        
        Student's work analysis: {json.dumps(analysis, indent=2)}
        Identified gaps: {gaps_summary}
        
        Generate:
        1. Main feedback (encouraging, specific, educational)
        2. Next hint (if needed, don't give away answer)
        3. Encouragement message
        4. Brief reasoning explanation for correct parts
        
        Focus on teaching, not just correcting. Be supportive and guide discovery.
        """
        
        response = self.bedrock.invoke_model(
            modelId="anthropic.claude-3-5-sonnet-20241022-v2:0",
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 800,
                "messages": [{"role": "user", "content": prompt}]
            })
        )
        
        result = json.loads(response['body'].read())
        return json.loads(result['content'][0]['text'])
    
    async def generate_hint(self, student_id: str, problem_id: str, current_step: int) -> str:
        """Generate adaptive hint based on student's current progress"""
        
        # Get student's work history
        history = await self._get_work_history(student_id, problem_id)
        
        prompt = f"""
        Generate a helpful hint for step {current_step} of this problem.
        Student's previous attempts: {json.dumps(history, indent=2)}
        
        Hint should:
        - Guide thinking without giving away answer
        - Address common misconceptions
        - Build on what student already knows
        - Be encouraging and specific
        """
        
        response = self.bedrock.invoke_model(
            modelId="anthropic.claude-3-5-sonnet-20241022-v2:0",
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 300,
                "messages": [{"role": "user", "content": prompt}]
            })
        )
        
        result = json.loads(response['body'].read())
        return result['content'][0]['text']
    
    async def generate_practice_questions(self, student_id: str, topic: str, difficulty: int) -> List[PracticeQuestion]:
        """Generate personalized practice questions"""
        
        # Get student progress
        progress = await self.get_student_progress(student_id)
        
        prompt = f"""
        Generate 3 practice questions for:
        Topic: {topic}
        Difficulty: {difficulty}/10
        Student's weak areas: {[gap.concept for gap in progress.struggling_concepts]}
        
        Each question should:
        - Target identified weak areas
        - Be appropriately challenging
        - Include expected solution steps
        - Have clear learning objectives
        """
        
        response = self.bedrock.invoke_model(
            modelId="anthropic.claude-3-5-sonnet-20241022-v2:0",
            body=json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 1200,
                "messages": [{"role": "user", "content": prompt}]
            })
        )
        
        result = json.loads(response['body'].read())
        questions_data = json.loads(result['content'][0]['text'])
        
        questions = []
        for q_data in questions_data['questions']:
            question = PracticeQuestion(
                question_id=f"{student_id}_{topic}_{datetime.now().timestamp()}",
                content=q_data['content'],
                subject=q_data['subject'],
                topic=topic,
                difficulty=DifficultyLevel(q_data['difficulty']),
                expected_steps=q_data['expected_steps'],
                learning_objectives=q_data['learning_objectives']
            )
            questions.append(question)
        
        return questions
    
    async def get_student_progress(self, student_id: str) -> StudentProgress:
        """Get comprehensive student progress analysis"""
        
        try:
            response = self.student_table.get_item(Key={'student_id': student_id})
            if 'Item' in response:
                item = response['Item']
                return StudentProgress(
                    student_id=student_id,
                    mastered_concepts=item.get('mastered_concepts', []),
                    struggling_concepts=[
                        ConceptualGap(**gap) for gap in item.get('struggling_concepts', [])
                    ],
                    recommended_practice=item.get('recommended_practice', []),
                    overall_score=item.get('overall_score', 0.0),
                    last_updated=datetime.fromisoformat(item.get('last_updated', datetime.now().isoformat()))
                )
        except Exception:
            pass
        
        # Return default progress for new students
        return StudentProgress(
            student_id=student_id,
            mastered_concepts=[],
            struggling_concepts=[],
            recommended_practice=[],
            overall_score=0.0,
            last_updated=datetime.now()
        )
    
    def _calculate_difficulty_adjustment(self, analysis: Dict) -> int:
        """Calculate difficulty adjustment based on performance"""
        correct_steps = sum(1 for step in analysis.get('step_analyses', []) if step.get('correctness') == 'correct')
        total_steps = len(analysis.get('step_analyses', []))
        
        if total_steps == 0:
            return 0
        
        accuracy = correct_steps / total_steps
        
        if accuracy > 0.8:
            return 1  # Increase difficulty
        elif accuracy < 0.4:
            return -1  # Decrease difficulty
        else:
            return 0  # Keep same difficulty
    
    async def _store_work_history(self, work: StudentWork, analysis: Dict):
        """Store work history in DynamoDB"""
        try:
            self.work_table.put_item(
                Item={
                    'student_id': work.student_id,
                    'problem_id': work.problem_id,
                    'timestamp': datetime.now().isoformat(),
                    'work_data': work.dict(),
                    'analysis': analysis
                }
            )
        except Exception as e:
            print(f"Error storing work history: {e}")
    
    async def _get_work_history(self, student_id: str, problem_id: str) -> List[Dict]:
        """Retrieve work history from DynamoDB"""
        try:
            response = self.work_table.query(
                KeyConditionExpression='student_id = :sid AND begins_with(problem_id, :pid)',
                ExpressionAttributeValues={
                    ':sid': student_id,
                    ':pid': problem_id
                },
                Limit=5
            )
            return response.get('Items', [])
        except Exception:
            return []