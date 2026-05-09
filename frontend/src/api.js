export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Request failed with ${response.status}`);
  }

  return response.json();
}

export function getSummary() {
  return request("/api/dashboard/summary");
}

export function getEvents(limit = 50) {
  return request(`/api/events?limit=${limit}`);
}

export function getAlerts(params = {}) {
  const query = new URLSearchParams();
  if (params.limit) query.set("limit", params.limit);
  if (params.severity && params.severity !== "all") query.set("severity", params.severity);
  if (params.status) query.set("status", params.status);
  const suffix = query.toString() ? `?${query.toString()}` : "";
  return request(`/api/alerts${suffix}`);
}

export function createEvent(event) {
  return request("/api/events", {
    method: "POST",
    body: JSON.stringify(event),
  });
}
