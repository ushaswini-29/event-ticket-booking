import { useCallback, useEffect, useState } from "react";
import { api, fmtDate, hasStarted } from "../api.js";
import Modal from "../components/Modal.jsx";
import EventForm from "../components/EventForm.jsx";

const EMPTY = { q: "", venue: "", category: "", date_from: "", date_to: "", min_price: "", max_price: "" };
const BADGE = {
  concert: "bg-pink-100 text-pink-700",
  conference: "bg-sky-100 text-sky-700",
  sports: "bg-emerald-100 text-emerald-700",
  theatre: "bg-amber-100 text-amber-700",
};
const money = (n) => `₹${Number(n).toLocaleString("en-IN")}`;

function buildQuery(f) {
  const p = new URLSearchParams();
  Object.entries(f).forEach(([k, v]) => {
    if (v === "") return;
    if (k === "date_from") p.set(k, new Date(`${v}T00:00:00`).toISOString());
    else if (k === "date_to") p.set(k, new Date(`${v}T23:59:59`).toISOString());
    else p.set(k, v);
  });
  return p.toString();
}

export default function EventsPage({ user, notify }) {
  const isAdmin = user.role === "admin";
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState(EMPTY);
  const [booking, setBooking] = useState(null);
  const [editing, setEditing] = useState(null); // null | "new" | event
  const [seatsFor, setSeatsFor] = useState(null);

  const load = useCallback(async (f) => {
    setLoading(true);
    try {
      const qs = buildQuery(f);
      setEvents(qs ? await api.search(qs) : await api.events());
    } catch (e) {
      notify(e.message, "error");
    } finally {
      setLoading(false);
    }
  }, [notify]);

  useEffect(() => { load(EMPTY); }, [load]);

  const set = (k) => (e) => setFilters({ ...filters, [k]: e.target.value });
  const reload = () => load(filters);

  const remove = async (ev) => {
    if (!window.confirm(`Delete "${ev.name}"? Its bookings will be removed too.`)) return;
    try { await api.deleteEvent(ev.id); notify("Event deleted"); reload(); } catch (e) { notify(e.message, "error"); }
  };

  return (
    <div>
      <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-2xl font-extrabold text-slate-800">Upcoming events</h2>
          <p className="text-sm text-slate-500">Find something amazing and grab your tickets.</p>
        </div>
        {isAdmin && <button className="btn-primary" onClick={() => setEditing("new")}>+ Add event</button>}
      </div>

      <form onSubmit={(e) => { e.preventDefault(); load(filters); }} className="mb-6 grid grid-cols-2 gap-3 rounded-2xl bg-white p-4 shadow-sm md:grid-cols-4">
        <input className="input" placeholder="Search by name" value={filters.q} onChange={set("q")} />
        <input className="input" placeholder="Venue" value={filters.venue} onChange={set("venue")} />
        <select className="input" value={filters.category} onChange={set("category")}>
          <option value="">All categories</option>
          {["concert", "conference", "sports", "theatre"].map((c) => <option key={c}>{c}</option>)}
        </select>
        <div className="flex gap-2">
          <input className="input" type="number" min="0" placeholder="Min ₹" value={filters.min_price} onChange={set("min_price")} />
          <input className="input" type="number" min="0" placeholder="Max ₹" value={filters.max_price} onChange={set("max_price")} />
        </div>
        <label className="text-xs text-slate-500">From<input className="input mt-1" type="date" value={filters.date_from} onChange={set("date_from")} /></label>
        <label className="text-xs text-slate-500">To<input className="input mt-1" type="date" value={filters.date_to} onChange={set("date_to")} /></label>
        <div className="col-span-2 flex items-end justify-end gap-2">
          <button type="button" className="btn-ghost" onClick={() => { setFilters(EMPTY); load(EMPTY); }}>Reset</button>
          <button className="btn-primary">Search</button>
        </div>
      </form>

      {loading ? (
        <p className="py-10 text-center text-slate-500">Loading events…</p>
      ) : events.length === 0 ? (
        <p className="rounded-2xl bg-white py-12 text-center text-slate-500 shadow-sm">No events found. Try different filters.</p>
      ) : (
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {events.map((ev) => {
            const soldOut = ev.seats_available === 0;
            const started = hasStarted(ev.starts_at);
            return (
              <div key={ev.id} className="flex flex-col rounded-2xl bg-white p-5 shadow-sm ring-1 ring-slate-100 transition hover:shadow-md">
                <div className="mb-2 flex items-center justify-between">
                  <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize ${BADGE[ev.category] || "bg-slate-100 text-slate-700"}`}>{ev.category}</span>
                  <span className="text-xs text-slate-400">#{ev.code}</span>
                </div>
                <h3 className="text-lg font-bold text-slate-800">{ev.name}</h3>
                <p className="text-sm text-slate-500">📍 {ev.venue}</p>
                <p className="text-sm text-slate-500">🗓️ {fmtDate(ev.starts_at)}</p>
                <div className="mt-3 flex items-end justify-between">
                  <span className="text-xl font-extrabold text-indigo-600">{money(ev.price)}</span>
                  <span className={`text-sm font-medium ${soldOut ? "text-rose-600" : ev.seats_available < 10 ? "text-amber-600" : "text-slate-500"}`}>
                    {soldOut ? "Sold out" : `${ev.seats_available} seats left`}
                  </span>
                </div>
                <button className="btn-primary mt-4" disabled={soldOut || started} onClick={() => setBooking(ev)}>
                  {started ? "Event started" : soldOut ? "Sold out" : "Book"}
                </button>
                {isAdmin && (
                  <div className="mt-2 flex gap-2 text-xs">
                    <button className="btn-ghost flex-1 !px-2 !py-1.5" onClick={() => setEditing(ev)}>Edit</button>
                    <button className="btn-ghost flex-1 !px-2 !py-1.5" onClick={() => setSeatsFor(ev)}>+ Seats</button>
                    <button className="btn-danger flex-1 !px-2 !py-1.5" onClick={() => remove(ev)}>Delete</button>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}

      {booking && <BookModal event={booking} onClose={() => setBooking(null)} onDone={() => { setBooking(null); reload(); }} notify={notify} />}
      {seatsFor && <SeatsModal event={seatsFor} onClose={() => setSeatsFor(null)} onDone={() => { setSeatsFor(null); reload(); }} notify={notify} />}
      {editing && <EventForm event={editing === "new" ? null : editing} onClose={() => setEditing(null)} onSaved={() => { setEditing(null); reload(); }} notify={notify} />}
    </div>
  );
}

function BookModal({ event, onClose, onDone, notify }) {
  const [tickets, setTickets] = useState(1);
  const [error, setError] = useState("");
  const submit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      await api.book(event.id, Number(tickets));
      notify(`Booked ${tickets} ticket(s) for ${event.name}! 🎉`);
      onDone();
    } catch (err) { setError(err.message); }
  };
  return (
    <Modal title={`Book: ${event.name}`} onClose={onClose}>
      <form onSubmit={submit} className="space-y-4">
        <p className="text-sm text-slate-500">{event.venue} · {fmtDate(event.starts_at)} · {event.seats_available} seats left</p>
        <label className="block text-sm font-medium text-slate-600">Number of tickets
          <input className="input mt-1" type="number" min="1" max={event.seats_available} step="1" value={tickets} onChange={(e) => setTickets(e.target.value)} required />
        </label>
        <p className="text-lg font-bold text-slate-800">Total: {money(event.price * (Number(tickets) || 0))}</p>
        {error && <p className="rounded-lg bg-rose-50 px-3 py-2 text-sm text-rose-700">{error}</p>}
        <div className="flex justify-end gap-2">
          <button type="button" className="btn-ghost" onClick={onClose}>Cancel</button>
          <button className="btn-primary">Confirm booking</button>
        </div>
      </form>
    </Modal>
  );
}

function SeatsModal({ event, onClose, onDone, notify }) {
  const [seats, setSeats] = useState(10);
  const [error, setError] = useState("");
  const submit = async (e) => {
    e.preventDefault();
    try { await api.addSeats(event.id, Number(seats)); notify(`Added ${seats} seats`); onDone(); }
    catch (err) { setError(err.message); }
  };
  return (
    <Modal title={`Add seats: ${event.name}`} onClose={onClose}>
      <form onSubmit={submit} className="space-y-4">
        <input className="input" type="number" min="1" step="1" value={seats} onChange={(e) => setSeats(e.target.value)} required />
        {error && <p className="rounded-lg bg-rose-50 px-3 py-2 text-sm text-rose-700">{error}</p>}
        <div className="flex justify-end gap-2">
          <button type="button" className="btn-ghost" onClick={onClose}>Cancel</button>
          <button className="btn-primary">Add seats</button>
        </div>
      </form>
    </Modal>
  );
}
