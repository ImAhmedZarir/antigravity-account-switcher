// Antigravity Account Switcher - Frontend Controller
// Zero external dependencies, pure vanilla ES6+
// Zero emojis, strictly verified for production

let currentStatus = null;
let pollTimer = null;

// DOM Elements
const activeEmailEl = document.getElementById("activeAccountEmail");
const activeSubEl = document.getElementById("activeAccountSub");
const accountsGridEl = document.getElementById("accountsGrid");
const accountsCountBadge = document.getElementById("accountsCountBadge");
const toggleAutoBtn = document.getElementById("toggleAutoBtn");
const autoStatusVal = document.getElementById("autoStatusVal");
const toggleDaemonBtn = document.getElementById("toggleDaemonBtn");
const switchActionSelect = document.getElementById("switchActionSelect");
const forceRotateBtn = document.getElementById("forceRotateBtn");
const logsFeedEl = document.getElementById("logsFeed");
const refreshLogsBtn = document.getElementById("refreshLogsBtn");

// Modals
const captureModal = document.getElementById("captureModal");
const openCaptureModalBtn = document.getElementById("openCaptureModalBtn");
const closeCaptureModalBtn = document.getElementById("closeCaptureModalBtn");
const cancelCaptureBtn = document.getElementById("cancelCaptureBtn");
const confirmCaptureBtn = document.getElementById("confirmCaptureBtn");
const captureAliasInput = document.getElementById("captureAliasInput");

const addModal = document.getElementById("addModal");
const openAddModalBtn = document.getElementById("openAddModalBtn");
const closeAddModalBtn = document.getElementById("closeAddModalBtn");
const cancelAddBtn = document.getElementById("cancelAddBtn");
const confirmAddBtn = document.getElementById("confirmAddBtn");
const addEmailInput = document.getElementById("addEmailInput");
const addAliasInput = document.getElementById("addAliasInput");
const addRefreshTokenInput = document.getElementById("addRefreshTokenInput");

// Guide Modal
const guideModal = document.getElementById("guideModal");
const openGuideModalBtn = document.getElementById("openGuideModalBtn");
const closeGuideModalBtn = document.getElementById("closeGuideModalBtn");
const guideDoneBtn = document.getElementById("guideDoneBtn");

const toastContainer = document.getElementById("toastContainer");

function showToast(message, isError = false) {
  if (!toastContainer) return;
  const toast = document.createElement("div");
  toast.className = `toast ${isError ? 'toast-error' : ''}`;
  toast.innerHTML = `
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="${isError ? '#EF4444' : '#22C55E'}" stroke-width="2">
      ${isError 
        ? '<circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line>' 
        : '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline>'}
    </svg>
    <span>${message}</span>
  `;
  toastContainer.appendChild(toast);
  setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transition = "opacity 0.2s ease";
    setTimeout(() => toast.remove(), 200);
  }, 3500);
}

function formatCooldown(seconds) {
  if (seconds <= 0) return "0s";
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  const s = seconds % 60;
  if (h > 0) return `${h}h ${m}m ${s}s`;
  if (m > 0) return `${m}m ${s}s`;
  return `${s}s`;
}

window.copyText = function(elementId) {
  const el = document.getElementById(elementId);
  if (!el) return;
  const text = el.innerText || el.textContent;
  navigator.clipboard.writeText(text.trim()).then(() => {
    showToast("Copied to clipboard");
  }).catch(() => {
    showToast("Failed to copy", true);
  });
};

window.copyActiveEmail = function() {
  if (!currentStatus || !currentStatus.active_email) return;
  navigator.clipboard.writeText(currentStatus.active_email).then(() => {
    showToast("Active email copied to clipboard");
  }).catch(() => {
    showToast("Failed copying email", true);
  });
};

async function fetchStatus() {
  try {
    const res = await fetch("/api/status");
    if (!res.ok) throw new Error("Failed fetching status");
    const json = await res.json();
    if (json.success && json.data) {
      currentStatus = json.data;
      renderApp(currentStatus);
    }
  } catch (err) {
    console.error("Status poll error:", err);
  }
}

function renderApp(status) {
  const activeEmail = status.active_email || "None";
  if (activeEmailEl) activeEmailEl.textContent = activeEmail;

  const procs = status.processes || {};
  const agRunning = procs.antigravity && procs.antigravity.length > 0;
  if (activeSubEl) {
    activeSubEl.innerHTML = agRunning
      ? `<span class="pulse-dot-green"></span> Antigravity Desktop running (PID: ${procs.antigravity[0]}) • Synchronized`
      : `<span style="color: var(--text-dim);">Antigravity Desktop is closed</span>`;
  }

  // Auto-Rotator Status
  const isAuto = Boolean(status.rotator_active);
  if (toggleAutoBtn && autoStatusVal) {
    if (isAuto) {
      toggleAutoBtn.classList.add("active");
      autoStatusVal.textContent = "ACTIVE";
    } else {
      toggleAutoBtn.classList.remove("active");
      autoStatusVal.textContent = "STANDBY";
    }
  }

  if (toggleDaemonBtn) {
    if (isAuto) {
      toggleDaemonBtn.textContent = "Stop Background Auto-Switcher";
      toggleDaemonBtn.className = "btn btn-primary w-full";
    } else {
      toggleDaemonBtn.textContent = "Start Background Auto-Switcher";
      toggleDaemonBtn.className = "btn btn-secondary w-full";
    }
  }

  // Accounts List
  const accounts = status.accounts || [];
  if (accountsCountBadge) accountsCountBadge.textContent = accounts.length;

  if (accountsGridEl) {
    if (accounts.length === 0) {
      accountsGridEl.innerHTML = `
        <div class="glass-card" style="grid-column: 1 / -1; text-align: center; padding: 40px;">
          <p style="color: var(--text-muted); margin-bottom: 16px;">No saved accounts in pool yet.</p>
          <button class="btn btn-primary" onclick="openCaptureModal()">Capture Active Account</button>
        </div>
      `;
    } else {
      accountsGridEl.innerHTML = accounts.map(acc => {
        const isActive = Boolean(acc.is_active);
        const isCooldown = acc.status === "cooldown";
        const initial = (acc.alias || acc.email || "G").charAt(0).toUpperCase();

        let statusBadge = '';
        if (isActive) {
          statusBadge = '<span class="tag tag-active">ACTIVE SESSION</span>';
        } else if (isCooldown) {
          statusBadge = `<span class="tag tag-cooldown tag-mono">COOLDOWN (${formatCooldown(acc.cooldown_seconds_remaining)})</span>`;
        } else {
          statusBadge = '<span class="tag tag-ready tag-mono">STANDBY READY</span>';
        }

        const avatarHtml = acc.picture
          ? `<img src="${acc.picture}" alt="${acc.alias || acc.email}" class="user-avatar" onerror="this.outerHTML='<div class=\\'user-avatar-fallback\\'>${initial}</div>'">`
          : `<div class="user-avatar-fallback">${initial}</div>`;

        return `
          <div class="glass-card ${isActive ? 'is-active-account' : ''}">
            <div class="card-top">
              <div class="user-badge">
                ${avatarHtml}
                <div class="user-meta">
                  <h3 title="${acc.alias || 'Unnamed'}">${acc.alias || 'Unnamed'}</h3>
                  <div class="user-email" title="${acc.email}">${acc.email}</div>
                </div>
              </div>
              ${statusBadge}
            </div>

            <div class="card-details">
              <span>Quota hits: <strong>${acc.rate_limit_count || 0}</strong></span>
              ${isCooldown 
                ? `<span class="cooldown-clock">Resets in ${formatCooldown(acc.cooldown_seconds_remaining)}</span>` 
                : `<span>Status: Standby Ready</span>`}
            </div>

            <div class="card-actions">
              ${isActive
                ? `<span class="active-session-label">
                     <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#22C55E" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
                     Active Session
                   </span>`
                : `<button class="btn btn-primary btn-sm" onclick="handleSwitch('${acc.email}')">
                     <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.57-8.38l5.67-5.67"></path></svg>
                     Switch & Restart
                   </button>`
              }
              <div style="display: flex; align-items: center; gap: 6px;">
                ${isCooldown
                  ? `<button class="btn-ghost" title="Reset Cooldown Timer" onclick="handleClearCooldown('${acc.email}')">
                       <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"></path><path d="M3 3v5h5"></path></svg>
                     </button>`
                  : ''}
                <button class="btn-ghost btn-ghost-danger" title="Remove Profile from Pool" onclick="handleDelete('${acc.email}')">
                  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"></polyline><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path></svg>
                </button>
              </div>
            </div>
          </div>
        `;
      }).join("");
    }
  }

  // Activity Logs
  const history = status.history || [];
  if (logsFeedEl) {
    if (history.length === 0) {
      logsFeedEl.innerHTML = '<div class="log-empty">No switch events recorded yet.</div>';
    } else {
      logsFeedEl.innerHTML = history.map(item => {
        const timeStr = new Date(item.timestamp * 1000).toLocaleTimeString();
        return `
          <div class="log-entry">
            <span class="log-time">[${timeStr}]</span>
            <span class="log-action">${item.action}:</span>
            <span class="log-details">${item.details}</span>
          </div>
        `;
      }).join("");
    }
  }
}

// Action Handlers
window.handleSwitch = async function(email) {
  const mode = switchActionSelect ? switchActionSelect.value : "restart";
  showToast(`Switching to ${email} & restarting Antigravity...`);
  try {
    const res = await fetch("/api/switch", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ target: email, mode })
    });
    const json = await res.json();
    if (json.success) {
      showToast(`Switched to ${email}! Antigravity relaunched.`);
      await fetchStatus();
    } else {
      showToast(json.error || "Failed switching account", true);
    }
  } catch (err) {
    showToast(err.message, true);
  }
};

window.handleClearCooldown = async function(email) {
  try {
    const res = await fetch("/api/cooldown", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ target: email, clear: true })
    });
    const json = await res.json();
    if (json.success) {
      showToast(`Reset cooldown for ${email}`);
      await fetchStatus();
    }
  } catch (err) {
    showToast(err.message, true);
  }
};

window.handleDelete = async function(email) {
  if (!confirm(`Remove account profile '${email}' from switcher pool?`)) return;
  try {
    const res = await fetch("/api/delete", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ target: email })
    });
    const json = await res.json();
    if (json.success) {
      showToast(`Removed ${email}`);
      await fetchStatus();
    } else {
      showToast(json.error || "Failed deleting account", true);
    }
  } catch (err) {
    showToast(err.message, true);
  }
};

// Force Rotate Button
if (forceRotateBtn) {
  forceRotateBtn.addEventListener("click", async () => {
    try {
      showToast("Rotating to next available account...");
      const res = await fetch("/api/rotate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ reason: "User triggered via Desktop UI" })
      });
      const json = await res.json();
      if (json.success) {
        showToast(`Auto-rotated to ${json.data.email} & restarted Antigravity!`);
        await fetchStatus();
      } else {
        showToast(json.error || "No alternative account available", true);
      }
    } catch (err) {
      showToast(err.message, true);
    }
  });
}

// Auto Rotator Toggle
async function toggleAutoRotator() {
  if (!currentStatus) return;
  const nextState = !currentStatus.rotator_active;
  const intervalEl = document.getElementById("pollIntervalInput");
  const interval = intervalEl ? (parseInt(intervalEl.value, 10) || 15) : 15;
  try {
    const res = await fetch("/api/auto/toggle", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ enable: nextState, interval })
    });
    const json = await res.json();
    if (json.success) {
      showToast(json.rotator_active ? "Auto-Rotator Daemon Started" : "Auto-Rotator Daemon Stopped");
      await fetchStatus();
    }
  } catch (err) {
    showToast(err.message, true);
  }
}

if (toggleAutoBtn) toggleAutoBtn.addEventListener("click", toggleAutoRotator);
if (toggleDaemonBtn) toggleDaemonBtn.addEventListener("click", toggleAutoRotator);

// Guide Modal Handling
if (openGuideModalBtn && guideModal) {
  openGuideModalBtn.addEventListener("click", () => guideModal.classList.add("open"));
}
if (closeGuideModalBtn && guideModal) {
  closeGuideModalBtn.addEventListener("click", () => guideModal.classList.remove("open"));
}
if (guideDoneBtn && guideModal) {
  guideDoneBtn.addEventListener("click", () => guideModal.classList.remove("open"));
}

// Guide Tabs Switching
document.querySelectorAll(".guide-tab-btn").forEach(tab => {
  tab.addEventListener("click", () => {
    document.querySelectorAll(".guide-tab-btn").forEach(t => t.classList.remove("active"));
    document.querySelectorAll(".tab-pane").forEach(c => c.classList.remove("active"));
    tab.classList.add("active");
    const targetId = tab.getAttribute("data-tab");
    const targetContent = document.getElementById(targetId);
    if (targetContent) {
      targetContent.classList.add("active");
    }
  });
});

// Modals Handling
window.openCaptureModal = () => {
  if (!captureModal || !captureAliasInput) return;
  captureAliasInput.value = "";
  captureModal.classList.add("open");
  captureAliasInput.focus();
};

if (openCaptureModalBtn) openCaptureModalBtn.addEventListener("click", openCaptureModal);
if (closeCaptureModalBtn && captureModal) closeCaptureModalBtn.addEventListener("click", () => captureModal.classList.remove("open"));
if (cancelCaptureBtn && captureModal) cancelCaptureBtn.addEventListener("click", () => captureModal.classList.remove("open"));

if (confirmCaptureBtn && captureAliasInput) {
  confirmCaptureBtn.addEventListener("click", async () => {
    const alias = captureAliasInput.value.trim();
    try {
      const res = await fetch("/api/capture", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ alias })
      });
      const json = await res.json();
      if (json.success) {
        showToast(`Captured profile: ${json.data.email} (${json.data.alias})`);
        captureModal.classList.remove("open");
        await fetchStatus();
      } else {
        showToast(json.error || "Capture failed", true);
      }
    } catch (err) {
      showToast(err.message, true);
    }
  });
}

if (openAddModalBtn && addModal) {
  openAddModalBtn.addEventListener("click", () => {
    if (addEmailInput) addEmailInput.value = "";
    if (addAliasInput) addAliasInput.value = "";
    if (addRefreshTokenInput) addRefreshTokenInput.value = "";
    addModal.classList.add("open");
    if (addEmailInput) addEmailInput.focus();
  });
}

if (closeAddModalBtn && addModal) closeAddModalBtn.addEventListener("click", () => addModal.classList.remove("open"));
if (cancelAddBtn && addModal) cancelAddBtn.addEventListener("click", () => addModal.classList.remove("open"));

if (confirmAddBtn) {
  confirmAddBtn.addEventListener("click", async () => {
    const email = addEmailInput ? addEmailInput.value.trim() : "";
    const alias = addAliasInput ? addAliasInput.value.trim() : "";
    const refresh_token = addRefreshTokenInput ? addRefreshTokenInput.value.trim() : "";

    if (!email || !refresh_token) {
      showToast("Email and refresh token are required", true);
      return;
    }

    try {
      const res = await fetch("/api/add", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, alias, refresh_token })
      });
      const json = await res.json();
      if (json.success) {
        showToast(`Added account ${json.data.email}`);
        addModal.classList.remove("open");
        await fetchStatus();
      } else {
        showToast(json.error || "Failed adding account", true);
      }
    } catch (err) {
      showToast(err.message, true);
    }
  });
}

if (refreshLogsBtn) refreshLogsBtn.addEventListener("click", fetchStatus);

// Start Polling
fetchStatus();
pollTimer = setInterval(fetchStatus, 3000);

// Load OAuth configuration dynamically
async function loadOAuthConfig() {
  try {
    const res = await fetch("/api/oauth-config");
    const json = await res.json();
    if (json.success) {
      const cidEl = document.getElementById("snipClientId");
      const csecEl = document.getElementById("snipClientSecret");
      const scopeEl = document.getElementById("snipScopes");
      if (cidEl) cidEl.textContent = json.client_id;
      if (csecEl) csecEl.textContent = json.client_secret;
      if (scopeEl) scopeEl.textContent = json.scopes;
    }
  } catch (err) {
    console.error("Failed loading OAuth config:", err);
  }
}
loadOAuthConfig();
