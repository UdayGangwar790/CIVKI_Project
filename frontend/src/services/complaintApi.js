import { API_BASE_URL_VALUE } from './detectionApi';
import { apiFetch } from './apiFetch';

export const issueCategories = [
  { id: 'open_damaged_manhole', name: 'Open or damaged manholes', description: 'Uncovered access points and damaged covers.' },
  { id: 'damaged_missing_road_sign', name: 'Damaged or missing road signs', description: 'Missing, broken, or unreadable traffic signs.' },
  { id: 'road_waterlogging', name: 'Road waterlogging', description: 'Standing water that affects access or traffic.' },
  { id: 'garbage_overflow', name: 'Garbage overflow or illegal dumping', description: 'Overflowing bins, roadside waste, and illegal dumping.', subcategories: ['Overflowing dustbin', 'Roadside garbage', 'Illegal dumping'] },
  { id: 'open_blocked_drain', name: 'Open or blocked drains', description: 'Uncovered drains, blockages, and overflows.', subcategories: ['Open drain', 'Blocked channel', 'Damaged drain cover', 'Drainage overflow'] },
];

export class ComplaintApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = 'ComplaintApiError';
    this.status = status;
  }
}

export async function generateComplaintDraft({ detection, subcategory, location, authority, language, imageAttached }) {
  let response;
  try {
    response = await apiFetch(`${API_BASE_URL_VALUE}/api/v1/complaint/draft`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        detection,
        subcategory,
        location,
        authority,
        language,
        image_attached: imageAttached,
      }),
    });
  } catch {
    throw new ComplaintApiError('The complaint draft service could not be reached.', 0);
  }

  const payload = await response.json().catch(() => null);
  if (!response.ok) {
    throw new ComplaintApiError(payload?.detail || 'The complaint draft could not be generated.', response.status);
  }
  if (!payload || typeof payload.draft_text !== 'string' || typeof payload.title !== 'string') {
    throw new ComplaintApiError('The complaint service returned an unexpected response.', response.status);
  }
  return payload;
}
