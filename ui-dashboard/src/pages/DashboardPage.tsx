import { useEffect, useMemo, useState } from "react";
import { Activity, Cpu, HardDrive, Network, MemoryStick } from "lucide-react";
import { Sidebar } from "../components/Sidebar";
import { TopNavbar } from "../components/TopNavbar";
import { Card } from "../components/Card";
import { ChartContainer } from "../components/ChartContainer";
import { ActivityChart } from "../components/ActivityChart";
import { ThreatChart } from "../components/ThreatChart";
import { AlertTable } from "../components/AlertTable";
import { NotificationItem } from "../components/NotificationItem";
import { AlertDetailsPanel } from "../components/AlertDetailsPanel";
import {
  AlertItem,
  NotificationItemData,
  initialActivity,
  initialAlerts,
  initialHealth,
  initialNotifications,
  initialThreats,
} from "../data/mockData";
import { fetchAlerts } from "../services/api";

const metricIcons = {
  cpu: Cpu,
  memory: MemoryStick,
  disk: HardDrive,
  network: Network,
} as const;

export function DashboardPage() {
  const [health, setHealth] = useState(initialHealth);
  const [activityData, setActivityData] = useState(initialActivity);
  const [threatData, setThreatData] = useState(initialThreats);
  const [alerts, setAlerts] = useState(initialAlerts);
  const [notifications, setNotifications] = useState(initialNotifications);
  const [selectedAlert, setSelectedAlert] = useState<AlertItem | null>(null);
  const [now, setNow] = useState(new Date().toLocaleString());

  useEffect(() => {
    const clock = setInterval(() => {
      setNow(new Date().toLocaleString());
    }, 1000);

    const simulation = setInterval(() => {
      setHealth((prev) =>
        prev.map((item) => {
          const delta = Math.floor(Math.random() * 13) - 6;
          return { ...item, value: Math.max(8, Math.min(99, item.value + delta)) };
        }),
      );

      setActivityData((prev) => {
        const nextCpu = Math.max(10, Math.min(98, prev[prev.length - 1].cpu + (Math.floor(Math.random() * 15) - 7)));
        const nextNetwork = Math.max(5, Math.min(99, prev[prev.length - 1].network + (Math.floor(Math.random() * 17) - 8)));
        const point = {
          hour: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
          cpu: nextCpu,
          network: nextNetwork,
          suspicious: Math.random() > 0.9 ? 1 : 0,
        };
        return [...prev.slice(1), point];
      });

      setThreatData((prev) => {
        const spike = Math.random() > 0.85;
        const point = {
          hour: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }),
          threats: spike ? Math.floor(Math.random() * 10 + 5) : Math.floor(Math.random() * 4),
        };
        return [...prev.slice(1), point];
      });

      if (Math.random() > 0.84) {
        const generated: AlertItem = {
          id: `ALT-${Math.floor(Math.random() * 9000 + 1000)}`,
          time: new Date().toLocaleTimeString(),
          threatType: "Anomalous encryption burst",
          severity: Math.random() > 0.65 ? "Critical" : "High",
          status: "Pending",
          affectedSystem: "EDGE-NODE-19",
          description: "Behavioral model flagged unusual extension mutations and encryption velocity.",
          suggestedAction: "Isolate host and trigger containment workflow.",
        };
        const notification: NotificationItemData = {
          id: `NTF-${Math.floor(Math.random() * 9000 + 1000)}`,
          level: generated.severity === "Critical" ? "critical" : "warning",
          message: `${generated.threatType} on ${generated.affectedSystem}`,
          timestamp: generated.time,
          alertId: generated.id,
        };
        setAlerts((prev) => [generated, ...prev].slice(0, 15));
        setNotifications((prev) => [notification, ...prev].slice(0, 20));
      }
    }, 3000);

    return () => {
      clearInterval(clock);
      clearInterval(simulation);
    };
  }, []);

  useEffect(() => {
    let active = true;

    const syncAlerts = async () => {
      try {
        const remote = await fetchAlerts();
        if (active && remote.length > 0) {
          setAlerts((prev) => {
            const known = new Set(prev.map((a) => a.id));
            const merged = [...remote, ...prev.filter((p) => !known.has(p.id))];
            return merged.slice(0, 20);
          });
        }
      } catch {
        // Keep simulation mode if backend alerts are unavailable.
      }
    };

    syncAlerts();
    const intervalId = setInterval(syncAlerts, 10000);
    return () => {
      active = false;
      clearInterval(intervalId);
    };
  }, []);

  const notificationCount = useMemo(
    () => notifications.filter((n) => n.level === "warning" || n.level === "critical").length,
    [notifications],
  );

  const openFromNotification = (notificationId: string) => {
    const target = notifications.find((n) => n.id === notificationId);
    if (!target?.alertId) return;
    const alert = alerts.find((a) => a.id === target.alertId);
    if (alert) {
      setSelectedAlert(alert);
    }
  };

  const toggleAlertStatus = (id: string) => {
    setAlerts((prev) =>
      prev.map((a) => (a.id === id ? { ...a, status: a.status === "Resolved" ? "Pending" : "Resolved" } : a)),
    );
    setSelectedAlert((prev) =>
      prev && prev.id === id ? { ...prev, status: prev.status === "Resolved" ? "Pending" : "Resolved" } : prev,
    );
  };

  return (
    <div className="min-h-screen bg-[radial-gradient(circle_at_top,_rgba(57,160,255,0.15)_0%,_rgba(9,11,16,1)_38%)]">
      <div className="flex min-h-screen">
        <Sidebar />
        <div className="flex min-w-0 flex-1 flex-col">
          <TopNavbar notificationCount={notificationCount} now={now} />

          <main className="flex-1 space-y-4 p-4 lg:p-5">
            <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 2xl:grid-cols-4">
              {health.map((metric) => {
                const Icon = metricIcons[metric.key as keyof typeof metricIcons] ?? Activity;
                return <Card key={metric.key} title={metric.title} value={metric.value} icon={Icon} />;
              })}
            </section>

            <section className="grid grid-cols-1 gap-4 xl:grid-cols-2">
              <ChartContainer title="System Activity (Last 24 Hours)">
                <ActivityChart data={activityData} />
              </ChartContainer>
              <ChartContainer title="Threat Detection Trends">
                <ThreatChart data={threatData} />
              </ChartContainer>
            </section>

            <section className="grid grid-cols-1 gap-4 xl:grid-cols-3">
              <div className="xl:col-span-2">
                <AlertTable alerts={alerts} onOpen={setSelectedAlert} />
              </div>

              <section className="rounded-xl border border-cyber-line bg-cyber-panel p-4">
                <h3 className="mb-3 text-sm font-semibold uppercase tracking-wider text-cyber-muted">Notifications</h3>
                <div className="max-h-[310px] space-y-2 overflow-y-auto pr-1">
                  {notifications.map((item) => (
                    <NotificationItem key={item.id} item={item} onOpen={openFromNotification} />
                  ))}
                </div>
              </section>
            </section>
          </main>
        </div>
      </div>

      <AlertDetailsPanel alert={selectedAlert} onClose={() => setSelectedAlert(null)} onStatusToggle={toggleAlertStatus} />
    </div>
  );
}
