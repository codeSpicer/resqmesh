import { useMemo } from 'react';
import {
  Activity,
  AlertTriangle,
  CheckCircle2,
  ClipboardList,
  Clock,
  FlaskConical,
  Radio,
  RefreshCw,
  Shield,
  User,
  Wifi,
  WifiOff,
} from 'lucide-react';
import type { Incident } from './api';
import { API_BASE } from './api';
import { useLiveData, type ConnectionState } from './useLiveData';
import './style.css';

const PRIORITY_ORDER: Record<Incident['priority'], number> = {
  CRITICAL: 0,
  URGENT: 1,
  ROUTINE: 2,
};

const CONNECTION_LABEL: Record<ConnectionState, string> = {
  connecting: 'Connecting…',
  live: 'Live (WebSocket)',
  polling: 'Polling (WebSocket down)',
  offline: 'Server unreachable',
};

function formatTime(iso: string): string {
  return new Date(iso).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
}

export default function App() {
  const { incidents, analytics, connection, error, lastUpdated, refresh } = useLiveData();

  // Sort by priority, then most recent first — the responder's triage view.
  const sorted = useMemo(
    () =>
      [...incidents].sort(
        (a, b) =>
          PRIORITY_ORDER[a.priority] - PRIORITY_ORDER[b.priority] ||
          new Date(b.received_at).getTime() - new Date(a.received_at).getTime(),
      ),
    [incidents],
  );

  const counts = analytics?.by_priority ?? { CRITICAL: 0, URGENT: 0, ROUTINE: 0 };
  const connClass =
    connection === 'live' ? 'live' : connection === 'offline' ? 'offline' : 'polling';

  return (
    <div className="app">
      <header>
        <div className="brand">
          <span className="brandmark">
            <Radio size={22} />
          </span>
          <div>
            <h1>
              ResQ<span>Mesh</span>
            </h1>
            <p>Responder console</p>
          </div>
        </div>
        <div className="head-right">
          <span className={`status ${connClass}`}>
            {connection === 'offline' ? <WifiOff size={14} /> : <Wifi size={14} />}
            {CONNECTION_LABEL[connection]}
          </span>
          <button className="refresh" onClick={refresh}>
            <RefreshCw size={15} /> Refresh
          </button>
        </div>
      </header>

      {error && (
        <div className="banner error">
          <AlertTriangle size={18} />
          <div>
            <b>{error}</b>
            <small>
              Trying {API_BASE}. Check the server is running and the API key matches.
            </small>
          </div>
        </div>
      )}

      <section className="stats">
        <Stat label="All incidents" value={analytics?.total ?? 0} tone="lav" />
        <Stat label="Critical" value={counts.CRITICAL} tone="pink" icon={<AlertTriangle size={18} />} />
        <Stat label="Urgent" value={counts.URGENT} tone="peach" icon={<Activity size={18} />} />
        <Stat label="Routine" value={counts.ROUTINE} tone="mint" icon={<CheckCircle2 size={18} />} />
      </section>

      <section className="panel">
        <div className="panel-head">
          <div className="panel-title">
            <ClipboardList size={18} />
            <div>
              <h2>Live incident feed</h2>
              <p>
                {lastUpdated ? `Updated ${formatTime(new Date(lastUpdated).toISOString())}` : 'Waiting for data'}
                {analytics && analytics.simulated > 0 ? ` · ${analytics.simulated} simulated` : ''}
              </p>
            </div>
          </div>
        </div>

        {sorted.length === 0 ? (
          <div className="empty">No incidents yet. Send one from the phone app or run the seed script.</div>
        ) : (
          <ul className="feed">
            {sorted.map((item) => (
              <IncidentRow key={item.id} incident={item} />
            ))}
          </ul>
        )}
      </section>

      <footer>
        <span>ResQMesh · Academic prototype · gateway demo (HTTP, no BLE)</span>
        <span>
          <Shield size={13} /> Automated triage is advisory · human verification required
        </span>
      </footer>
    </div>
  );
}

function Stat({
  label,
  value,
  tone,
  icon,
}: {
  label: string;
  value: number;
  tone: string;
  icon?: React.ReactNode;
}) {
  return (
    <div className={`stat ${tone}`}>
      <div>
        <small>{label}</small>
        <strong>{value}</strong>
      </div>
      {icon && <span className="stat-icon">{icon}</span>}
    </div>
  );
}

function IncidentRow({ incident }: { incident: Incident }) {
  return (
    <li className={`row ${incident.priority.toLowerCase()}`}>
      <div className="row-top">
        <span className={`priority ${incident.priority.toLowerCase()}`}>{incident.priority}</span>
        {incident.simulated && (
          <span className="badge sim" title="Inserted by the simulation script">
            <FlaskConical size={12} /> SIMULATED
          </span>
        )}
        <span className="id">{incident.id}</span>
        <span className="time">
          <Clock size={12} /> {formatTime(incident.received_at)}
        </span>
      </div>
      <p className="msg">{incident.message}</p>
      <div className="row-meta">
        <span>
          <User size={12} /> {incident.sender_id}
        </span>
        <span className="kw">
          {incident.keywords.length > 0 ? `matched: ${incident.keywords.join(', ')}` : 'no keyword matched'}
        </span>
        <span className="conf">confidence {Math.round(incident.confidence * 100)}%</span>
      </div>
    </li>
  );
}
