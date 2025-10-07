// API service for connecting frontend to backend
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000';

export interface AnalysisRequest {
  text?: string;
  url?: string;
  image_path?: string;
  user_id?: string;
}

export interface AnalysisResult {
  input_text: string;
  input_type: string;
  final_verdict: 'LIKELY_FAKE' | 'LIKELY_RELIABLE' | 'QUESTIONABLE' | 'NEEDS_VERIFICATION' | 'ERROR';
  overall_confidence: number;
  analysis_details: {
    ml_analysis?: any;
    heuristic_analysis?: any;
    newsapi_analysis?: any;
    reddit_analysis?: any;
    factcheck_analysis?: any;
  };
  timestamp: string;
  analysis_id?: number;
  analysis_methods_used: string[];
}

export interface DashboardData {
  overall_stats: {
    total_analyses: number;
    fake_count: number;
    real_count: number;
    questionable_count: number;
    needs_verification_count: number;
  };
  timeline_data: Array<{
    date: string;
    total_analyses: number;
    fake_count: number;
    real_count: number;
    questionable_count: number;
    needs_verification_count: number;
  }>;
  recent_analyses: Array<{
    id: number;
    input_text: string;
    input_type: string;
    final_verdict: string;
    overall_confidence: number;
    timestamp: string;
  }>;
}

class ApiService {
  private async makeRequest<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${API_BASE_URL}${endpoint}`;
    
    const defaultHeaders = {
      'Content-Type': 'application/json',
    };

    const config: RequestInit = {
      ...options,
      headers: {
        ...defaultHeaders,
        ...options.headers,
      },
    };

    try {
      const response = await fetch(url, config);
      
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.error || `HTTP error! status: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('API request failed:', error);
      throw error;
    }
  }

  async analyzeContent(request: AnalysisRequest): Promise<AnalysisResult> {
    return this.makeRequest<AnalysisResult>('/api/analyze', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  }

  async getDashboard(days: number = 30): Promise<DashboardData> {
    return this.makeRequest<DashboardData>(`/api/dashboard?days=${days}`);
  }

  async getAnalysis(analysisId: number): Promise<AnalysisResult> {
    return this.makeRequest<AnalysisResult>(`/api/analysis/${analysisId}`);
  }

  async getUserAnalyses(userId: string, limit: number = 50): Promise<{ analyses: any[] }> {
    return this.makeRequest<{ analyses: any[] }>(`/api/user/${userId}/analyses?limit=${limit}`);
  }

  async uploadImage(file: File): Promise<{ extracted_text: string; confidence: number }> {
    const formData = new FormData();
    formData.append('image', file);

    return this.makeRequest<{ extracted_text: string; confidence: number }>('/api/upload/image', {
      method: 'POST',
      headers: {}, // Let browser set Content-Type for FormData
      body: formData,
    });
  }

  async healthCheck(): Promise<{ status: string; message: string }> {
    return this.makeRequest<{ status: string; message: string }>('/health');
  }
}

export const apiService = new ApiService();
export default apiService;
