import React, { useState } from 'react';
import {
  Box,
  Paper,
  Typography,
  Alert,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Chip,
  Button,
  LinearProgress,
} from '@mui/material';
import {
  ExpandMore as ExpandMoreIcon,
  Lightbulb as LightbulbIcon,
  TrendingUp as TrendingUpIcon,
  TrendingDown as TrendingDownIcon,
} from '@mui/icons-material';
import ReactMarkdown from 'react-markdown';
import { TutorResponse } from '../types';
import { tutorAPI } from '../services/api';

interface TutorFeedbackProps {
  response: TutorResponse;
  studentId: string;
  problemId: string;
  currentStep: number;
}

export const TutorFeedback: React.FC<TutorFeedbackProps> = ({
  response,
  studentId,
  problemId,
  currentStep,
}) => {
  const [hint, setHint] = useState<string>('');
  const [loadingHint, setLoadingHint] = useState(false);

  const getHint = async () => {
    setLoadingHint(true);
    try {
      const hintResponse = await tutorAPI.getHint(studentId, problemId, currentStep);
      setHint(hintResponse.hint);
    } catch (error) {
      console.error('Error getting hint:', error);
    } finally {
      setLoadingHint(false);
    }
  };

  const getDifficultyIcon = (adjustment: number) => {
    if (adjustment > 0) return <TrendingUpIcon color="success" />;
    if (adjustment < 0) return <TrendingDownIcon color="warning" />;
    return null;
  };

  const getDifficultyText = (adjustment: number) => {
    if (adjustment > 0) return 'Great progress! Moving to harder problems.';
    if (adjustment < 0) return 'Let\'s practice with easier problems first.';
    return 'You\'re at the right difficulty level.';
  };

  return (
    <Box>
      {/* Main Feedback */}
      <Paper elevation={2} sx={{ p: 3, mb: 2 }}>
        <Typography variant="h6" gutterBottom color="primary">
          Tutor Feedback
        </Typography>
        <ReactMarkdown>{response.feedback}</ReactMarkdown>
      </Paper>

      {/* Encouragement */}
      <Alert severity="success" sx={{ mb: 2 }}>
        <Typography variant="body1">
          {response.encouragement}
        </Typography>
      </Alert>

      {/* Reasoning Explanation */}
      {response.reasoning_explanation && (
        <Paper elevation={1} sx={{ p: 2, mb: 2, bgcolor: 'info.light', color: 'info.contrastText' }}>
          <Typography variant="subtitle2" gutterBottom>
            Why this works:
          </Typography>
          <ReactMarkdown>{response.reasoning_explanation}</ReactMarkdown>
        </Paper>
      )}

      {/* Conceptual Gaps */}
      {response.conceptual_gaps.length > 0 && (
        <Paper elevation={1} sx={{ mb: 2 }}>
          <Accordion>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Typography variant="subtitle1">
                Areas for Improvement ({response.conceptual_gaps.length})
              </Typography>
            </AccordionSummary>
            <AccordionDetails>
              {response.conceptual_gaps.map((gap, index) => (
                <Box key={index} sx={{ mb: 2 }}>
                  <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
                    <Typography variant="subtitle2" sx={{ mr: 1 }}>
                      {gap.concept}
                    </Typography>
                    <Chip
                      size="small"
                      label={`${Math.round(gap.severity * 100)}% gap`}
                      color={gap.severity > 0.7 ? 'error' : gap.severity > 0.4 ? 'warning' : 'info'}
                    />
                  </Box>
                  <LinearProgress
                    variant="determinate"
                    value={gap.severity * 100}
                    color={gap.severity > 0.7 ? 'error' : gap.severity > 0.4 ? 'warning' : 'info'}
                    sx={{ mb: 1 }}
                  />
                  {gap.suggested_resources.length > 0 && (
                    <Typography variant="body2" color="text.secondary">
                      Suggested resources: {gap.suggested_resources.join(', ')}
                    </Typography>
                  )}
                </Box>
              ))}
            </AccordionDetails>
          </Accordion>
        </Paper>
      )}

      {/* Hint Section */}
      <Paper elevation={1} sx={{ p: 2, mb: 2 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
          <LightbulbIcon color="warning" sx={{ mr: 1 }} />
          <Typography variant="subtitle1">Need a hint?</Typography>
        </Box>
        
        {!hint && (
          <Button
            variant="outlined"
            onClick={getHint}
            disabled={loadingHint}
            startIcon={<LightbulbIcon />}
          >
            {loadingHint ? 'Getting hint...' : 'Get Adaptive Hint'}
          </Button>
        )}
        
        {hint && (
          <Alert severity="info">
            <ReactMarkdown>{hint}</ReactMarkdown>
          </Alert>
        )}
      </Paper>

      {/* Difficulty Adjustment */}
      <Paper elevation={1} sx={{ p: 2 }}>
        <Box sx={{ display: 'flex', alignItems: 'center' }}>
          {getDifficultyIcon(response.difficulty_adjustment)}
          <Typography variant="body2" sx={{ ml: 1 }}>
            {getDifficultyText(response.difficulty_adjustment)}
          </Typography>
        </Box>
      </Paper>
    </Box>
  );
};