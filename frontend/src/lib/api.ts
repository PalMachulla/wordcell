import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export type AssessmentType = 'ai_readiness' | 'digital_presence';

export interface StartAssessmentRequest {
  company_name: string;
  company_website?: string;
  industry?: string;
  assessment_type?: AssessmentType;
}

export interface AssessmentStatus {
  assessment_id: string;
  status: 'pending' | 'researching' | 'analyzing' | 'completed' | 'error';
  progress: number;
  message: string;
}

export interface DimensionScore {
  dimension: string;
  score: number;
  maturity_level: string;
  evidence: string[];
  strengths: string[];
  gaps: string[];
  recommendations: string[];
  confidence?: string;
}

export interface AssessmentResult {
  assessment_id: string;
  company_name: string;
  company_website?: string;
  industry?: string;
  assessment_type?: AssessmentType;
  status: string;
  overall_score: number;
  overall_maturity_level: string;
  dimension_scores: Record<string, DimensionScore>;
  research_summary: string;
  recommendations: string[];
  consulting_opportunities: Array<{
    dimension: string;
    category?: string;
    opportunity: string;
    priority: string;
  }>;
  timestamp: string;
}

export const assessmentApi = {
  async startAssessment(data: StartAssessmentRequest) {
    const response = await api.post<{ assessment_id: string; status: string; message: string }>(
      '/api/assessments',
      data
    );
    return response.data;
  },

  async getAssessmentStatus(assessmentId: string) {
    const response = await api.get<AssessmentStatus>(
      `/api/assessments/${assessmentId}/status`
    );
    return response.data;
  },

  async getAssessmentResults(assessmentId: string) {
    const response = await api.get<AssessmentResult>(
      `/api/assessments/${assessmentId}`
    );
    return response.data;
  },

  async listAssessments() {
    const response = await api.get('/api/assessments');
    return response.data;
  },

  async healthCheck() {
    const response = await api.get('/api/health');
    return response.data;
  },

  streamProgress(assessmentId: string, onEvent: (event: ProgressEvent) => void, onError?: (error: Error) => void) {
    const eventSource = new EventSource(`${API_URL}/api/assessments/${assessmentId}/stream`);

    eventSource.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        onEvent(data);

        // Close connection if done
        if (data.type === 'done') {
          eventSource.close();
        }
      } catch (e) {
        console.error('Failed to parse SSE event:', e);
      }
    };

    eventSource.onerror = (error) => {
      console.error('SSE error:', error);
      if (onError) {
        onError(new Error('SSE connection error'));
      }
      eventSource.close();
    };

    return eventSource;
  },
};

export interface ProgressEvent {
  timestamp: string;
  type: 'info' | 'phase' | 'tool' | 'tool_done' | 'analysis' | 'score' | 'complete' | 'error' | 'done';
  message: string;
  detail?: string;
  status?: string;
}

export default api;
