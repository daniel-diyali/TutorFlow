import React, { useState, useEffect } from 'react';
import {
  Box,
  Paper,
  TextField,
  Button,
  Typography,
  Stepper,
  Step,
  StepLabel,
  StepContent,
  Alert,
  CircularProgress,
} from '@mui/material';
import { WorkStep, StudentWork, TutorResponse } from '../types';
import { tutorAPI } from '../services/api';

interface WorkTrackerProps {
  studentId: string;
  problemId: string;
  subject: string;
  topic: string;
  onResponse: (response: TutorResponse) => void;
}

export const WorkTracker: React.FC<WorkTrackerProps> = ({
  studentId,
  problemId,
  subject,
  topic,
  onResponse,
}) => {
  const [steps, setSteps] = useState<WorkStep[]>([]);
  const [currentStep, setCurrentStep] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [finalAnswer, setFinalAnswer] = useState('');

  const addStep = () => {
    if (currentStep.trim()) {
      const newStep: WorkStep = {
        step_number: steps.length + 1,
        content: currentStep.trim(),
        timestamp: new Date().toISOString(),
      };
      setSteps([...steps, newStep]);
      setCurrentStep('');
    }
  };

  const submitWork = async () => {
    if (steps.length === 0) return;

    setIsSubmitting(true);
    try {
      const work: StudentWork = {
        student_id: studentId,
        problem_id: problemId,
        subject,
        topic,
        steps,
        final_answer: finalAnswer || undefined,
      };

      const response = await tutorAPI.submitWork(work);
      onResponse(response);
    } catch (error) {
      console.error('Error submitting work:', error);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleKeyPress = (event: React.KeyboardEvent) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      addStep();
    }
  };

  return (
    <Paper elevation={2} sx={{ p: 3, mb: 3 }}>
      <Typography variant="h6" gutterBottom>
        Work Tracker - {topic}
      </Typography>
      
      <Box sx={{ mb: 3 }}>
        <Stepper orientation="vertical" activeStep={steps.length}>
          {steps.map((step, index) => (
            <Step key={index} completed>
              <StepLabel>Step {step.step_number}</StepLabel>
              <StepContent>
                <Typography variant="body2" sx={{ whiteSpace: 'pre-wrap' }}>
                  {step.content}
                </Typography>
              </StepContent>
            </Step>
          ))}
          <Step active>
            <StepLabel>Current Step</StepLabel>
            <StepContent>
              <TextField
                fullWidth
                multiline
                rows={3}
                value={currentStep}
                onChange={(e) => setCurrentStep(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Describe your current step or reasoning..."
                variant="outlined"
                sx={{ mb: 2 }}
              />
              <Button
                variant="contained"
                onClick={addStep}
                disabled={!currentStep.trim()}
                sx={{ mr: 1 }}
              >
                Add Step
              </Button>
            </StepContent>
          </Step>
        </Stepper>
      </Box>

      {steps.length > 0 && (
        <Box sx={{ mb: 2 }}>
          <TextField
            fullWidth
            label="Final Answer (optional)"
            value={finalAnswer}
            onChange={(e) => setFinalAnswer(e.target.value)}
            variant="outlined"
            sx={{ mb: 2 }}
          />
          
          <Button
            variant="contained"
            color="primary"
            onClick={submitWork}
            disabled={isSubmitting}
            startIcon={isSubmitting ? <CircularProgress size={20} /> : null}
          >
            {isSubmitting ? 'Analyzing...' : 'Get Feedback'}
          </Button>
        </Box>
      )}

      {steps.length === 0 && (
        <Alert severity="info">
          Start by describing your first step or approach to solving this problem.
        </Alert>
      )}
    </Paper>
  );
};