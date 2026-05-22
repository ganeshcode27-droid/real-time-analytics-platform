"use client";

import {
  Activity,
  Bell,
  ChartNoAxesCombined,
  CheckCircle2,
  KeyRound,
  Plus,
  RefreshCcw,
  Trash2,
  Upload,
  type LucideIcon
} from "lucide-react";
import { useMemo, useState } from "react";
import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

type Tab = "Dashboards" | "Ingestion" | "Alerts" | "API Keys";
type EventRow = { name: string; source: string; time: string };
type ApiKey = { id: number; name: string; key: string; status: "Active" | "Revoked" };
type AlertRule = { id: number; name: string; metric: string; status: "Active" | "Triggered" | "Muted" | "Resolved" };

const navItems: Array<[Tab, LucideIcon]> = [
  ["Dashboards", Activity],
  ["Ingestion", Upload],
  ["Alerts", Bell],
  ["API Keys", KeyRound]
];

const initialSeries = [
  { bucket: "00:00", value: 18 },
  { bucket: "04:00", value: 34 },
  { bucket: "08:00", value: 76 },
  { bucket: "12:00", value: 59 },
  { bucket: "16:00", value: 91 },
  { bucket: "20:00", value: 73 }
];

const initialEvents: EventRow[] = [
  { name: "checkout.completed", source: "api", time: "2s ago" },
  { name: "page.viewed", source: "webhook", time: "9s ago" },
  { name: "csv.imported", source: "csv", time: "22s ago" },
  { name: "error.raised", source: "api", time: "1m ago" }
];

export default function Page() {
  const [activeTab, setActiveTab] = useState<Tab>("Dashboards");
  const [refresh, setRefresh] = useState("30s");
  const [series, setSeries] = useState(initialSeries);
  const [events, setEvents] = useState(initialEvents);
  const [eventName, setEventName] = useState("trial.started");
  const [source, setSource] = useState("api");
  const [apiKeys, setApiKeys] = useState<ApiKey[]>([
    { id: 1, name: "Production API", key: "rap_live_8x9k", status: "Active" },
    { id: 2, name: "CSV Imports", key: "rap_csv_4m2p", status: "Active" }
  ]);
  const [alerts, setAlerts] = useState<AlertRule[]>([
    { id: 1, name: "Error rate > 5%", metric: "error.raised", status: "Triggered" },
    { id: 2, name: "Checkout drop", metric: "checkout.completed", status: "Active" },
    { id: 3, name: "CSV import delay", metric: "csv.imported", status: "Muted" }
  ]);

  const activeKeyCount = apiKeys.filter((key) => key.status === "Active").length;
  const triggeredCount = alerts.filter((alert) => alert.status === "Triggered").length;
  const mutedCount = alerts.filter((alert) => alert.status === "Muted").length;
  const eventTotal = useMemo(() => (24891 + events.length - initialEvents.length).toLocaleString(), [events.length]);

  function refreshDashboard() {
    setSeries((current) =>
      current.map((point, index) => ({
        ...point,
        value: Math.max(8, point.value + ((index % 2 === 0 ? 1 : -1) * (5 + index)))
      }))
    );
    setEvents((current) => [{ name: "dashboard.refreshed", source: "client", time: "now" }, ...current].slice(0, 8));
  }

  function ingestEvent() {
    const cleanName = eventName.trim();
    if (!cleanName) return;
    setEvents((current) => [{ name: cleanName, source, time: "now" }, ...current].slice(0, 8));
    setSeries((current) =>
      current.map((point, index) => (index === current.length - 1 ? { ...point, value: point.value + 1 } : point))
    );
    setEventName("");
    setActiveTab("Dashboards");
  }

  function createApiKey() {
    const id = Date.now();
    setApiKeys((current) => [
      { id, name: `Workspace Key ${current.length + 1}`, key: `rap_demo_${String(id).slice(-5)}`, status: "Active" },
      ...current
    ]);
  }

  function revokeApiKey(id: number) {
    setApiKeys((current) => current.map((key) => (key.id === id ? { ...key, status: "Revoked" } : key)));
  }

  function updateAlert(id: number, status: AlertRule["status"]) {
    setAlerts((current) => current.map((alert) => (alert.id === id ? { ...alert, status } : alert)));
  }

  const widgets = [
    { label: "Events Today", value: eventTotal, delta: "+18%" },
    { label: "Active Alerts", value: String(triggeredCount), delta: `${mutedCount} muted` },
    { label: "API Keys", value: String(activeKeyCount), delta: "live" },
    { label: "Reports Sent", value: "128", delta: "weekly" }
  ];

  return (
    <main className="min-h-screen">
      <header className="border-b border-line bg-white">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-6 py-4">
          <div className="flex items-center gap-3">
            <div className="grid h-10 w-10 place-items-center rounded-md bg-accent text-white">
              <ChartNoAxesCombined size={22} />
            </div>
            <div>
              <h1 className="text-xl font-semibold">Analytics Platform</h1>
              <p className="text-sm text-slate-500">Organization workspace</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <select
              aria-label="Refresh interval"
              value={refresh}
              onChange={(event) => setRefresh(event.target.value)}
              className="h-10 rounded-md border border-line bg-white px-3 text-sm"
            >
              <option>30s</option>
              <option>60s</option>
              <option>5m</option>
            </select>
            <button
              onClick={refreshDashboard}
              className="grid h-10 w-10 place-items-center rounded-md border border-line bg-white hover:border-accent hover:text-accent"
              title="Refresh dashboard"
            >
              <RefreshCcw size={18} />
            </button>
          </div>
        </div>
      </header>

      <div className="mx-auto grid max-w-7xl grid-cols-1 gap-6 px-6 py-6 lg:grid-cols-[220px_1fr]">
        <nav className="h-fit border-r border-line pr-4">
          {navItems.map(([label, Icon]) => {
            const selected = activeTab === label;
            return (
              <button
                key={label}
                onClick={() => setActiveTab(label)}
                className={`mb-2 flex h-10 w-full items-center gap-3 rounded-md px-3 text-left text-sm ${
                  selected ? "bg-white font-semibold text-accent shadow-sm" : "hover:bg-white"
                }`}
              >
                <Icon size={18} />
                {label}
              </button>
            );
          })}
        </nav>

        <section className="space-y-6">
          <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
            {widgets.map((widget) => (
              <article key={widget.label} className="rounded-md border border-line bg-white p-4">
                <p className="text-sm text-slate-500">{widget.label}</p>
                <div className="mt-2 flex items-end justify-between gap-3">
                  <strong className="text-2xl">{widget.value}</strong>
                  <span className="text-sm text-accent">{widget.delta}</span>
                </div>
              </article>
            ))}
          </div>

          {activeTab === "Dashboards" && (
            <div className="grid grid-cols-1 gap-6 xl:grid-cols-[1fr_360px]">
              <section className="rounded-md border border-line bg-white p-5">
                <div className="mb-4 flex items-center justify-between">
                  <h2 className="text-base font-semibold">checkout.completed</h2>
                  <span className="rounded-md bg-surface px-2 py-1 text-xs text-slate-600">Auto-refresh {refresh}</span>
                </div>
                <div className="h-80">
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={series}>
                      <CartesianGrid stroke="#d8dee8" strokeDasharray="3 3" />
                      <XAxis dataKey="bucket" />
                      <YAxis />
                      <Tooltip />
                      <Area type="monotone" dataKey="value" stroke="#0f766e" fill="#99f6e4" />
                    </AreaChart>
                  </ResponsiveContainer>
                </div>
              </section>

              <LiveStream events={events} />
            </div>
          )}

          {activeTab === "Ingestion" && (
            <section className="grid grid-cols-1 gap-6 xl:grid-cols-[420px_1fr]">
              <div className="rounded-md border border-line bg-white p-5">
                <h2 className="text-base font-semibold">Send Test Event</h2>
                <label className="mt-5 block text-sm font-medium" htmlFor="event-name">
                  Event name
                </label>
                <input
                  id="event-name"
                  value={eventName}
                  onChange={(event) => setEventName(event.target.value)}
                  className="mt-2 h-10 w-full rounded-md border border-line px-3"
                  placeholder="checkout.completed"
                />
                <label className="mt-4 block text-sm font-medium" htmlFor="event-source">
                  Source
                </label>
                <select
                  id="event-source"
                  value={source}
                  onChange={(event) => setSource(event.target.value)}
                  className="mt-2 h-10 w-full rounded-md border border-line bg-white px-3"
                >
                  <option>api</option>
                  <option>csv</option>
                  <option>webhook</option>
                </select>
                <button
                  onClick={ingestEvent}
                  className="mt-5 flex h-10 w-full items-center justify-center gap-2 rounded-md bg-accent px-4 text-sm font-semibold text-white"
                >
                  <Upload size={17} />
                  Ingest Event
                </button>
              </div>
              <LiveStream events={events} />
            </section>
          )}

          {activeTab === "Alerts" && (
            <section className="rounded-md border border-line bg-white p-5">
              <h2 className="text-base font-semibold">Alert Rules</h2>
              <div className="mt-4 space-y-3">
                {alerts.map((alert) => (
                  <div key={alert.id} className="grid gap-3 rounded-md border border-line p-4 md:grid-cols-[1fr_auto]">
                    <div>
                      <p className="font-medium">{alert.name}</p>
                      <p className="text-sm text-slate-500">{alert.metric}</p>
                    </div>
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="rounded-md bg-surface px-2 py-1 text-xs">{alert.status}</span>
                      <button onClick={() => updateAlert(alert.id, "Muted")} className="h-9 rounded-md border border-line px-3 text-sm">
                        Mute
                      </button>
                      <button onClick={() => updateAlert(alert.id, "Resolved")} className="h-9 rounded-md border border-line px-3 text-sm">
                        Resolve
                      </button>
                      <button onClick={() => updateAlert(alert.id, "Triggered")} className="h-9 rounded-md border border-line px-3 text-sm">
                        Test
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </section>
          )}

          {activeTab === "API Keys" && (
            <section className="rounded-md border border-line bg-white p-5">
              <div className="flex items-center justify-between gap-4">
                <h2 className="text-base font-semibold">API Keys</h2>
                <button onClick={createApiKey} className="flex h-10 items-center gap-2 rounded-md bg-accent px-4 text-sm font-semibold text-white">
                  <Plus size={17} />
                  Create Key
                </button>
              </div>
              <div className="mt-4 space-y-3">
                {apiKeys.map((key) => (
                  <div key={key.id} className="grid gap-3 rounded-md border border-line p-4 md:grid-cols-[1fr_auto]">
                    <div>
                      <p className="font-medium">{key.name}</p>
                      <p className="text-sm text-slate-500">{key.key}</p>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="flex items-center gap-1 rounded-md bg-surface px-2 py-1 text-xs">
                        <CheckCircle2 size={14} />
                        {key.status}
                      </span>
                      <button
                        onClick={() => revokeApiKey(key.id)}
                        disabled={key.status === "Revoked"}
                        className="grid h-9 w-9 place-items-center rounded-md border border-line disabled:cursor-not-allowed disabled:opacity-40"
                        title="Revoke API key"
                      >
                        <Trash2 size={16} />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </section>
          )}
        </section>
      </div>
    </main>
  );
}

function LiveStream({ events }: { events: EventRow[] }) {
  return (
    <aside className="rounded-md border border-line bg-white p-5">
      <h2 className="text-base font-semibold">Live Event Stream</h2>
      <div className="mt-4 space-y-3">
        {events.map((event, index) => (
          <div key={`${event.name}-${event.time}-${index}`} className="grid grid-cols-[1fr_auto] gap-3 border-b border-line pb-3 last:border-0">
            <div>
              <p className="text-sm font-medium">{event.name}</p>
              <p className="text-xs text-slate-500">{event.source}</p>
            </div>
            <span className="text-xs text-slate-500">{event.time}</span>
          </div>
        ))}
      </div>
    </aside>
  );
}
