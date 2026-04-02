import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth API
export const authAPI = {
  register: (data: any) => api.post('/auth/register', data),
  login: (data: any) => api.post('/auth/login', data),
  refreshToken: (refreshToken: string) => api.post('/auth/refresh', { refresh_token: refreshToken }),
  getCurrentUser: () => api.get('/auth/me'),
  updateProfile: (data: any) => api.put('/auth/me', data),
  deleteProfile: () => api.delete('/auth/me'),
};

// Codeforces Verification API
export const cfVerificationAPI = {
  startVerification: (handle: string) => api.post('/codeforces/verify/start', { codeforces_handle: handle }),
  checkVerification: (token: string) => api.post('/codeforces/verify/check', { verification_token: token }),
  getStatus: (userId: number) => api.get(`/codeforces/verify/status/${userId}`),
};

// Leaderboard API
export const leaderboardAPI = {
  getLeaderboard: (period: string = 'all', limit: number = 50) =>
    api.get('/leaderboard', { params: { period, limit } }),
};

// Comparison API
export const comparisonAPI = {
  compareUsers: (handle1: string, handle2: string) =>
    api.post('/compare', { handle1, handle2 }),
};

// Problems API
export const problemsAPI = {
  suggestProblems: (data: { rating?: number; tags?: string[] | string; count?: number }) => {
    // Convert tags array to comma-separated string if needed
    const payload = {
      ...data,
      tags: Array.isArray(data.tags) ? data.tags.join(',') : data.tags,
    };
    return api.post('/problems/suggest', payload);
  },
  getTags: () => api.get('/problems/tags'),
};

export default api;
