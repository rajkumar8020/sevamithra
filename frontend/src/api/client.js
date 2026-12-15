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

export async function postChat({
  sessionId,
  message,
  language,
  interactiveInterrupt = false,
  resumeProfile = null,
}) {
  const response = await apiClient.post('/api/chat', {
    session_id: sessionId,
    message,
    language,
    interactive_interrupt: interactiveInterrupt,
    resume_profile: resumeProfile,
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

export async function fetchProfile(sessionId) {
  const response = await apiClient.get(`/api/profile/${sessionId}`);
  return response.data;
}

export async function saveProfile(sessionId, profilePayload) {
  const response = await apiClient.put(`/api/profile/${sessionId}`, profilePayload);
  return response.data;
}

export async function deleteProfile(sessionId) {
  const response = await apiClient.delete(`/api/profile/${sessionId}`);
  return response.data;
}

export async function checkSchemeEligibility(schemeId, { sessionId, profile = {} }) {
  const response = await apiClient.post(`/api/schemes/${schemeId}/eligibility`, {
    session_id: sessionId,
    profile,
  });
  return response.data;
}

export async function fetchMultiChecklist({ schemeIds, sessionId }) {
  const params = {};
  if (schemeIds && schemeIds.length > 0) {
    params.scheme_ids = schemeIds.join(',');
  }
  if (sessionId) {
    params.session_id = sessionId;
  }
  const response = await apiClient.get('/api/checklist', { params });
  return response.data;
}
