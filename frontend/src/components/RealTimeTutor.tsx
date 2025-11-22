import React, { useState, useEffect, useRef } from 'react';
import {
  Box,
  Paper,
  TextField,
  Typography,
  Alert,
  Chip,
  Fade,
  LinearProgress,
} from '@mui/material';
import {
  CheckCircle as CheckIcon,
  Help as HelpIcon,
  Lightbulb as LightbulbIcon,
  Psychology as BrainIcon,
} from '@mui/icons-material';
import { tutorAPI } from '../services/api';

interface RealTimeTutorProps {
  studentId: string;
  topic: string;
  problemStatement: string;
}

interface StepFeedback {
  status: 'correct' | 'needs_help' | 'partial' | 'redirect' | 'almost' | 'continue' | 'guide' | 'encourage';
  feedback: string;
  hint?: string;
  next_guidance?: string;
  validation?: string;
}

export const RealTimeTutor: React.FC<RealTimeTutorProps> = ({
  studentId,
  topic,
  problemStatement,
}) => {
  const [currentStep, setCurrentStep] = useState('');
  const [stepNumber, setStepNumber] = useState(1);
  const [steps, setSteps] = useState<string[]>([]);
  const [feedback, setFeedback] = useState<StepFeedback | null>(null);
  const [isTyping, setIsTyping] = useState(false);
  const [showHint, setShowHint] = useState(false);
  const typingTimer = useRef<NodeJS.Timeout>();
  // Removed WebSocket - using direct API calls

  const analyzeStep = async (content: string) => {
    if (!content.trim()) return;

    try {
      const analysis = await tutorAPI.analyzeStep(content, topic, stepNumber, studentId);
      setFeedback(analysis);
    } catch (error) {
      console.error('Error analyzing step:', error);
    }
  };

  const handleStepChange = (value: string) => {
    setCurrentStep(value);
    setIsTyping(true);
    
    // Clear previous timer
    if (typingTimer.current) {
      clearTimeout(typingTimer.current);
    }
    
    // Analyze after user stops typing for 1 second
    typingTimer.current = setTimeout(() => {
      setIsTyping(false);
      if (value.trim()) {
        analyzeStep(value);
      }
    }, 1000);
  };

  const submitStep = () => {
    if (currentStep.trim()) {
      setSteps([...steps, currentStep]);
      setStepNumber(stepNumber + 1);
      setCurrentStep('');
      setFeedback(null);
      setShowHint(false);
    }
  };

  const handleKeyPress = (event: React.KeyboardEvent) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      submitStep();
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'correct': return <CheckIcon color="success" />;
      case 'needs_help': return <HelpIcon color="warning" />;
      case 'partial': return <LightbulbIcon color="info" />;
      default: return <BrainIcon color="primary" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'correct': return 'success';
      case 'needs_help': return 'warning';
      case 'partial': return 'info';
      case 'redirect': return 'secondary';
      default: return 'primary';
    }
  };

  return (
    <Box>
      {/* Problem Statement */}
      <Paper elevation={1} sx={{ p: 2, mb: 2, bgcolor: 'grey.50' }}>
        <Typography variant="h6" gutterBottom>
          Problem: {topic}
        </Typography>
        <Typography variant="body1">{problemStatement}</Typography>
      </Paper>

      {/* Previous Steps */}
      {steps.map((step, index) => (
        <Paper key={index} elevation={1} sx={{ p: 2, mb: 1, bgcolor: 'success.light', color: 'success.contrastText' }}>
          <Typography variant="body2" sx={{ fontWeight: 'bold' }}>
            Step {index + 1}: ✅
          </Typography>
          <Typography variant="body1">{step}</Typography>
        </Paper>
      ))}

      {/* Current Step Input */}
      <Paper elevation={2} sx={{ p: 3, mb: 2 }}>
        <Typography variant="h6" gutterBottom>
          Step {stepNumber}
        </Typography>
        
        <TextField
          fullWidth
          multiline
          rows={3}
          value={currentStep}
          onChange={(e) => handleStepChange(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Type your next step or reasoning..."
          variant="outlined"
          sx={{ mb: 2 }}
        />

        {isTyping && (
          <Box sx={{ mb: 2 }}>
            <Typography variant="caption" color="text.secondary">
              🤖 Analyzing your work...
            </Typography>
            <LinearProgress />
          </Box>
        )}

        {/* Real-time Feedback */}
        {feedback && (
          <Fade in={true}>
            <Box sx={{ mb: 2 }}>
              <Alert 
                severity={getStatusColor(feedback.status) as any}
                icon={getStatusIcon(feedback.status)}
                sx={{ mb: 1 }}
              >
                <Typography variant="body1">
                  {feedback.feedback}
                </Typography>
              </Alert>

              {feedback.next_guidance && (
                <Alert severity="info" sx={{ mb: 1 }}>
                  <Typography variant="body2">
                    <strong>Next:</strong> {feedback.next_guidance}
                  </Typography>
                </Alert>
              )}

              {feedback.validation && (
                <Alert severity="success" sx={{ mb: 1 }}>
                  <Typography variant="body2">
                    <strong>Pro tip:</strong> {feedback.validation}
                  </Typography>
                </Alert>
              )}

              {feedback.hint && (
                <Box sx={{ mt: 1 }}>
                  <Chip
                    icon={<LightbulbIcon />}
                    label="Show Hint"
                    onClick={() => setShowHint(!showHint)}
                    color={showHint ? 'primary' : 'default'}
                    variant={showHint ? 'filled' : 'outlined'}
                  />
                  
                  {showHint && (
                    <Alert severity="info" sx={{ mt: 1 }}>
                      <Typography variant="body2">
                        💡 {feedback.hint}
                      </Typography>
                    </Alert>
                  )}
                </Box>
              )}
            </Box>
          </Fade>
        )}
      </Paper>

      {/* Progress Indicator */}
      <Paper elevation={1} sx={{ p: 2, textAlign: 'center' }}>
        <Typography variant="body2" color="text.secondary">
          Steps completed: {steps.length} | Current step: {stepNumber}
        </Typography>
        <Typography variant="caption" color="text.secondary">
          🎯 I'm watching your work and will help you immediately if you get stuck!
        </Typography>
      </Paper>
    </Box>
  );
};