import axios from 'axios';

// Create axios instance with default configuration
export const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || '/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  (config) => {
    // Add any auth tokens or other headers here if needed
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    // Handle common errors
    if (error.response) {
      // Server responded with error status
      console.error('API Error:', error.response.data);
    } else if (error.request) {
      // Request was made but no response
      console.error('Network Error:', error.request);
    } else {
      // Something else happened
      console.error('Error:', error.message);
    }
    
    return Promise.reject(error);
  }
);

// API service functions
export const videoService = {
  getVideos: (params) => api.get('/videos', { params }),
  getVideo: (id) => api.get(`/videos/${id}`),
  searchVideos: (query) => api.get(`/videos?search=${query}`),
};

export const creatorService = {
  getCreators: (params) => api.get('/creators', { params }),
  getCreator: (id) => api.get(`/creators/${id}`),
  updateCreator: (id, data) => api.put(`/creators/${id}`, data),
  getRankedCreators: () => api.get('/creators/ranked'),
};

export const analyticsService = {
  getSummary: () => api.get('/analytics/summary'),
  getViralContent: (threshold) => api.get(`/analytics/viral?threshold=${threshold}`),
  getTrends: () => api.get('/analytics/trends'),
};

export const outreachService = {
  getRecommendations: (limit) => api.get(`/outreach/recommendations?limit=${limit}`),
  sendOutreach: (data) => api.post('/outreach/send', data),
  sendBatchOutreach: (data) => api.post('/outreach/batch', data),
  getEffectiveness: () => api.get('/outreach/effectiveness'),
  trackResponse: (data) => api.post('/outreach/track-response', data),
};

export const dashboardService = {
  getSummary: () => api.get('/dashboard/summary'),
  getHealth: () => api.get('/health'),
};

export default api;