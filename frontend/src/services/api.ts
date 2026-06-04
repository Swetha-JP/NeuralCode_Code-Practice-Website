import axios from 'axios';

const API_BASE_URL = 'http://localhost:8001';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth API
export const authAPI = {
  register: (userData: { email: string; username: string; password: string }) =>
    api.post('/api/auth/register', userData),
  
  login: (credentials: { email: string; password: string }) =>
    api.post('/api/auth/login', credentials),
  
  getProfile: () => api.get('/api/auth/profile'),
};

// Code execution API
export const codeAPI = {
  execute: (codeData: { code: string; language: string; input?: string }) =>
    api.post('/api/execute', codeData),
  
  getExecution: (executionId: string) =>
    api.get(`/api/execute/${executionId}`),
  
  analyze: (code: string, language: string = 'python') =>
    api.post('/api/analyze', { code, language }),
  
  optimize: (code: string, complexityResult?: any) =>
    api.post('/api/optimize', { code, complexity_result: complexityResult }),
};

// Session API
export const sessionAPI = {
  create: (name: string) =>
    api.post('/api/sessions', { name }),
  
  get: (sessionId: string) =>
    api.get(`/api/sessions/${sessionId}`),
};

// AI API
export const aiAPI = {
  ask: (question: string, codeContext?: string) =>
    api.post('/api/ai/ask', { question, code_context: codeContext }),
  
  getHistory: () =>
    api.get('/api/ai/history'),
};

export default api;