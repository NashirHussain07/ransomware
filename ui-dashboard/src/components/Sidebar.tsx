import { AlertTriangle, Activity, Bell, LayoutDashboard, ScrollText, Settings } from "lucide-react";

const items = [
  { key: "Dashboard", icon: LayoutDashboard },
  { key: "Alerts", icon: AlertTriangle },
  { key: "Logs", icon: ScrollText },
  { key: "System Health", icon: Activity },
  { key: "Settings", icon: Settings },
];

export function Sidebar() {
  return (
    <aside className="hidden w-72 shrink-0 border-r border-cyber-line bg-cyber-panel/70 p-5 backdrop-blur lg:block">
      <div className="mb-7 rounded-xl border border-cyber-line bg-cyber-panel2 p-4">
        <div className="text-xs uppercase tracking-[0.16em] text-cyber-muted">Ransomware Alert System</div>
        <div className="mt-2 flex items-center gap-2 text-xl font-semibold text-cyber-neonGreen">
          <Bell size={20} />
          Ransomware Shield
        </div>
      </div>

      <nav className="space-y-2">
        {items.map((item, idx) => {
          const Icon = item.icon;
          const active = idx === 0;
          return (
            <button
              type="button"
              key={item.key}
              className={`flex w-full items-center gap-3 rounded-lg px-3 py-2 text-left transition ${
                active
                  ? "glow-active bg-cyber-panel2 text-cyber-neonGreen"
                  : "text-cyber-muted hover:bg-cyber-panel2 hover:text-cyber-text"
              }`}
            >
              <Icon size={18} />
              <span className="font-medium">{item.key}</span>
            </button>
          );
        })}
      </nav>
    </aside>
  );
}
