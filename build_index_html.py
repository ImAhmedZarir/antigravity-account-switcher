import os

BASE_DIR = r"C:\Users\Admin\.gemini\antigravity\scratch\antigravity-account-switcher"
STATIC_DIR = os.path.join(BASE_DIR, "static")

css_path = os.path.join(STATIC_DIR, "style.css")
js_path = os.path.join(STATIC_DIR, "app.js")
index_path = os.path.join(STATIC_DIR, "index.html")

with open(css_path, "r", encoding="utf-8") as f:
    css_content = f.read()

with open(js_path, "r", encoding="utf-8") as f:
    js_content = f.read()

html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="color-scheme" content="dark">
  <meta name="theme-color" content="#000000">
  <title>Antigravity Account Switcher</title>
  <meta name="description" content="Open-source Google Account Switcher and automated quota rotator for Google Antigravity Desktop App (Antigravity.exe / Antigravity 2.0). Bypasses HTTP 429 rate limits with zero-downtime Win32 restarts, OLED Solid Glass UI, and standalone Windows executable.">
  <meta name="keywords" content="Antigravity, Google Antigravity, Antigravity account switcher, Google account switcher, Antigravity rate limit bypass, Antigravity HTTP 429, Antigravity desktop app, Antigravity 2.0, jetski standalone, Google Gemini account manager, AI model quota rotator">
  <meta name="author" content="Ahmed Ishtiaque Zarir">
  <meta name="robots" content="index, follow">
  <meta property="og:type" content="website">
  <meta property="og:title" content="Antigravity Account Switcher - Google Desktop App Manager">
  <meta property="og:description" content="Switch Google accounts and auto-rotate tokens to bypass hourly rate limits in Google Antigravity Desktop App. Built with Pitch Black OLED Solid Glass design.">
  <meta property="og:url" content="https://github.com/ImAhmedZarir/antigravity-account-switcher">
  <meta property="og:image" content="https://raw.githubusercontent.com/ImAhmedZarir/antigravity-account-switcher/main/static/icon-512.png">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Antigravity Account Switcher - Desktop Suite">
  <meta name="twitter:description" content="Switch Google accounts and auto-rotate tokens to bypass hourly rate limits in Google Antigravity Desktop App.">
  <meta name="twitter:image" content="https://raw.githubusercontent.com/ImAhmedZarir/antigravity-account-switcher/main/static/icon-512.png">
  <link rel="icon" type="image/x-icon" href="/favicon.ico">
  <link rel="shortcut icon" href="/favicon.ico">
  <link rel="icon" type="image/png" sizes="32x32" href="/icon-32.png">
  <link rel="icon" type="image/png" sizes="192x192" href="/icon-192.png">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="manifest" href="/manifest.json">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
{css_content}
  </style>
</head>
<body>
  <div class="glass-canvas">
    <!-- Header -->
    <header class="app-header">
      <div class="brand">
        <div class="brand-logo" title="Antigravity Desktop Engine">
          <img src="/icon-64.png" alt="Antigravity Logo" width="28" height="28" style="display:block; border-radius:6px;" onerror="this.style.display='none'; document.getElementById('fallbackLogoSvg').style.display='block';">
          <svg id="fallbackLogoSvg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="display:none;">
            <circle cx="12" cy="12" r="3" fill="#FFFFFF"></circle>
            <ellipse cx="12" cy="12" rx="9" ry="4" stroke="#FFFFFF" stroke-dasharray="2 2" opacity="0.65"></ellipse>
            <ellipse cx="12" cy="12" rx="4" ry="9" stroke="#FFFFFF" transform="rotate(45 12 12)"></ellipse>
            <ellipse cx="12" cy="12" rx="4" ry="9" stroke="#FFFFFF" transform="rotate(-45 12 12)"></ellipse>
          </svg>
        </div>
        <div class="brand-text">
          <div class="brand-title-row">
            <h1>Antigravity</h1>
            <span class="brand-title-sub">Account Switcher</span>
          </div>
          <span class="sub-badge">STANDALONE DESKTOP SUITE</span>
        </div>
      </div>

      <div class="header-actions">
        <!-- Auto-Rotator Switch Button -->
        <button id="toggleAutoBtn" class="auto-toggle-badge" title="Toggle Background Rate-Limit Auto-Rotator">
          <span class="status-dot"></span>
          <span>Auto-Rotator:</span>
          <span class="val-state" id="autoStatusVal">STANDBY</span>
        </button>

        <!-- Token Guide Button -->
        <button id="openGuideModalBtn" class="btn btn-secondary btn-sm" title="Google OAuth Token Manual">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"></path><line x1="12" y1="17" x2="12.01" y2="17"></line></svg>
          Token Guide
        </button>

        <!-- Capture Current Button -->
        <button id="openCaptureModalBtn" class="btn btn-secondary btn-sm" title="Capture active signed-in Antigravity session">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="17 8 12 3 7 8"></polyline><line x1="12" y1="3" x2="12" y2="15"></line></svg>
          Capture Active
        </button>

        <!-- Add Account Button -->
        <button id="openAddModalBtn" class="btn btn-primary btn-sm" title="Add Google account with OAuth refresh token">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="5" x2="12" y2="19"></line><line x1="5" y1="12" x2="19" y2="12"></line></svg>
          Add Account
        </button>
      </div>
    </header>

    <!-- Hero Active Session Panel -->
    <section class="hero-panel">
      <div class="hero-info">
        <div class="hero-label">CURRENT ACTIVE SESSION</div>
        <div class="hero-email-row">
          <div class="hero-email" id="activeAccountEmail">Detecting active session...</div>
          <button class="copy-mini-btn" onclick="copyActiveEmail()" title="Copy active email address">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path></svg>
            Copy
          </button>
        </div>
        <div class="hero-sub" id="activeAccountSub">Loading Antigravity state...</div>
      </div>

      <div class="hero-controls">
        <div class="switch-mode-picker">
          <label for="switchActionSelect">Switch Action:</label>
          <select id="switchActionSelect" class="glass-select">
            <option value="restart" selected>Restart Antigravity Desktop (Recommended)</option>
            <option value="hot_reload">Hot Reload Language Server (No UI Restart)</option>
            <option value="token_only">Token Only (Manual Relaunch)</option>
          </select>
        </div>

        <button id="forceRotateBtn" class="btn btn-secondary" title="Immediately switch to next available account and restart">
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="23 4 23 10 17 10"></polyline><polyline points="1 20 1 14 7 14"></polyline><path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15"></path></svg>
          Auto-Rotate & Restart
        </button>
      </div>
    </section>

    <!-- Configured Accounts Grid -->
    <section class="section-container">
      <div class="section-header">
        <div class="section-title-wrap">
          <h2>Configured Google Accounts</h2>
          <span class="count-badge" id="accountsCountBadge">0</span>
        </div>
        <div class="sync-indicator">Synchronized with Windows Credential Manager & Antigravity OS</div>
      </div>

      <div class="cards-grid" id="accountsGrid">
        <!-- Dynamic Account Cards injected here -->
      </div>
    </section>

    <!-- Bottom Split: Auto-Switcher Settings & Live Event Log -->
    <div class="bottom-split">
      <!-- Auto Rotator Controls Card -->
      <div class="glass-card panel-card">
        <div class="card-header">
          <div class="card-title">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="3"></circle><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"></path></svg>
            Auto-Rotator Engine
          </div>
          <span class="tag tag-mono">Background Daemon</span>
        </div>
        <p class="panel-desc">
          When Antigravity hits Google model rate limits (HTTP 429 or quota depletion), the daemon automatically puts the account on a 5-hour cooldown and seamlessly swaps Antigravity to the next available account.
        </p>

        <div class="control-group">
          <label for="pollIntervalInput">Log & Quota Check Interval:</label>
          <select id="pollIntervalInput" class="glass-select w-full">
            <option value="15" selected>15 seconds (Standard Recommended)</option>
            <option value="30">30 seconds (Balanced)</option>
            <option value="60">60 seconds (Conservative)</option>
          </select>
        </div>

        <button id="toggleDaemonBtn" class="btn btn-secondary w-full">
          Start Background Auto-Switcher
        </button>
      </div>

      <!-- Live Audit Log Card -->
      <div class="glass-card panel-card">
        <div class="card-header">
          <div class="card-title">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline></svg>
            Live Audit & Event Log
          </div>
          <button id="refreshLogsBtn" class="btn-ghost" title="Refresh Log Entries">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.57-8.38l5.67-5.67"></path></svg>
          </button>
        </div>
        <div class="logs-feed" id="logsFeed">
          <div class="log-empty">No recent switch events.</div>
        </div>
      </div>
    </div>

    <!-- App Footer with Developer Credits -->
    <footer class="app-footer">
      <div class="footer-left">
        <span>Antigravity Account Switcher</span>
        <span>•</span>
        <span>Open Source Edition</span>
        <span>•</span>
        <span>v2.0</span>
      </div>
      <div class="footer-right">
        <span>Engineered by</span>
        <a href="https://ahmedishtiaquezarir.pro.bd/" target="_blank" rel="noopener noreferrer" class="dev-link">
          Ahmed Ishtiaque Zarir
          <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"></path><polyline points="15 3 21 3 21 9"></polyline><line x1="10" y1="14" x2="21" y2="3"></line></svg>
        </a>
      </div>
    </footer>
  </div>

  <!-- Token Guide Modal -->
  <div class="modal-backdrop" id="guideModal">
    <div class="modal-window">
      <div class="modal-header">
        <h3>Google OAuth Token Guide</h3>
        <button class="btn-ghost" id="closeGuideModalBtn">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
        </button>
      </div>
      <div class="modal-body">
        <div class="guide-tabs">
          <button class="guide-tab-btn active" data-tab="tab-capture">1. Session Capture (Easiest)</button>
          <button class="guide-tab-btn" data-tab="tab-playground">2. OAuth Playground</button>
          <button class="guide-tab-btn" data-tab="tab-gcloud">3. Google Cloud CLI</button>
        </div>

        <!-- Tab 1: Session Capture -->
        <div class="tab-pane active" id="tab-capture">
          <div class="guide-steps">
            <p><strong>Recommended Method: Zero manual token copying required!</strong></p>
            <ol>
              <li>Open the <strong>Antigravity Desktop App</strong> and log in to your Google Account.</li>
              <li>Once signed in, click the <strong>"Capture Active"</strong> button in this switcher.</li>
              <li>Enter a memorable alias (e.g., <em>Personal</em>, <em>Work</em>, <em>Quota Backup</em>).</li>
              <li>Click <strong>Save Account Profile</strong>.</li>
              <li>Antigravity Switcher instantly captures the active token, email, and avatar for 1-click switching anytime!</li>
            </ol>
          </div>
        </div>

        <!-- Tab 2: OAuth Playground -->
        <div class="tab-pane" id="tab-playground">
          <div class="guide-steps">
            <p>Generate a persistent offline refresh token directly via Google:</p>
            <ol>
              <li>Go to <a href="https://developers.google.com/oauthplayground" target="_blank" rel="noopener noreferrer" style="color: #FFFFFF; text-decoration: underline;">Google OAuth 2.0 Playground</a>.</li>
              <li>Click the <strong>Configuration Gear</strong> in the top-right corner.</li>
              <li>Check <strong>"Use your own OAuth credentials"</strong>.</li>
              <li>Paste Antigravity's OAuth Client ID:
                <div class="code-snippet-box">
                  <code id="snipClientId">Loading Client ID...</code>
                  <button class="copy-mini-btn" onclick="copyText('snipClientId')">Copy</button>
                </div>
              </li>
              <li>Paste Antigravity's OAuth Client Secret:
                <div class="code-snippet-box">
                  <code id="snipClientSecret">Loading Client Secret...</code>
                  <button class="copy-mini-btn" onclick="copyText('snipClientSecret')">Copy</button>
                </div>
              </li>
              <li>Under <strong>Step 1 Select & authorize APIs</strong>, scroll down to <em>Input your own scopes</em> and paste:
                <div class="code-snippet-box">
                  <code id="snipScopes">https://www.googleapis.com/auth/cloud-platform openid email profile</code>
                  <button class="copy-mini-btn" onclick="copyText('snipScopes')">Copy</button>
                </div>
              </li>
              <li>Click <strong>Authorize APIs</strong> and complete Google sign-in.</li>
              <li>Under <strong>Step 2</strong>, click <strong>Exchange authorization code for tokens</strong>.</li>
              <li>Copy the <code>refresh_token</code> value (starts with <code>1//...</code>) and paste it into the <strong>Add Account</strong> form.</li>
            </ol>
          </div>
        </div>

        <!-- Tab 3: Google Cloud CLI -->
        <div class="tab-pane" id="tab-gcloud">
          <div class="guide-steps">
            <p>For terminal and developer power users using the Google Cloud SDK:</p>
            <ol>
              <li>Run the login command with cloud-platform scopes:
                <div class="code-snippet-box">
                  <code id="snipGcloud">gcloud auth application-default login --scopes=https://www.googleapis.com/auth/cloud-platform,openid,email,profile</code>
                  <button class="copy-mini-btn" onclick="copyText('snipGcloud')">Copy</button>
                </div>
              </li>
              <li>After completing sign-in in your browser, open the generated credentials file:
                <div class="code-snippet-box">
                  <code id="snipGcloudPath">%APPDATA%\\gcloud\\application_default_credentials.json</code>
                  <button class="copy-mini-btn" onclick="copyText('snipGcloudPath')">Copy</button>
                </div>
              </li>
              <li>Copy the <code>refresh_token</code> property and paste it into <strong>Add Account</strong>.</li>
            </ol>
          </div>
        </div>
      </div>
      <div class="modal-footer">
        <button class="btn btn-primary" id="guideDoneBtn">Understood</button>
      </div>
    </div>
  </div>

  <!-- Capture Account Modal -->
  <div class="modal-backdrop" id="captureModal">
    <div class="modal-window">
      <div class="modal-header">
        <h3>Capture Active Session</h3>
        <button class="btn-ghost" id="closeCaptureModalBtn">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
        </button>
      </div>
      <div class="modal-body">
        <p style="font-size: 0.85rem; color: var(--text-muted); margin-bottom: 14px;">
          This will read your active Antigravity session and save its OAuth tokens and profile into your switcher pool.
        </p>
        <label style="font-size: 0.78rem; font-family: var(--font-mono); color: var(--text-dim);" for="captureAliasInput">
          Profile Alias (Optional):
        </label>
        <input type="text" id="captureAliasInput" class="input-field" placeholder="e.g. Work, Personal, Quota Tier">
      </div>
      <div class="modal-footer">
        <button class="btn btn-secondary" id="cancelCaptureBtn">Cancel</button>
        <button class="btn btn-primary" id="confirmCaptureBtn">Save Profile</button>
      </div>
    </div>
  </div>

  <!-- Add Account Modal -->
  <div class="modal-backdrop" id="addModal">
    <div class="modal-window">
      <div class="modal-header">
        <h3>Add Account with Refresh Token</h3>
        <button class="btn-ghost" id="closeAddModalBtn">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>
        </button>
      </div>
      <div class="modal-body">
        <div style="margin-bottom: 14px;">
          <label style="font-size: 0.78rem; font-family: var(--font-mono); color: var(--text-dim);" for="addEmailInput">
            Google Account Email *
          </label>
          <input type="email" id="addEmailInput" class="input-field" placeholder="developer@gmail.com" required>
        </div>

        <div style="margin-bottom: 14px;">
          <label style="font-size: 0.78rem; font-family: var(--font-mono); color: var(--text-dim);" for="addAliasInput">
            Account Alias (Optional)
          </label>
          <input type="text" id="addAliasInput" class="input-field" placeholder="e.g. Work Primary">
        </div>

        <div style="margin-bottom: 14px;">
          <label style="font-size: 0.78rem; font-family: var(--font-mono); color: var(--text-dim);" for="addRefreshTokenInput">
            Google OAuth Refresh Token *
          </label>
          <textarea id="addRefreshTokenInput" class="input-field" rows="3" placeholder="1//04..." style="resize: vertical; font-family: var(--font-mono); font-size: 0.8rem;" required></textarea>
        </div>
      </div>
      <div class="modal-footer">
        <button class="btn btn-secondary" id="cancelAddBtn">Cancel</button>
        <button class="btn btn-primary" id="confirmAddBtn">Add to Pool</button>
      </div>
    </div>
  </div>

  <!-- Toast Container -->
  <div class="toast-container" id="toastContainer"></div>

  <script>
{js_content}
  </script>
</body>
</html>
"""

with open(index_path, "w", encoding="utf-8") as f:
    f.write(html_template)

print(f"Generated complete static/index.html with inlined CSS/JS! Length: {len(html_template)}")
