import { API_BASE_URL_VALUE } from './detectionApi';
import { apiFetch } from './apiFetch';

export class ComplaintCaseApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = 'ComplaintCaseApiError';
    this.status = status;
  }
}

async function requestJson(url, options = {}, _token = null) {
  const authToken = null;
  const headers = { ...(options.headers || {}) };
  if (authToken) {
    headers.Authorization = `Bearer ${authToken}`;
  }

  let response;
  try {
    response = await apiFetch(url, { ...options, headers });
  } catch {
    throw new ComplaintCaseApiError('The CVKI case service could not be reached.', 0);
  }
  const payload = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = payload?.detail;
    const message = Array.isArray(detail) ? detail.map((item) => item.msg).join(' ') : detail;
    throw new ComplaintCaseApiError(message || 'The CVKI case request failed.', response.status);
  }
  return payload;
}

export function createCvkiCase(payload, token = null) {
  return requestJson(
    `${API_BASE_URL_VALUE}/api/v1/complaint/cases`,
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    },
    token,
  );
}

export function getCvkiCase(referenceId, token = null) {
  return requestJson(
    `${API_BASE_URL_VALUE}/api/v1/complaint/cases/${encodeURIComponent(referenceId)}`,
    {},
    token,
  );
}

export function createCvkiCaseWithPhoto(payload, photo) {
  const form = new FormData();
  form.append('report', JSON.stringify(payload));
  form.append('photo', photo);
  return requestJson(`${API_BASE_URL_VALUE}/api/v1/complaint/cases/with-photo`, { method: 'POST', body: form });
}

export function getCasePhotoUrl(referenceId) {
  return `${API_BASE_URL_VALUE}/api/v1/complaint/cases/${encodeURIComponent(referenceId)}/photo`;
}

export function getMyReportMap(filters) {
  const params = new URLSearchParams(Object.entries(filters).filter(([, value]) => value != null));
  return requestJson(`${API_BASE_URL_VALUE}/api/v1/complaint/cases/map?${params}`);
}

export function getCvkiCaseStatus(referenceId, token = null) {
  return requestJson(
    `${API_BASE_URL_VALUE}/api/v1/complaint/cases/${encodeURIComponent(referenceId)}/status`,
    {},
    token,
  );
}

export function getMyCvkiCases(page = 1, limit = 10, token = null) {
  return requestJson(
    `${API_BASE_URL_VALUE}/api/v1/complaint/cases/my?page=${page}&limit=${limit}`,
    {},
    token,
  );
}

export function getSubmissionReadiness(referenceId, token = null) {
  return requestJson(
    `${API_BASE_URL_VALUE}/api/v1/complaint/cases/${encodeURIComponent(referenceId)}/submission-readiness`,
    {},
    token,
  );
}

export function prepareGovernmentSubmission(referenceId, token = null) {
  return requestJson(
    `${API_BASE_URL_VALUE}/api/v1/complaint/cases/${encodeURIComponent(referenceId)}/prepare-submission`,
    {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
    },
    token,
  );
}

export function downloadGovernmentSubmissionPackage(referenceId, packageData) {
  const blob = new Blob([JSON.stringify(packageData, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = `${referenceId}-government-complaint.json`;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  URL.revokeObjectURL(url);
}
