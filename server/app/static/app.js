async function checkHealth() {
  const badge = document.getElementById("healthBadge");
  try {
    const res = await fetch("/health");
    if (!res.ok) {
      throw new Error("health check failed");
    }
    badge.textContent = "Server Healthy";
    badge.style.color = "#0c7a43";
  } catch {
    badge.textContent = "Server Offline";
    badge.style.color = "#9e1b32";
  }
}

function renderMetrics(alerts) {
  const total = alerts.length;
  const critical = alerts.filter((a) => a.level === "critical").length;
  const contained = alerts.filter((a) => a.contained).length;

  document.getElementById("totalAlerts").textContent = String(total);
  document.getElementById("criticalAlerts").textContent = String(critical);
  document.getElementById("containedAlerts").textContent = String(contained);
}

function renderAlerts(alerts) {
  const list = document.getElementById("alertList");
  list.innerHTML = "";

  if (!alerts.length) {
    list.innerHTML = "<p>No alerts yet.</p>";
    return;
  }

  alerts.slice(0, 25).forEach((alert) => {
    const card = document.createElement("div");
    card.className = `alert ${alert.level}`;
    const risk = (alert.result.risk_score * 100).toFixed(1);
    const containment = alert.contained ? `Contained: ${alert.containment_notes}` : "Containment pending";

    card.innerHTML = `
      <div class="title">${alert.message}</div>
      <div class="meta">Host: ${alert.result.host} | Risk: ${risk}%</div>
      <div class="meta">${containment}</div>
      <div class="meta">${new Date(alert.created_at).toLocaleString()}</div>
    `;
    list.appendChild(card);
  });
}

async function loadAlerts() {
  const res = await fetch("/alerts");
  if (!res.ok) {
    throw new Error("failed to fetch alerts");
  }
  const alerts = await res.json();
  renderMetrics(alerts);
  renderAlerts(alerts);
}

async function refresh() {
  await checkHealth();
  try {
    await loadAlerts();
  } catch {
    const list = document.getElementById("alertList");
    list.innerHTML = "<p>Unable to load alerts.</p>";
  }
}

document.getElementById("refreshButton").addEventListener("click", refresh);
refresh();
setInterval(refresh, 10000);
