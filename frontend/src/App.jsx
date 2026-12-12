import { useCallback, useState } from "react";
import AuthPage from "./pages/AuthPage.jsx";
import EventsPage from "./pages/EventsPage.jsx";
import BookingsPage from "./pages/BookingsPage.jsx";

export default function App() {
  const [user, setUser] = useState(() => JSON.parse(localStorage.getItem("user") || "null"));
  const [page, setPage] = useState("events");
  const [toast, setToast] = useState(null);

  const notify = useCallback((message, type = "ok") => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 3500);
  }, []);

  const onAuth = ({ access_token, user }) => {
    localStorage.setItem("token", access_token);
    localStorage.setItem("user", JSON.stringify(user));
    setUser(user);
  };
  const logout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    setUser(null);
    setPage("events");
  };

  if (!user) return (<><AuthPage onAuth={onAuth} /></>);

  const tab = (id, label) => (
    <button
      onClick={() => setPage(id)}
      className={`rounded-lg px-3 py-1.5 text-sm font-medium ${page === id ? "bg-white/20 text-white" : "text-indigo-100 hover:bg-white/10"}`}
    >
      {label}
    </button>
  );

  return (
    <div className="min-h-screen">
      <header className="bg-gradient-to-r from-indigo-700 to-fuchsia-600 shadow">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-3">
          <h1 className="text-xl font-extrabold tracking-tight text-white">🎟️ TicketHub</h1>
          <nav className="flex items-center gap-1">
            {tab("events", "Events")}
            {tab("bookings", "My Bookings")}
          </nav>
          <div className="flex items-center gap-3 text-sm text-white">
            <span className="hidden sm:inline">
              {user.name} {user.role === "admin" && <span className="ml-1 rounded bg-amber-300 px-1.5 py-0.5 text-xs font-bold text-amber-900">ADMIN</span>}
            </span>
            <button onClick={logout} className="rounded-lg bg-white/15 px-3 py-1.5 font-medium hover:bg-white/25">Log out</button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-4 py-6">
        {page === "events" ? <EventsPage user={user} notify={notify} /> : <BookingsPage notify={notify} />}
      </main>

      {toast && (
        <div className={`fixed bottom-5 right-5 z-50 max-w-sm rounded-xl px-4 py-3 text-sm font-medium text-white shadow-lg ${toast.type === "error" ? "bg-rose-600" : "bg-emerald-600"}`}>
          {toast.message}
        </div>
      )}
    </div>
  );
}
