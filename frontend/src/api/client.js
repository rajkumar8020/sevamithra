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

export async function downloadMultiChecklistPdf({ schemeIds, sessionId, language, checkedDocs }) {
  const params = { format: 'pdf' };
  if (schemeIds && schemeIds.length > 0) {
    params.scheme_ids = schemeIds.join(',');
  }
  if (sessionId) {
    params.session_id = sessionId;
  }
  if (language) {
    params.language = language;
  }
  if (checkedDocs && checkedDocs.length > 0) {
    params.checked = checkedDocs.join('||');
  }
  const response = await apiClient.get('/api/checklist', {
    params,
    responseType: 'blob',
  });
  return response.data;
}

export async function createActionPlan({ sessionId, schemeIds, language, need }) {
  const response = await apiClient.post('/api/plans', {
    session_id: sessionId,
    scheme_ids: schemeIds,
    language,
    need,
  });
  return response.data;
}

export function getActionPlanPdfUrl(planId) {
  return `${API_BASE_URL}/api/plans/${planId}/pdf`;
}

export function getChecklistPdfUrl({ schemeIds, language, checkedDocs, inline = false }) {
  const params = new URLSearchParams();
  if (schemeIds && schemeIds.length > 0) {
    params.set('scheme_ids', schemeIds.join(','));
  }
  params.set('format', 'pdf');
  params.set('language', language || 'en');
  if (checkedDocs && checkedDocs.length > 0) {
    params.set('checked', checkedDocs.join('||'));
  }
  if (inline) {
    params.set('inline', 'true');
  }
  return `${API_BASE_URL}/api/checklist?${params.toString()}`;
}

export async function sendChecklistSms({ mobile, schemeIds, language, checkedDocs }) {
  const response = await apiClient.post('/api/sms/checklist', {
    mobile,
    scheme_ids: schemeIds,
    language: language || 'en',
    checked: checkedDocs || [],
  });
  return response.data;
}

export async function sendPlanSms({ mobile, planId, language }) {
  const response = await apiClient.post('/api/sms/plan', {
    mobile,
    plan_id: planId,
    language: language || 'en',
  });
  return response.data;
}

export async function askHelpAssistant({ message, language }) {
  const response = await apiClient.post('/api/assistant', {
    message,
    language: language || 'en',
  });
  return response.data;
}

export async function submitFeedback(payload) {
  const response = await apiClient.post('/api/feedback', payload);
  return response.data;
}

export async function adminLogin(username, password) {
  const response = await apiClient.post('/api/admin/login', {
    username,
    password,
  });
  return response.data;
}

export async function adminSetupStatus() {
  const response = await apiClient.get('/api/admin/setup-status');
  return response.data;
}

export async function adminSetup(payload) {
  const response = await apiClient.post('/api/admin/setup', payload);
  return response.data;
}

export async function adminForgotPassword(email) {
  const response = await apiClient.post('/api/admin/password/forgot', { email });
  return response.data;
}

export async function adminResetPassword(token, newPassword) {
  const response = await apiClient.post('/api/admin/password/reset', {
    token,
    new_password: newPassword,
  });
  return response.data;
}

function authHeader(token) {
  return { Authorization: `Bearer ${token}` };
}

export async function adminListSchemes(token) {
  const response = await apiClient.get('/api/admin/schemes', {
    headers: authHeader(token),
  });
  return response.data;
}

export async function adminSaveScheme(token, scheme, isNew) {
  if (isNew) {
    const response = await apiClient.post('/api/admin/schemes', scheme, {
      headers: authHeader(token),
    });
    return response.data;
  }
  const response = await apiClient.put(`/api/admin/schemes/${scheme.id}`, scheme, {
    headers: authHeader(token),
  });
  return response.data;
}

export async function adminDeleteScheme(token, schemeId) {
  const response = await apiClient.delete(`/api/admin/schemes/${schemeId}`, {
    headers: authHeader(token),
  });
  return response.data;
}

export async function adminListPermissions(token) {
  const response = await apiClient.get('/api/admin/permissions', {
    headers: authHeader(token),
  });
  return response.data;
}

export async function adminCreatePermission(token, record) {
  const response = await apiClient.post('/api/admin/permissions', record, {
    headers: authHeader(token),
  });
  return response.data;
}

export async function adminDeletePermission(token, permissionId) {
  const response = await apiClient.delete(`/api/admin/permissions/${permissionId}`, {
    headers: authHeader(token),
  });
  return response.data;
}

export async function adminListFeedback(token) {
  const response = await apiClient.get('/api/admin/feedback', {
    headers: authHeader(token),
  });
  return response.data;
}

export async function adminUpdateFeedback(token, feedbackId, payload) {
  const response = await apiClient.patch(`/api/admin/feedback/${feedbackId}`, payload, {
    headers: authHeader(token),
  });
  return response.data;
}

export async function adminGetAccount(token) {
  const response = await apiClient.get('/api/admin/account', {
    headers: authHeader(token),
  });
  return response.data;
}

export async function adminUpdateAccountEmail(token, payload) {
  const response = await apiClient.post('/api/admin/account/email', payload, {
    headers: authHeader(token),
  });
  return response.data;
}
