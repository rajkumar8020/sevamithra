import axios from 'axios';

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
});

export async function fetchHealth() {
  const response = await apiClient.get('/health');
  return response.data;
}

export async function postChat({ sessionId, message, language }) {
  const response = await apiClient.post('/api/chat', {
    session_id: sessionId,
    message,
    language,
  });
  return response.data;
}

export async function fetchSchemes(category) {
  const params = category ? { category } : undefined;
  const response = await apiClient.get('/api/schemes', { params });
  return response.data;
}

export async function fetchSchemeById(schemeId) {
  const response = await apiClient.get(`/api/schemes/${schemeId}`);
  return response.data;
}
