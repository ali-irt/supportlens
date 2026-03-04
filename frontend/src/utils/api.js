const BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export async function fetchTraces(category = null) {
  const url = category ? `${BASE}/traces?category=${encodeURIComponent(category)}` : `${BASE}/traces`;
  const res = await fetch(url);
  if (!res.ok) throw new Error('Failed to fetch traces');
  return res.json();
}

export async function fetchAnalytics() {
  const res = await fetch(`${BASE}/analytics`);
  if (!res.ok) throw new Error('Failed to fetch analytics');
  return res.json();
}

export async function sendChat(message) {
  const res = await fetch(`${BASE}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ message }),
  });
  if (!res.ok) throw new Error('Chat request failed');
  return res.json();
}

export async function createTrace(traceData) {
  const res = await fetch(`${BASE}/traces`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(traceData),
  });
  if (!res.ok) throw new Error('Failed to create trace');
  return res.json();
}
