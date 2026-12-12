// Thin fetch wrapper: attaches the JWT and turns API errors into Error(message).
const BASE = import.meta.env.VITE_API_URL || "";

export const getToken = () => localStorage.getItem("token");

async function request(path, { method = "GET", body } = {}) {
  const token = getToken();
  const res = await fetch(BASE + path, {
    method,
    headers: { "Content-Type": "application/json", ...(token ? { Authorization: `Bearer ${token}` } : {}) },
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });
  const data = res.status === 204 ? null : await res.json().catch(() => null);
  if (!res.ok) {
    const d = data?.detail;
    throw new Error(typeof d === "string" ? d : Array.isArray(d) ? d.map((e) => e.msg).join(", ") : "Request failed");
  }
  return data;
}

export const api = {
  register: (b) => request("/api/auth/register", { method: "POST", body: b }),
  login: (b) => request("/api/auth/login", { method: "POST", body: b }),
  events: () => request("/api/events"),
  search: (qs) => request(`/api/events/search?${qs}`),
  createEvent: (b) => request("/api/events", { method: "POST", body: b }),
  updateEvent: (id, b) => request(`/api/events/${id}`, { method: "PUT", body: b }),
  deleteEvent: (id) => request(`/api/events/${id}`, { method: "DELETE" }),
  addSeats: (id, seats) => request(`/api/events/${id}/add-seats`, { method: "POST", body: { seats } }),
  book: (id, tickets) => request(`/api/events/${id}/book`, { method: "POST", body: { tickets } }),
  myBookings: () => request("/api/bookings/me"),
  cancel: (id) => request(`/api/bookings/${id}/cancel`, { method: "POST" }),
};

export const fmtDate = (iso) =>
  new Date(iso).toLocaleString([], { dateStyle: "medium", timeStyle: "short" });
export const hasStarted = (iso) => new Date(iso) <= new Date();
