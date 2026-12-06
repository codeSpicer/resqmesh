import { useCallback, useEffect, useRef, useState } from 'react';
import { ApiError, fetchAnalytics, fetchMessages, wsUrl, type Analytics, type Incident } from './api';

export type ConnectionState = 'connecting' | 'live' | 'polling' | 'offline';

interface UseLiveData {
  incidents: Incident[];
  analytics: Analytics | null;
  connection: ConnectionState;
  error: string | null;
  lastUpdated: number | null;
  refresh: () => void;
}

const POLL_MS = 5000;
const RECONNECT_MS = 3000;

/**
 * Loads incidents + analytics and keeps them fresh via WebSocket, falling back
 * to polling. Auto-reconnects the WebSocket with a fixed delay.
 */
export function useLiveData(): UseLiveData {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [analytics, setAnalytics] = useState<Analytics | null>(null);
  const [connection, setConnection] = useState<ConnectionState>('connecting');
  const [error, setError] = useState<string | null>(null);
  const [lastUpdated, setLastUpdated] = useState<number | null>(null);

  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimer = useRef<number | null>(null);
  const pollTimer = useRef<number | null>(null);
  const mounted = useRef(true);

  const load = useCallback(async () => {
    try {
      const [msgs, stats] = await Promise.all([fetchMessages(), fetchAnalytics()]);
      if (!mounted.current) return;
      setIncidents(msgs);
      setAnalytics(stats);
      setError(null);
      setLastUpdated(Date.now());
      setConnection((prev) => (prev === 'live' ? 'live' : 'polling'));
    } catch (err) {
      if (!mounted.current) return;
      setError(err instanceof ApiError ? err.message : 'Cannot reach the server.');
      setConnection('offline');
    }
  }, []);

  const connect = useCallback(() => {
    if (!mounted.current) return;
    try {
      const ws = new WebSocket(wsUrl());
      wsRef.current = ws;
      ws.onopen = () => {
        if (!mounted.current) return;
        setConnection('live');
        setError(null);
        load();
      };
      ws.onmessage = () => load();
      ws.onerror = () => ws.close();
      ws.onclose = () => {
        if (!mounted.current) return;
        setConnection((prev) => (prev === 'offline' ? 'offline' : 'polling'));
        reconnectTimer.current = window.setTimeout(connect, RECONNECT_MS);
      };
    } catch {
      setConnection('polling');
      reconnectTimer.current = window.setTimeout(connect, RECONNECT_MS);
    }
  }, [load]);

  useEffect(() => {
    mounted.current = true;
    load();
    connect();
    pollTimer.current = window.setInterval(load, POLL_MS);
    return () => {
      mounted.current = false;
      if (reconnectTimer.current) window.clearTimeout(reconnectTimer.current);
      if (pollTimer.current) window.clearInterval(pollTimer.current);
      wsRef.current?.close();
    };
  }, [load, connect]);

  return { incidents, analytics, connection, error, lastUpdated, refresh: load };
}
