import React, { useState, useEffect } from 'react';
import {
  Container,
  Grid,
  Paper,
  Typography,
  TextField,
  Button,
  Box,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material';
import { RealTimeTutor } from '../components/RealTimeTutor';
import { TutorResponse, StudentProgress } from '../types';
import { tutorAPI } from '../services/api';

export const TutorSession: React.FC = () => {
  const [studentId] = useState('student_001'); // In real app, get from auth
  const [problemId, setProblemId] = useState('');
  const [subject, setSubject] = useState('mathematics');
  const [topic, setTopic] = useState('');
  const [problemStatement, setProblemStatement] = useState('');
  const [tutorResponse, setTutorResponse] = useState<TutorResponse | null>(null);
  const [progress, setProgress] = useState<StudentProgress | null>(null);
  const [sessionStarted, setSessionStarted] = useState(false);

  useEffect(() => {
    loadProgress();
  }, []);

  const loadProgress = async () => {
    try {
      const progressData = await tutorAPI.getProgress(studentId);
      setProgress(progressData);
    } catch (error) {
      console.error('Error loading progress:', error);
    }
  };

  const startSession = () => {
    if (problemStatement.trim() && topic.trim()) {
      setProblemId(`${subject}_${topic}_${Date.now()}`);
      setSessionStarted(true);
    }
  };

  const handleTutorResponse = (response: TutorResponse) => {
    setTutorResponse(response);
    loadProgress(); // Refresh progress after feedback
  };

  const resetSession = () => {
    setSessionStarted(false);
    setTutorResponse(null);
    setProblemStatement('');
    setTopic('');
    setProblemId('');
  };

  if (!sessionStarted) {
    return (
      <Container maxWidth="md" sx={{ py: 4 }}>
        <Paper elevation={3} sx={{ p: 4 }}>
          <Typography variant="h4" gutterBottom align="center" color="primary">
            TutorFlow - Intelligent Tutoring
          </Typography>
          
          <Typography variant="body1" paragraph align="center" color="text.secondary">
            Get step-by-step guidance that teaches you how to think, not just what to answer.
          </Typography>

          <Box sx={{ mt: 4 }}>
            <FormControl fullWidth sx={{ mb: 3 }}>
              <InputLabel>Subject</InputLabel>
              <Select
                value={subject}
                onChange={(e) => setSubject(e.target.value)}
                label="Subject"
              >
                <MenuItem value="mathematics">Mathematics</MenuItem>
                <MenuItem value="physics">Physics</MenuItem>
                <MenuItem value="chemistry">Chemistry</MenuItem>
                <MenuItem value="computer_science">Computer Science</MenuItem>
              </Select>
            </FormControl>

            <TextField
              fullWidth
              label="Topic"
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              placeholder="e.g., Quadratic Equations, Newton's Laws, etc."
              sx={{ mb: 3 }}
            />

            <TextField
              fullWidth
              multiline
              rows={4}
              label="Problem Statement"
              value={problemStatement}
              onChange={(e) => setProblemStatement(e.target.value)}
              placeholder="Paste or type the problem you're working on..."
              sx={{ mb: 3 }}
            />

            <Button
              variant="contained"
              size="large"
              fullWidth
              onClick={startSession}
              disabled={!problemStatement.trim() || !topic.trim()}
            >
              Start Tutoring Session
            </Button>
          </Box>

          {progress && (
            <Box sx={{ mt: 4, p: 2, bgcolor: 'grey.50', borderRadius: 1 }}>
              <Typography variant="h6" gutterBottom>
                Your Progress
              </Typography>
              <Typography variant="body2">
                Overall Score: {Math.round(progress.overall_score * 100)}%
              </Typography>
              <Typography variant="body2">
                Mastered Concepts: {progress.mastered_concepts.length}
              </Typography>
              <Typography variant="body2">
                Areas to Improve: {progress.struggling_concepts.length}
              </Typography>
            </Box>
          )}
        </Paper>
      </Container>
    );
  }

  return (
    <Container maxWidth="lg" sx={{ py: 2 }}>
      <Box sx={{ mb: 2, display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <Typography variant="h5" color="primary">
          Working on: {topic}
        </Typography>
        <Button variant="outlined" onClick={resetSession}>
          New Problem
        </Button>
      </Box>

      <Grid container spacing={3}>
        <Grid item xs={12}>
          <RealTimeTutor
            studentId={studentId}
            topic={topic}
            problemStatement={problemStatement}
          />
        </Grid>
      </Grid>
    </Container>
  );
};