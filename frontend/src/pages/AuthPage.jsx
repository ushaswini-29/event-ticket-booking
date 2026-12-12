import { useState } from "react";
import { api } from "../api.js";

export default function AuthPage({ onAuth }) {
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      const res = mode === "login"
        ? await api.login({ email: form.email, password: form.password })
        : await api.register(form);
      onAuth(res);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-indigo-700 via-purple-600 to-fuchsia-500 p-4">
      <form onSubmit={submit} className="w-full max-w-md space-y-4 rounded-2xl bg-white p-8 shadow-2xl">
        <div className="text-center">
          <div className="text-4xl">🎟️</div>
          <h1 className="text-2xl font-extrabold text-slate-800">TicketHub</h1>
          <p className="text-sm text-slate-500">{mode === "login" ? "Welcome back! Log in to book events." : "Create your account"}</p>
        </div>
        {mode === "register" && <input className="input" placeholder="Full name" value={form.name} onChange={set("name")} required />}
        <input className="input" type="email" placeholder="Email" value={form.email} onChange={set("email")} required />
        <input className="input" type="password" placeholder="Password (min 6 characters)" value={form.password} onChange={set("password")} required minLength={6} />
        {error && <p className="rounded-lg bg-rose-50 px-3 py-2 text-sm text-rose-700">{error}</p>}
        <button className="btn-primary w-full" disabled={busy}>{busy ? "Please wait…" : mode === "login" ? "Log in" : "Register"}</button>
        <p className="text-center text-sm text-slate-500">
          {mode === "login" ? "New here?" : "Already registered?"}{" "}
          <button type="button" className="font-semibold text-indigo-600" onClick={() => { setMode(mode === "login" ? "register" : "login"); setError(""); }}>
            {mode === "login" ? "Create an account" : "Log in"}
          </button>
        </p>
      </form>
    </div>
  );
}
