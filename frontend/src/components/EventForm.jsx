import { useState } from "react";
import { api } from "../api.js";
import Modal from "./Modal.jsx";

const CATEGORIES = ["concert", "conference", "sports", "theatre"];

// ISO (UTC) -> value for <input type="datetime-local"> in local time
const toLocalInput = (iso) => {
  const d = new Date(iso);
  d.setMinutes(d.getMinutes() - d.getTimezoneOffset());
  return d.toISOString().slice(0, 16);
};

// Defined OUTSIDE the form component so inputs keep focus while typing.
function Field({ label, children }) {
  return (
    <label className="block text-sm font-medium text-slate-600">
      {label}
      <div className="mt-1">{children}</div>
    </label>
  );
}

export default function EventForm({ event, onClose, onSaved, notify }) {
  const editing = !!event;
  const [f, setF] = useState({
    code: event?.code ?? "",
    name: event?.name ?? "",
    venue: event?.venue ?? "",
    category: event?.category ?? "concert",
    starts_at: event ? toLocalInput(event.starts_at) : "",
    price: event?.price ?? "",
    seats_available: event?.seats_available ?? "",
  });
  const [error, setError] = useState("");
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    const body = {
      ...f,
      starts_at: new Date(f.starts_at).toISOString(),
      price: Number(f.price),
      seats_available: Number(f.seats_available),
    };
    try {
      if (editing) await api.updateEvent(event.id, body);
      else await api.createEvent(body);
      notify(editing ? "Event updated" : "Event created");
      onSaved();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <Modal title={editing ? "Edit event" : "Add new event"} onClose={onClose}>
      <form onSubmit={submit} className="grid grid-cols-2 gap-3">
        <Field label="Event code"><input className="input" value={f.code} onChange={set("code")} required /></Field>
        <Field label="Category">
          <select className="input" value={f.category} onChange={set("category")}>
            {CATEGORIES.map((c) => <option key={c}>{c}</option>)}
          </select>
        </Field>
        <div className="col-span-2"><Field label="Name"><input className="input" value={f.name} onChange={set("name")} required /></Field></div>
        <div className="col-span-2"><Field label="Venue"><input className="input" value={f.venue} onChange={set("venue")} required /></Field></div>
        <div className="col-span-2"><Field label="Date & time"><input type="datetime-local" className="input" value={f.starts_at} onChange={set("starts_at")} required /></Field></div>
        <Field label="Ticket price (₹)"><input type="number" min="0" step="0.01" className="input" value={f.price} onChange={set("price")} required /></Field>
        <Field label="Seats available"><input type="number" min="0" step="1" className="input" value={f.seats_available} onChange={set("seats_available")} required /></Field>
        {error && <p className="col-span-2 rounded-lg bg-rose-50 px-3 py-2 text-sm text-rose-700">{error}</p>}
        <div className="col-span-2 flex justify-end gap-2 pt-2">
          <button type="button" className="btn-ghost" onClick={onClose}>Cancel</button>
          <button className="btn-primary">{editing ? "Save changes" : "Create event"}</button>
        </div>
      </form>
    </Modal>
  );
}