export function getOrCreateSessionId() {
  const existing = window.sessionStorage.getItem('sevamitra_session_id');
  if (existing) return existing;
  const created = `citizen-${Date.now()}`;
  window.sessionStorage.setItem('sevamitra_session_id', created);
  return created;
}
