export interface WorkStep {
  step_number: number;
  content: string;
  timestamp: string;
  is_correct?: boolean;
}

export interface StudentWork {
  student_id: string;
  problem_id: string;
  subject: string;
  topic: string;
  steps: WorkStep[];
  final_answer?: string;
}

export interface ConceptualGap {
  concept: string;
  severity: number;
  evidence: string[];
  suggested_resources: string[];
}

export interface TutorResponse {
  feedback: string;
  conceptual_gaps: ConceptualGap[];
  next_hint?: string;
  encouragement: string;
  reasoning_explanation?: string;
  difficulty_adjustment: number;
}

export interface PracticeQuestion {
  question_id: string;
  content: string;
  subject: string;
  topic: string;
  difficulty: 'beginner' | 'intermediate' | 'advanced';
  expected_steps: string[];
  learning_objectives: string[];
}

export interface StudentProgress {
  student_id: string;
  mastered_concepts: string[];
  struggling_concepts: ConceptualGap[];
  recommended_practice: string[];
  overall_score: number;
  last_updated: string;
}