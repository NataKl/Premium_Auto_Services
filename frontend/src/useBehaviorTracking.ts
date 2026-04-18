import { useCallback, useEffect, useRef } from "react";

const STORAGE_KEY = "warm_leads_visits";
const CURSOR_MAX = 40;

export function useBehaviorTracking() {
  const pageStartRef = useRef<number>(typeof performance !== "undefined" ? performance.now() : Date.now());
  const clicksRef = useRef<Record<string, number>>({});
  const cursorRef = useRef<string[]>([]);
  const lastSampleRef = useRef(0);

  useEffect(() => {
    try {
      const n = parseInt(sessionStorage.getItem(STORAGE_KEY) || "0", 10) || 0;
      sessionStorage.setItem(STORAGE_KEY, String(n + 1));
    } catch {
      /* ignore */
    }
  }, []);

  const trackClick = useCallback((id: string) => {
    clicksRef.current[id] = (clicksRef.current[id] || 0) + 1;
  }, []);

  useEffect(() => {
    const onMove = (e: MouseEvent) => {
      const now = performance.now();
      if (now - lastSampleRef.current < 120) return;
      lastSampleRef.current = now;
      const sample = `${Math.round(e.clientX)},${Math.round(e.clientY)},${Math.round(now)}`;
      const arr = cursorRef.current;
      arr.push(sample);
      if (arr.length > CURSOR_MAX) arr.shift();
    };
    window.addEventListener("mousemove", onMove, { passive: true });
    return () => window.removeEventListener("mousemove", onMove);
  }, []);

  const buildPayload = useCallback((leadId: number) => {
    const elapsed =
      (typeof performance !== "undefined" ? performance.now() : Date.now()) - pageStartRef.current;
    let visits = 0;
    try {
      const v = parseInt(sessionStorage.getItem(STORAGE_KEY) || "1", 10);
      visits = Math.max(0, v - 1);
    } catch {
      visits = 0;
    }

    const tech = {
      ua: typeof navigator !== "undefined" ? navigator.userAgent : "",
      lang: typeof navigator !== "undefined" ? navigator.language : "",
      screen: typeof screen !== "undefined" ? `${screen.width}x${screen.height}` : "",
      viewport: typeof window !== "undefined" ? `${window.innerWidth}x${window.innerHeight}` : "",
    };

    return {
      lead_id: leadId,
      time_on_page_seconds: Math.round((elapsed / 1000) * 100) / 100,
      button_clicks: JSON.stringify(clicksRef.current),
      cursor_hover: cursorRef.current.join(";"),
      return_visits_count: visits,
      aggregated_metrics: JSON.stringify({ pagePath: window.location.pathname }),
      tech_info: JSON.stringify(tech),
    };
  }, []);

  return { trackClick, buildPayload };
}
