import { useEffect, useMemo, useState } from "react";
import {
  Activity,
  AlertTriangle,
  Bell,
  Filter,
  Gauge,
  RadioTower,
  RefreshCw,
  Server,
  ShieldCheck,
  Zap,
} from "lucide-react";

import { API_BASE_URL, createEvent, getAlerts, getEvents, getSummary } from "./api";

const severities = ["all", "low", "medium", "high", "critical"];

const sampleEvents = [
  {
    source: "gateway",
    event_type: "latency",
    service: "edge-api",
    environment: "production",
    message: "p95 latency exceeded threshold",
    payload: { latency_ms: 1840, region: "us-east-1" },
  },
  {
    source: "payments-worker",
    event_type: "queue_lag",
    service: "payments",
    environment: "production",
    message: "payment settlement queue lag is increasing",
    payload: { queue_lag: 12800, partition: 4 },
  },
  {
    source: "orders-api",
    event_type: "request",
    service: "orders",
    environment: "production",
    message: "normal request batch completed",
    payload: { latency_ms: 220, requests: 1200 },
  },
  {
    source: "auth-api",
    event_type: "error_rate",
    service: "identity",
    environment: "production",
    message: "failed healthcheck and elevated error rate",
    payload: { error_rate: 0.24, failed_requests: 620 },
  },
];

function classNames(...values) {
  return values.filter(Boolean).join(" ");
}

function severityClass(severity) {
  return `severity-${severity || "low"}`;
}

function formatTime(value) {
  if (!value) return "";
  return new Intl.DateTimeFormat(undefined, {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  }).format(new Date(value));
}

function metricFallback(value) {
  return typeof value === "number" ? value.toLocaleString() : "0";
}

export default function App() {
  const [summary, setSummary] = useState(null);
  const [events, setEvents] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [severity, setSeverity] = useState("all");
  const [connected, setConnected] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [posting, setPosting] = useState(false);

  const filteredEvents = useMemo(() => {
    if (severity === "all") return events;
    return events.filter((event) => event.severity === severity);
  }, [events, severity]);

  const filteredAlerts = useMemo(() => {
    if (severity === "all") return alerts;
    return alerts.filter((alert) => alert.severity === severity);
  }, [alerts, severity]);

  async function refresh() {
    try {
      setError("");
      const [summaryResult, eventsResult, alertsResult] = await Promise.all([
        getSummary(),
        getEvents(50),
        getAlerts({ limit: 50, status: "open" }),
      ]);
      setSummary(summaryResult);
      setEvents(eventsResult);
      setAlerts(alertsResult);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function simulateEvent() {
    setPosting(true);
    try {
      const event = sampleEvents[Math.floor(Math.random() * sampleEvents.length)];
      await createEvent(event);
      await refresh();
    } catch (err) {
      setError(err.message);
    } finally {
      setPosting(false);
    }
  }

  useEffect(() => {
    refresh();
    const poll = window.setInterval(refresh, 10000);
    return () => window.clearInterval(poll);
  }, []);

  useEffect(() => {
    const source = new EventSource(`${API_BASE_URL}/api/stream`);

    source.onopen = () => setConnected(true);
    source.onerror = () => setConnected(false);
    source.onmessage = (message) => {
      const envelope = JSON.parse(message.data);
      if (envelope.type === "event") {
        setEvents((current) => [envelope.payload, ...current].slice(0, 50));
      }
      if (envelope.type === "alert") {
        setAlerts((current) => [envelope.payload, ...current].slice(0, 50));
      }
      getSummary().then(setSummary).catch(() => {});
    };

    return () => source.close();
  }, []);

  const totalEvents = summary?.total_events ?? 0;
  const activeAlerts = summary?.active_alerts ?? 0;
  const eventsLastHour = summary?.events_last_hour ?? 0;
  const alertsLastHour = summary?.alerts_last_hour ?? 0;

  return (
    <main className="min-h-screen bg-[#0b1014] text-slate-100">
      <div className="border-b border-white/10 bg-[#111820]">
        <div className="mx-auto flex max-w-7xl flex-col gap-4 px-4 py-5 sm:px-6 lg:px-8">
          <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
            <div className="flex items-center gap-3">
              <div className="grid h-11 w-11 place-items-center rounded-md border border-cyan-300/30 bg-cyan-300/10">
                <ShieldCheck className="h-6 w-6 text-cyan-200" aria-hidden="true" />
              </div>
              <div>
                <h1 className="text-2xl font-semibold tracking-normal text-white">Operation SENTINEL</h1>
                <p className="text-sm text-slate-400">AI operations and monitoring platform</p>
              </div>
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <span
                className={classNames(
                  "inline-flex items-center gap-2 rounded-md border px-3 py-2 text-sm",
                  connected
                    ? "border-emerald-400/30 bg-emerald-400/10 text-emerald-100"
                    : "border-slate-600 bg-slate-800 text-slate-300",
                )}
              >
                <RadioTower className="h-4 w-4" aria-hidden="true" />
                {connected ? "Live stream" : "Polling fallback"}
              </span>
              <button
                type="button"
                onClick={refresh}
                className="inline-flex items-center gap-2 rounded-md border border-white/10 bg-white/5 px-3 py-2 text-sm text-slate-100 transition hover:bg-white/10"
                aria-label="Refresh dashboard"
              >
                <RefreshCw className="h-4 w-4" aria-hidden="true" />
                Refresh
              </button>
              <button
                type="button"
                onClick={simulateEvent}
                disabled={posting}
                className="inline-flex items-center gap-2 rounded-md border border-cyan-300/30 bg-cyan-300/15 px-3 py-2 text-sm text-cyan-100 transition hover:bg-cyan-300/20 disabled:cursor-not-allowed disabled:opacity-60"
              >
                <Zap className="h-4 w-4" aria-hidden="true" />
                {posting ? "Sending" : "Simulate"}
              </button>
            </div>
          </div>

          {error ? (
            <div className="rounded-md border border-rose-400/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-100">
              {error}
            </div>
          ) : null}
        </div>
      </div>

      <div className="mx-auto grid max-w-7xl gap-5 px-4 py-6 sm:px-6 lg:px-8">
        <section className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <Metric icon={Activity} label="Total events" value={metricFallback(totalEvents)} />
          <Metric icon={Bell} label="Active alerts" value={metricFallback(activeAlerts)} tone="alert" />
          <Metric icon={Gauge} label="Events last hour" value={metricFallback(eventsLastHour)} />
          <Metric icon={AlertTriangle} label="Alerts last hour" value={metricFallback(alertsLastHour)} tone="alert" />
        </section>

        <section className="flex flex-col gap-3 border-y border-white/10 py-4 md:flex-row md:items-center md:justify-between">
          <div className="flex items-center gap-2 text-sm text-slate-300">
            <Filter className="h-4 w-4 text-slate-400" aria-hidden="true" />
            <span>Severity</span>
          </div>
          <div className="flex flex-wrap gap-2">
            {severities.map((item) => (
              <button
                key={item}
                type="button"
                onClick={() => setSeverity(item)}
                className={classNames(
                  "rounded-md border px-3 py-2 text-sm capitalize transition",
                  severity === item
                    ? "border-cyan-300/40 bg-cyan-300/15 text-cyan-100"
                    : "border-white/10 bg-white/5 text-slate-300 hover:bg-white/10",
                )}
              >
                {item}
              </button>
            ))}
          </div>
        </section>

        <section className="grid gap-5 lg:grid-cols-[1.35fr_0.85fr]">
          <Panel title="Event Feed" count={filteredEvents.length} icon={Server}>
            {loading ? (
              <EmptyState label="Loading events" />
            ) : filteredEvents.length ? (
              <div className="grid gap-3">
                {filteredEvents.map((event) => (
                  <EventRow key={event.id} event={event} />
                ))}
              </div>
            ) : (
              <EmptyState label="No events match this filter" />
            )}
          </Panel>

          <Panel title="Open Alerts" count={filteredAlerts.length} icon={Bell}>
            {loading ? (
              <EmptyState label="Loading alerts" />
            ) : filteredAlerts.length ? (
              <div className="grid gap-3">
                {filteredAlerts.map((alert) => (
                  <AlertCard key={alert.id} alert={alert} />
                ))}
              </div>
            ) : (
              <EmptyState label="No open alerts match this filter" />
            )}
          </Panel>
        </section>
      </div>
    </main>
  );
}

function Metric({ icon: Icon, label, value, tone = "default" }) {
  return (
    <div className="rounded-md border border-white/10 bg-[#121a22] p-4">
      <div className="flex items-center justify-between gap-3">
        <span className="text-sm text-slate-400">{label}</span>
        <Icon className={classNames("h-5 w-5", tone === "alert" ? "text-amber-200" : "text-cyan-200")} />
      </div>
      <div className="mt-3 text-3xl font-semibold tracking-normal text-white">{value}</div>
    </div>
  );
}

function Panel({ title, count, icon: Icon, children }) {
  return (
    <div className="min-h-[420px] rounded-md border border-white/10 bg-[#121a22]">
      <div className="flex items-center justify-between border-b border-white/10 px-4 py-3">
        <div className="flex items-center gap-2">
          <Icon className="h-5 w-5 text-cyan-200" aria-hidden="true" />
          <h2 className="text-base font-semibold tracking-normal text-white">{title}</h2>
        </div>
        <span className="rounded-md border border-white/10 bg-white/5 px-2 py-1 text-xs text-slate-300">
          {count}
        </span>
      </div>
      <div className="max-h-[640px] overflow-y-auto p-4">{children}</div>
    </div>
  );
}

function EventRow({ event }) {
  return (
    <article className="rounded-md border border-white/10 bg-[#0d141b] p-4">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <span className={classNames("rounded-md border px-2 py-1 text-xs font-medium", severityClass(event.severity))}>
              {event.severity}
            </span>
            <span className="text-sm font-medium text-white">{event.service}</span>
            <span className="text-xs text-slate-500">{event.source}</span>
          </div>
          <p className="mt-2 text-sm text-slate-200">{event.message}</p>
          <p className="mt-1 text-xs text-slate-500">{event.classification}</p>
        </div>
        <time className="shrink-0 text-xs text-slate-500">{formatTime(event.created_at)}</time>
      </div>
    </article>
  );
}

function AlertCard({ alert }) {
  return (
    <article className="rounded-md border border-white/10 bg-[#0d141b] p-4">
      <div className="flex items-start justify-between gap-3">
        <span className={classNames("rounded-md border px-2 py-1 text-xs font-medium", severityClass(alert.severity))}>
          {alert.severity}
        </span>
        <time className="text-xs text-slate-500">{formatTime(alert.created_at)}</time>
      </div>
      <h3 className="mt-3 text-sm font-semibold text-white">{alert.title}</h3>
      <p className="mt-2 text-sm leading-6 text-slate-300">{alert.description}</p>
      <div className="mt-3 text-xs uppercase tracking-normal text-slate-500">{alert.status}</div>
    </article>
  );
}

function EmptyState({ label }) {
  return (
    <div className="grid min-h-48 place-items-center rounded-md border border-dashed border-white/10 bg-white/[0.02] px-4 text-sm text-slate-500">
      {label}
    </div>
  );
}
