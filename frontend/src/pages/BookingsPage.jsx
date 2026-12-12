import { useCallback, useEffect, useState } from "react";
import { api, fmtDate } from "../api.js";

const money = (n) => `₹${Number(n).toLocaleString("en-IN")}`;

export default function BookingsPage({ notify }) {
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    try { setBookings(await api.myBookings()); }
    catch (e) { notify(e.message, "error"); }
    finally { setLoading(false); }
  }, [notify]);
  useEffect(() => { load(); }, [load]);

  const cancel = async (b) => {
    if (!window.confirm(`Cancel your booking for ${b.event.name}?`)) return;
    try { await api.cancel(b.id); notify("Booking cancelled"); load(); }
    catch (e) { notify(e.message, "error"); }
  };

  if (loading) return <p className="py-10 text-center text-slate-500">Loading bookings…</p>;

  return (
    <div>
      <h2 className="mb-5 text-2xl font-extrabold text-slate-800">My bookings</h2>
      {bookings.length === 0 ? (
        <p className="rounded-2xl bg-white py-12 text-center text-slate-500 shadow-sm">You have no bookings yet.</p>
      ) : (
        <div className="space-y-4">
          {bookings.map((b) => (
            <div key={b.id} className="flex flex-wrap items-center justify-between gap-4 rounded-2xl bg-white p-5 shadow-sm ring-1 ring-slate-100">
              <div>
                <h3 className="text-lg font-bold text-slate-800">{b.event.name}</h3>
                <p className="text-sm text-slate-500">📍 {b.event.venue} · 🗓️ {fmtDate(b.event.starts_at)}</p>
                <p className="mt-1 text-sm text-slate-600">{b.tickets} ticket(s) · <b>{money(b.total_price)}</b> · booked {fmtDate(b.booked_at)}</p>
              </div>
              <div className="flex items-center gap-3">
                <span className={`rounded-full px-3 py-1 text-xs font-semibold capitalize ${b.status === "confirmed" ? "bg-emerald-100 text-emerald-700" : "bg-slate-200 text-slate-600"}`}>{b.status}</span>
                {b.can_cancel && <button className="btn-danger" onClick={() => cancel(b)}>Cancel</button>}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
