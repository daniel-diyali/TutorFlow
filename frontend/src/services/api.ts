import axios from 'axios';
import { StudentWork, TutorResponse, PracticeQuestion, StudentProgress } from '../types';

const API_BASE = process.env.REACT_APP_API_URL || 'https://m60nourr7e.execute-api.us-east-1.amazonaws.com/prod';

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const tutorAPI = {
  analyzeStep: async (content: string, topic: string, stepNumber: number, studentId: string): Promise<any> => {
    const response = await api.post('/analyze-step', {
      content,
      topic,
      step_number: stepNumber,
      student_id: studentId
    });
    return response.data;
  },

  submitWork: async (work: StudentWork): Promise<TutorResponse> => {
    const response = await api.post('/submit-work', work);
    return response.data;
  },

  getHint: async (studentId: string, problemId: string, currentStep: number): Promise<{ hint: string }> => {
    const response = await api.post('/get-hint', {
      student_id: studentId,
      problem_id: problemId,
      current_step: currentStep,
    });
    return response.data;
  },

  getComprehensiveFeedback: async (studentId: string, topic: string, steps: string[]): Promise<any> => {
    const response = await api.post('/get-feedback', {
      student_id: studentId,
      topic,
      steps
    });
    return response.data;
  },

  generatePractice: async (
    studentId: string,
    topic: string,
    difficulty: number
  ): Promise<PracticeQuestion[]> => {
    const response = await api.post('/generate-practice', {
      student_id: studentId,
      topic,
      difficulty,
    });
    return response.data;
  },

  getProgress: async (studentId: string): Promise<StudentProgress> => {
    const response = await api.get(`/student-progress/${studentId}`);
    return response.data;
  },
};