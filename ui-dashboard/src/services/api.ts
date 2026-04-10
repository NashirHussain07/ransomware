import { AlertItem } from "../data/mockData";

function getDashboardToken(): string {
  const envToken = (import.meta.env.VITE_RGUARD_API_TOKEN as string | undefined) ?? "";
  if (envToken.trim()) {
    return envToken.trim();
  }
  try {
    const local = window.localStorage.getItem("rguard_token") ?? "";
    return local.trim();
  } catch {
    return "";
  }
}

export async function fetchAlerts(): Promise<AlertItem[]> {
  const token = getDashboardToken();
  const headers: Record<string, string> = {};
  if (token) {
    headers["X-R-Guard-Token"] = token;
  }

  const response = await fetch("/alerts", { headers });
  if (!response.ok) {
    throw new Error(`alerts request failed: ${response.status}`);
  }

  const raw = (await response.json()) as Array<{
    id: string;
    created_at: string;
    level: string;
    message: string;
    result: { host: string; reasons: string[]; severity?: string };
    contained?: boolean;
  }>;

  return raw.map((item) => ({
    id: item.id,
    time: new Date(item.created_at).toLocaleTimeString(),
    threatType: item.message,
    severity: ((item.result?.severity ?? item.level) || "Low").replace(/^./, (s) => s.toUpperCase()) as AlertItem["severity"],
    status: item.contained ? "Resolved" : "Pending",
    affectedSystem: item.result?.host ?? "unknown",
    description: (item.result?.reasons || []).join("; ") || "No detail available",
    suggestedAction: item.contained ? "Containment completed. Verify host integrity." : "Review telemetry and isolate host if required.",
  }));
}
