/** Server config and a small typed API client for the ResQMesh dashboard. */

export interface Incident {
  id: string;
  message_id: string;
  message: string;
  sender_id: string;
  priority: 'CRITICAL' | 'URGENT' | 'ROUTINE';
  confidence: number;
  keywords: string[];
  status: string;
  route: string[];
  hop_count: number;
  simulated: boolean;
  location: string;
  created_at: string;
  received_at: string;
}

export interface Analytics {
  total: number;
  by_priority: Record<'CRITICAL' | 'URGENT' | 'ROUTINE', number>;
  received: number;
  classified: number;
  simulated: number;
}

// Default to the page's own origin so it works from another device on the LAN.
// VITE_API_URL overrides it (e.g. when the dashboard is served by Vite on :5173).
function resolveApiBase(): string {
  const configured = import.meta.env.VITE_API_URL?.trim();
  if (configured) return configured.replace(/\/$/, '');
  // If served by Vite (5173), the API lives on :8000 of the same host.
  if (window.location.port === '5173') {
    return `${window.location.protocol}//${window.location.hostname}:8000`;
  }
  return window.location.origin;
}

export const API_BASE = resolveApiBase();
export const API_KEY = import.meta.env.VITE_API_KEY?.trim() || 'demo-key';

export function wsUrl(): string {
  const sanitizedKey = encodeURIComponent(API_KEY);
  return `${API_BASE.replace(/^http/, 'ws')}/ws/live?api_key=${sanitizedKey}`;
}

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

export async function fetchMessages(signal?: AbortSignal): Promise<Incident[]> {
  const res = await fetch(`${API_BASE}/api/messages`, {
    headers: { 'X-API-Key': API_KEY },
    signal,
  });
  if (!res.ok) throw new ApiError(res.status, await describeError(res));
  return res.json();
}

export async function fetchAnalytics(signal?: AbortSignal): Promise<Analytics> {
  const res = await fetch(`${API_BASE}/api/analytics`, {
    headers: { 'X-API-Key': API_KEY },
    signal,
  });
  if (!res.ok) throw new ApiError(res.status, await describeError(res));
  return res.json();
}

export async function describeError(res: Response): Promise<string> {
  if (res.status === 401) return 'Unauthorized: check VITE_API_KEY matches the server.';
  try {
    const body = await res.json();
    if (typeof body?.detail === 'string') return body.detail;
    if (Array.isArray(body?.detail)) return 'Invalid request (validation error).';
  } catch {
    /* ignore */
  }
  return `Server error (${res.status})`;
}
