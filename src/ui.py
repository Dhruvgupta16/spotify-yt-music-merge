DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Spotify &amp; YouTube Music Playlist Synchronizer</title>
  <style>
    :root {
      --bg: #090a0f;
      --surface-1: #111420;
      --surface-2: #171b2c;
      --surface-3: #1f253d;
      --surface-input: #0f121d;
      --border: #21273b;
      --border-focus: #1db954;
      --border-subtle: #191e2e;
      --text-main: #f1f5f9;
      --text-muted: #8490a7;
      --text-subtle: #556077;
      --spotify: #1db954;
      --spotify-hover: #1ed760;
      --youtube: #f03e3e;
      --youtube-hover: #fa5252;
      --amber: #f59e0b;
      --amber-bg: rgba(245, 158, 11, 0.08);
      --amber-border: rgba(245, 158, 11, 0.25);
      --green-bg: rgba(29, 185, 84, 0.08);
      --green-border: rgba(29, 185, 84, 0.25);
      --red-bg: rgba(240, 62, 62, 0.08);
      --red-border: rgba(240, 62, 62, 0.25);
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      background: var(--bg);
      color: var(--text-main);
      font-size: 13px;
      line-height: 1.5;
      user-select: text;
      overflow-x: hidden;
      font-feature-settings: "cv02", "cv03", "cv04", "cv11";
      -webkit-font-smoothing: antialiased;
    }

    ::selection {
      background: rgba(29, 185, 84, 0.25);
      color: #fff;
    }

    /* Custom Scrollbar */
    ::-webkit-scrollbar { width: 7px; height: 7px; }
    ::-webkit-scrollbar-track { background: var(--surface-input); }
    ::-webkit-scrollbar-thumb { background: var(--border); border-radius: 4px; }
    ::-webkit-scrollbar-thumb:hover { background: var(--surface-3); }

    .app-wrap {
      max-width: 1060px;
      margin: 0 auto;
      padding: 24px 28px 48px;
    }

    /* Header */
    .header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;
      padding-bottom: 18px;
      border-bottom: 1px solid var(--border);
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 14px;
    }
    .brand-icon {
      width: 40px;
      height: 40px;
      border-radius: 10px;
      background: var(--surface-2);
      border: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: center;
      color: var(--text-main);
      flex-shrink: 0;
    }
    .brand-icon svg { width: 22px; height: 22px; }
    .title {
      font-size: 18px;
      font-weight: 700;
      color: var(--text-main);
      letter-spacing: -0.02em;
    }
    .subtitle {
      font-size: 12px;
      color: var(--text-muted);
      margin-top: 1px;
    }

    /* Safety Guarantee Banner */
    .safety-banner {
      display: flex;
      align-items: center;
      gap: 10px;
      background: var(--green-bg);
      border: 1px solid var(--green-border);
      padding: 9px 14px;
      border-radius: 8px;
      font-size: 12px;
      color: #a7f3d0;
      margin-bottom: 20px;
    }
    .safety-banner svg {
      width: 16px;
      height: 16px;
      flex-shrink: 0;
      color: var(--spotify);
    }

    /* Account Status Grid */
    .accounts-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 14px;
      margin-bottom: 20px;
    }
    .account-card {
      background: var(--surface-1);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px 16px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.03);
    }
    .account-meta {
      display: flex;
      align-items: center;
      gap: 12px;
    }
    .service-badge {
      width: 32px;
      height: 32px;
      border-radius: 8px;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }
    .service-badge.sp { background: rgba(29, 185, 84, 0.12); color: var(--spotify); border: 1px solid rgba(29, 185, 84, 0.25); }
    .service-badge.yt { background: rgba(240, 62, 62, 0.12); color: var(--youtube); border: 1px solid rgba(240, 62, 62, 0.25); }
    .account-details { display: flex; flex-direction: column; }
    .account-title {
      font-size: 11px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--text-subtle);
    }
    .account-user {
      font-size: 13px;
      font-weight: 600;
      color: var(--text-main);
      display: flex;
      align-items: center;
      gap: 6px;
      margin-top: 1px;
    }
    .status-dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: var(--text-subtle);
      flex-shrink: 0;
    }
    .status-dot.active {
      background: var(--spotify);
      box-shadow: 0 0 6px rgba(29, 185, 84, 0.6);
    }

    /* Buttons */
    .btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      padding: 7px 14px;
      font-size: 12px;
      font-weight: 600;
      border-radius: 7px;
      border: 1px solid transparent;
      cursor: pointer;
      transition: background-color 0.15s ease, border-color 0.15s ease, opacity 0.15s ease;
      white-space: nowrap;
      text-decoration: none;
    }
    .btn:disabled {
      opacity: 0.55;
      cursor: not-allowed;
    }
    .btn svg { width: 14px; height: 14px; }
    .btn-sm {
      padding: 5px 11px;
      font-size: 11px;
      border-radius: 6px;
    }
    .btn-sm svg { width: 13px; height: 13px; }
    
    .btn-primary {
      background: var(--spotify);
      color: #050608;
      border-color: var(--spotify);
    }
    .btn-primary:hover:not(:disabled) {
      background: var(--spotify-hover);
    }

    .btn-yt {
      background: var(--youtube);
      color: #fff;
      border-color: var(--youtube);
    }
    .btn-yt:hover:not(:disabled) {
      background: var(--youtube-hover);
    }

    .btn-secondary {
      background: var(--surface-2);
      color: var(--text-main);
      border-color: var(--border);
    }
    .btn-secondary:hover:not(:disabled) {
      background: var(--surface-3);
      border-color: #2e3650;
    }

    .btn-action-primary {
      background: var(--spotify);
      color: #050608;
      font-size: 14px;
      font-weight: 700;
      padding: 12px 20px;
      border-radius: 9px;
      width: 100%;
      letter-spacing: -0.01em;
      box-shadow: 0 2px 10px rgba(29, 185, 84, 0.2);
    }
    .btn-action-primary:hover:not(:disabled) {
      background: var(--spotify-hover);
      box-shadow: 0 4px 14px rgba(29, 185, 84, 0.3);
    }

    /* Message Banner */
    .msg-banner {
      padding: 11px 15px;
      border-radius: 8px;
      font-size: 12px;
      margin-bottom: 20px;
      display: none;
      line-height: 1.45;
    }
    .msg-banner.error {
      background: var(--red-bg);
      border: 1px solid var(--red-border);
      color: #fca5a5;
    }
    .msg-banner.success {
      background: var(--green-bg);
      border: 1px solid var(--green-border);
      color: #a7f3d0;
    }

    /* Section Panels */
    .panel {
      background: var(--surface-1);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 20px 22px;
      margin-bottom: 20px;
      box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.02);
    }
    .panel-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;
    }
    .panel-title {
      font-size: 14px;
      font-weight: 700;
      color: var(--text-main);
      letter-spacing: -0.01em;
    }

    /* Mode Switcher Tabs */
    .mode-nav {
      display: flex;
      gap: 8px;
      margin-bottom: 18px;
      background: var(--surface-input);
      padding: 4px;
      border-radius: 9px;
      border: 1px solid var(--border);
    }
    .mode-tab-btn {
      flex: 1;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      padding: 8px 14px;
      font-size: 12px;
      font-weight: 600;
      color: var(--text-muted);
      background: transparent;
      border: none;
      border-radius: 7px;
      cursor: pointer;
      transition: all 0.15s ease;
      font-family: inherit;
    }
    .mode-tab-btn svg { width: 15px; height: 15px; }
    .mode-tab-btn.active {
      background: var(--surface-2);
      color: var(--text-main);
      box-shadow: 0 1px 4px rgba(0,0,0,0.3);
    }
    .mode-tab-btn:hover:not(.active) {
      color: var(--text-main);
    }

    .two-col-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 18px;
    }

    /* Form Controls */
    .form-group {
      margin-bottom: 12px;
    }
    .form-label {
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 11px;
      font-weight: 600;
      color: var(--text-muted);
      margin-bottom: 6px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }
    .badge-success {
      color: var(--spotify);
      font-weight: 600;
      text-transform: none;
      letter-spacing: normal;
    }
    input[type="text"], select {
      width: 100%;
      background: var(--surface-input);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 9px 12px;
      color: var(--text-main);
      font-size: 12px;
      outline: none;
      transition: border-color 0.15s ease, box-shadow 0.15s ease;
      font-family: inherit;
    }
    input[type="text"]:focus, select:focus {
      border-color: var(--border-focus);
      box-shadow: 0 0 0 1px var(--border-focus);
    }
    input[type="text"]::placeholder {
      color: var(--text-subtle);
    }
    select {
      cursor: pointer;
    }
    .input-row {
      display: flex;
      gap: 8px;
      margin-top: 8px;
      align-items: center;
    }

    /* Stats Grid */
    .stats-container {
      display: grid;
      grid-template-columns: repeat(5, 1fr);
      gap: 10px;
      margin-bottom: 18px;
    }
    .stat-box {
      background: var(--surface-input);
      border: 1px solid var(--border);
      border-radius: 9px;
      padding: 12px 10px;
      text-align: center;
    }
    .stat-number {
      font-size: 24px;
      font-weight: 800;
      color: var(--text-main);
      font-variant-numeric: tabular-nums;
      line-height: 1.1;
      margin-bottom: 3px;
    }
    .stat-label {
      font-size: 10px;
      font-weight: 600;
      color: var(--text-muted);
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }

    /* Tab Switcher & Filter */
    .table-toolbar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 10px;
      gap: 12px;
      flex-wrap: wrap;
    }
    .tab-pills {
      display: flex;
      gap: 6px;
      background: var(--surface-input);
      padding: 3px;
      border-radius: 8px;
      border: 1px solid var(--border);
    }
    .tab-pill {
      background: transparent;
      border: none;
      border-radius: 6px;
      padding: 6px 14px;
      font-size: 11px;
      font-weight: 600;
      color: var(--text-muted);
      cursor: pointer;
      transition: background-color 0.15s ease, color 0.15s ease;
      font-family: inherit;
    }
    .tab-pill.active {
      background: var(--surface-2);
      color: var(--text-main);
      box-shadow: 0 1px 3px rgba(0,0,0,0.3);
    }
    .search-input-wrap {
      position: relative;
      min-width: 240px;
    }
    .search-input-wrap svg {
      position: absolute;
      left: 10px;
      top: 50%;
      transform: translateY(-50%);
      width: 14px;
      height: 14px;
      color: var(--text-subtle);
      pointer-events: none;
    }
    .search-input-wrap input {
      padding-left: 32px;
      padding-top: 6px;
      padding-bottom: 6px;
      font-size: 11px;
    }

    /* Track Tables */
    .table-scroll {
      max-height: 250px;
      overflow-y: auto;
      border: 1px solid var(--border);
      border-radius: 8px;
      background: var(--surface-input);
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 12px;
      text-align: left;
    }
    th {
      background: var(--surface-2);
      padding: 8px 14px;
      font-weight: 600;
      color: var(--text-muted);
      position: sticky;
      top: 0;
      z-index: 5;
      border-bottom: 1px solid var(--border);
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }
    td {
      padding: 7px 14px;
      border-bottom: 1px solid var(--border-subtle);
      color: var(--text-main);
    }
    td.idx {
      width: 44px;
      color: var(--text-subtle);
      font-variant-numeric: tabular-nums;
    }
    td.title-cell {
      font-weight: 600;
    }
    td.artist-cell {
      color: var(--text-muted);
    }
    tr:hover td {
      background: rgba(255, 255, 255, 0.02);
    }

    /* Progress Bar */
    .progress-section {
      display: none;
      margin-top: 16px;
    }
    .progress-bar-bg {
      height: 6px;
      background: var(--surface-input);
      border-radius: 3px;
      overflow: hidden;
      margin-bottom: 8px;
      border: 1px solid var(--border);
    }
    .progress-bar-fill {
      height: 100%;
      background: var(--spotify);
      width: 0%;
      transition: width 0.25s ease;
    }
    .progress-status {
      font-size: 11px;
      color: var(--text-muted);
      text-align: center;
      font-variant-numeric: tabular-nums;
    }

    /* Logs Console */
    .logs-panel-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 10px;
    }
    .logs-console {
      background: #06070a;
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px 10px;
      height: 155px;
      overflow-y: auto;
      font-family: "SF Mono", "JetBrains Mono", Consolas, "Liberation Mono", Menlo, Courier, monospace;
      font-size: 11px;
      line-height: 1.5;
    }
    .log-row {
      display: flex;
      align-items: baseline;
      padding: 3px 6px;
      border-radius: 4px;
      margin-bottom: 1px;
      cursor: pointer;
      user-select: text;
      transition: background 0.12s ease;
    }
    .log-row:hover {
      background: rgba(255, 255, 255, 0.05);
    }
    .log-time {
      color: var(--text-subtle);
      margin-right: 8px;
      font-variant-numeric: tabular-nums;
      flex-shrink: 0;
    }
    .log-tag {
      font-size: 9px;
      font-weight: 700;
      padding: 1px 5px;
      border-radius: 3px;
      margin-right: 8px;
      flex-shrink: 0;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }
    .log-tag.info { background: rgba(56, 189, 248, 0.12); color: #38bdf8; }
    .log-tag.warning { background: rgba(245, 158, 11, 0.15); color: #fbbf24; }
    .log-tag.error { background: rgba(239, 68, 68, 0.15); color: #f87171; }
    .log-text {
      flex: 1;
      word-break: break-all;
      color: #94a3b8;
    }
    .log-row:hover .log-copy-pill {
      opacity: 1;
    }
    .log-copy-pill {
      opacity: 0;
      font-size: 10px;
      color: #38bdf8;
      margin-left: 8px;
      flex-shrink: 0;
      transition: opacity 0.15s ease;
    }

    /* Modal dialogs */
    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(0, 0, 0, 0.75);
      backdrop-filter: blur(2px);
      display: none;
      align-items: center;
      justify-content: center;
      z-index: 1000;
      padding: 24px;
    }
    .modal-window {
      background: var(--surface-1);
      border: 1px solid var(--border);
      border-radius: 12px;
      width: 100%;
      max-width: 740px;
      max-height: 85vh;
      display: flex;
      flex-direction: column;
      box-shadow: 0 16px 40px rgba(0, 0, 0, 0.6);
    }
    .modal-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 16px 20px;
      border-bottom: 1px solid var(--border);
    }
    .modal-title {
      font-size: 14px;
      font-weight: 700;
      color: var(--text-main);
    }
    .modal-btn-close {
      background: transparent;
      border: none;
      color: var(--text-muted);
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 4px;
      border-radius: 4px;
    }
    .modal-btn-close:hover {
      color: var(--text-main);
      background: var(--surface-2);
    }
    .modal-btn-close svg { width: 16px; height: 16px; }
    .modal-content {
      padding: 16px 20px;
      overflow-y: auto;
      flex: 1;
    }

    /* Merge Summary Card in Modal */
    .summary-card {
      background: var(--surface-input);
      border: 1px solid var(--border);
      border-radius: 9px;
      padding: 14px 16px;
      margin-bottom: 16px;
    }
    .summary-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 8px;
      font-size: 13px;
    }
    .summary-row:last-child { margin-bottom: 0; }
    .unresolved-alert {
      background: var(--amber-bg);
      border: 1px solid var(--amber-border);
      border-radius: 8px;
      padding: 12px 14px;
      margin-top: 14px;
    }
    .unresolved-alert-title {
      font-weight: 700;
      color: #fbbf24;
      font-size: 12px;
      display: flex;
      align-items: center;
      gap: 6px;
      margin-bottom: 8px;
    }
  </style>
</head>
<body>
  <div class="app-wrap">
    <!-- Header -->
    <header class="header">
      <div class="brand">
        <div class="brand-icon" style="background:transparent; border:none; padding:0; width:44px; height:44px;">
          <img src="data:image/png;base64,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" alt="Spotify to YT Music" style="width:44px; height:44px; border-radius:50%; display:block; box-shadow: 0 2px 8px rgba(0,0,0,0.4);">
        </div>
        <div>
          <h1 class="title">Spotify &amp; YouTube Music Synchronizer</h1>
          <p class="subtitle">Bidirectional playlist comparison, deduplication, and master merging</p>
        </div>
      </div>
    </header>

    <!-- Safety Guarantee -->
    <div class="safety-banner">
      <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
        <path stroke-linecap="round" stroke-linejoin="round" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"/>
      </svg>
      <span><strong>Strict Non-Destructive Mode:</strong> Your original playlists and existing library tracks will never be deleted, cleared, or modified.</span>
    </div>

    <!-- Integration Accounts Grid -->
    <div class="accounts-grid">
      <!-- Spotify Card -->
      <div class="account-card">
        <div class="account-meta">
          <div class="service-badge sp">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
              <path d="M12 0C5.373 0 0 5.373 0 12s5.373 12 12 12 12-5.373 12-12S18.627 0 12 0zm5.503 17.308c-.215.353-.676.467-1.028.25-2.817-1.722-6.363-2.112-10.54-1.157-.404.092-.81-.16-.902-.564-.092-.403.16-.81.564-.902 4.58-1.046 8.5-1.046 11.656 1.345.353.216.467.676.25 1.028zm1.47-3.266c-.27.44-.847.58-1.287.31-3.226-1.983-8.144-2.556-11.96-1.398-.498.152-1.03-.135-1.182-.634-.152-.499.135-1.03.634-1.182 4.364-1.325 9.775-.688 13.485 1.597.44.27.58.847.31 1.307zm.126-3.41c-3.868-2.296-10.25-2.508-13.938-1.388-.593.18-1.22-.163-1.4-.757-.18-.594.163-1.22.757-1.4 4.237-1.287 11.283-1.042 15.717 1.59.533.316.708 1.008.392 1.542-.316.533-1.008.708-1.542.392z"/>
            </svg>
          </div>
          <div class="account-details">
            <span class="account-title">Spotify Integration</span>
            <span class="account-user">
              <span class="status-dot" id="sp-dot"></span>
              <span id="sp-label">Not signed in</span>
            </span>
          </div>
        </div>
        <div id="sp-actions" style="display:flex; gap:6px;">
          <button class="btn btn-primary btn-sm" onclick="loginSpotify()">Sign In</button>
          <button class="btn btn-secondary btn-sm" onclick="importSpotifyFile()">
            <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12"/></svg>
            Import CSV
          </button>
        </div>
      </div>

      <!-- YouTube Music Card -->
      <div class="account-card">
        <div class="account-meta">
          <div class="service-badge yt">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
              <path d="M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z"/>
            </svg>
          </div>
          <div class="account-details">
            <span class="account-title">YouTube Music</span>
            <span class="account-user">
              <span class="status-dot" id="yt-dot"></span>
              <span id="yt-label">Checking session...</span>
            </span>
          </div>
        </div>
        <div id="yt-actions">
          <button class="btn btn-yt btn-sm" onclick="loginYouTube()">Sign In</button>
        </div>
      </div>
    </div>

    <!-- Alert Banner -->
    <div class="msg-banner" id="status-banner"></div>

    <!-- Step 1: Select Playlists -->
    <section class="panel">
      <div class="panel-header">
        <h2 class="panel-title">Step 1: Choose Workflow Mode</h2>
      </div>

      <!-- Mode Selector -->
      <div class="mode-nav">
        <button class="mode-tab-btn active" id="tab-mode-transfer" onclick="setAppMode('transfer')">
          <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z"/></svg>
          Direct Transfer (Spotify → YouTube Music)
        </button>
        <button class="mode-tab-btn" id="tab-mode-compare" onclick="setAppMode('compare')">
          <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M8 7h12m0 0l-4-4m4 4l-4 4m0 6H4m0 0l4 4m-4-4l4-4"/></svg>
          Compare &amp; Master Merge
        </button>
      </div>

      <div class="two-col-grid">
        <!-- Spotify Input Column -->
        <div>
          <div class="form-group">
            <label class="form-label">
              <span>Source: Spotify Playlist / Export</span>
              <span class="badge-success" id="sp-loaded-badge"></span>
            </label>
            <input type="text" id="sp-input" placeholder="Paste Spotify Playlist URL, or click Import CSV below...">
          </div>
          <div class="input-row">
            <button class="btn btn-secondary btn-sm" onclick="importSpotifyFile()">
              <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12"/></svg>
              Import CSV / JSON
            </button>
            <button class="btn btn-secondary btn-sm" onclick="browseSpotifySongs()">
              <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/><path stroke-linecap="round" stroke-linejoin="round" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"/></svg>
              Browse Songs
            </button>
          </div>
        </div>

        <!-- Target / Comparison Column (Dynamic by Mode) -->
        <div id="col-target-transfer">
          <div class="form-group">
            <label class="form-label">
              <span>Destination: YouTube Music Playlist Name</span>
            </label>
            <input type="text" id="direct-target-pl-name" placeholder="Name for your new YouTube playlist (e.g. Liked Songs)...">
          </div>
          <p style="font-size:11px; color:var(--text-subtle); margin-top:10px;">
            Creates a brand-new playlist on your YouTube Music account containing all matched songs from your Spotify list.
          </p>
        </div>

        <div id="col-target-compare" style="display:none;">
          <div class="form-group">
            <label class="form-label">
              <span>Compare With: YouTube Music Playlist</span>
              <span class="badge-success" id="yt-loaded-badge"></span>
            </label>
            <input type="text" id="yt-input" placeholder="Paste YouTube Music Playlist URL (public or unlisted)...">
          </div>
          <div class="input-row">
            <button class="btn btn-secondary btn-sm" onclick="browseYouTubeSongs()">
              <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/><path stroke-linecap="round" stroke-linejoin="round" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"/></svg>
              Browse Songs
            </button>
          </div>
        </div>
      </div>

      <!-- Action Buttons -->
      <div style="margin-top: 18px;" id="action-btn-transfer-wrap">
        <button class="btn btn-action-primary" onclick="startDirectTransfer()" id="btn-direct-transfer">
          <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" style="width:16px; height:16px;"><path stroke-linecap="round" stroke-linejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z"/></svg>
          Transfer Directly to YouTube Music
        </button>
      </div>

      <div style="margin-top: 18px; display:none;" id="action-btn-compare-wrap">
        <button class="btn btn-action-primary" onclick="startCompare()" id="btn-compare">
          <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" style="width:16px; height:16px;"><path stroke-linecap="round" stroke-linejoin="round" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/></svg>
          Compare Playlists
        </button>
      </div>

      <!-- Progress Section for Direct Transfer -->
      <div class="progress-section" id="direct-progress-box">
        <div class="progress-bar-bg">
          <div class="progress-bar-fill" id="direct-progress-fill"></div>
        </div>
        <div class="progress-status" id="direct-progress-text">Processing...</div>
      </div>
    </section>

    <!-- Step 2: Comparison Results (revealed dynamically) -->
    <section class="panel" id="result-box" style="display:none;">
      <div class="panel-header">
        <h2 class="panel-title">Step 2: Comparison Analysis</h2>
      </div>
      <div class="stats-container">
        <div class="stat-box">
          <div class="stat-number" id="stat-sp">0</div>
          <div class="stat-label">Spotify Songs</div>
        </div>
        <div class="stat-box">
          <div class="stat-number" id="stat-yt">0</div>
          <div class="stat-label">YouTube Songs</div>
        </div>
        <div class="stat-box">
          <div class="stat-number" id="stat-both" style="color:var(--spotify);">0</div>
          <div class="stat-label">In Both</div>
        </div>
        <div class="stat-box">
          <div class="stat-number" id="stat-missing-yt" style="color:var(--amber);">0</div>
          <div class="stat-label">Missing in YouTube</div>
        </div>
        <div class="stat-box">
          <div class="stat-number" id="stat-missing-sp" style="color:var(--amber);">0</div>
          <div class="stat-label">Missing in Spotify</div>
        </div>
      </div>

      <!-- Toolbar with Tab Pills and Live Filter -->
      <div class="table-toolbar">
        <div class="tab-pills">
          <button class="tab-pill active" id="tab-btn-sp" onclick="switchTab('sp')">
            Missing in YouTube Music (<span id="count-missing-yt">0</span>)
          </button>
          <button class="tab-pill" id="tab-btn-yt" onclick="switchTab('yt')">
            Missing in Spotify (<span id="count-missing-sp">0</span>)
          </button>
        </div>
        <div class="search-input-wrap">
          <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
            <path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/>
          </svg>
          <input type="text" id="missing-search" placeholder="Filter missing songs by title or artist..." oninput="filterMissingSongs()">
        </div>
      </div>

      <!-- Table: Spotify tracks missing in YouTube -->
      <div class="table-scroll" id="tab-content-sp">
        <table>
          <thead><tr><th class="idx">#</th><th>Song Title</th><th>Artist</th></tr></thead>
          <tbody id="tbody-sp"></tbody>
        </table>
      </div>

      <!-- Table: YouTube tracks missing in Spotify -->
      <div class="table-scroll" id="tab-content-yt" style="display:none;">
        <table>
          <thead><tr><th class="idx">#</th><th>Song Title</th><th>Artist</th></tr></thead>
          <tbody id="tbody-yt"></tbody>
        </table>
      </div>
    </section>

    <!-- Step 3: Choose Merge Action -->
    <section class="panel" id="merge-box" style="display:none;">
      <div class="panel-header">
        <h2 class="panel-title">Step 3: Synchronization &amp; Merge Action</h2>
      </div>

      <div class="two-col-grid" style="margin-bottom: 16px;">
        <div class="form-group">
          <label class="form-label">Merge Strategy</label>
          <select id="merge-direction" onchange="onMergeDirectionChange()">
            <option value="master_youtube" selected>★ Master Merged Playlist on YouTube Music (All Songs Combined)</option>
            <option value="to_youtube">Add Missing Songs Into YouTube Music Only</option>
            <option value="master_spotify">★ Master Merged Playlist on Spotify (All Songs Combined)</option>
            <option value="to_spotify">Add Missing Songs Into Spotify Only</option>
            <option value="both_ways">Bidirectional Sync (Make Both Libraries Identical)</option>
          </select>
        </div>
        <div class="form-group">
          <label class="form-label">Target Mode</label>
          <select id="merge-mode" onchange="toggleNewPlaylistFields()">
            <option value="new">Create Brand New Playlist (Recommended &amp; 100% Non-destructive)</option>
            <option value="existing">Append Directly into Current Selected Playlist</option>
          </select>
        </div>
      </div>

      <div class="form-group" id="new-playlist-fields">
        <label class="form-label">Playlist Name</label>
        <input type="text" id="new-pl-name" value="Master Merged Playlist">
      </div>

      <button class="btn btn-action-primary" onclick="startMerge()" id="btn-merge">
        <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" style="width:16px; height:16px;"><path stroke-linecap="round" stroke-linejoin="round" d="M13 10V3L4 14h7v7l9-11h-7z"/></svg>
        Execute Merge
      </button>

      <div class="progress-section" id="progress-box">
        <div class="progress-bar-bg">
          <div class="progress-bar-fill" id="progress-fill"></div>
        </div>
        <div class="progress-status" id="progress-text">Processing...</div>
      </div>
    </section>

    <!-- Activity Console -->
    <section class="panel">
      <div class="logs-panel-header">
        <div style="display:flex; align-items:center; gap:8px;">
          <h2 class="panel-title">Live Activity Log</h2>
          <span style="font-size:11px; color:var(--text-subtle); font-variant-numeric:tabular-nums;" id="log-count">0 entries</span>
        </div>
        <div style="display:flex; gap:6px;">
          <button class="btn btn-secondary btn-sm" onclick="copyLogs()">
            <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"/></svg>
            Copy All
          </button>
          <button class="btn btn-secondary btn-sm" onclick="clearLogsUI()">
            <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"/></svg>
            Clear
          </button>
        </div>
      </div>
      <div class="logs-console" id="logs-console"></div>
    </section>
  </div>

  <!-- Browse Songs Modal -->
  <div class="modal-backdrop" id="browse-modal">
    <div class="modal-window">
      <div class="modal-header">
        <h3 class="modal-title" id="browse-modal-title">Playlist Songs</h3>
        <button class="modal-btn-close" onclick="closeBrowseModal()">
          <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"/></svg>
        </button>
      </div>
      <div class="modal-content">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; gap:10px; flex-wrap:wrap;">
          <div class="search-input-wrap" style="flex:1;">
            <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg>
            <input type="text" id="browse-search" placeholder="Search playlist songs..." oninput="renderBrowseSongs()">
          </div>
          <div style="display:flex; align-items:center; gap:8px;">
            <label style="font-size:11px; color:var(--text-muted);">Sort by:</label>
            <select id="browse-sort" onchange="renderBrowseSongs()" style="padding:6px 10px; font-size:11px; width:auto;">
              <option value="original">Original Order (As Stored)</option>
              <option value="reverse">Reverse Order (Newest First)</option>
              <option value="title_asc">Title (A → Z)</option>
              <option value="title_desc">Title (Z → A)</option>
              <option value="artist_asc">Artist (A → Z)</option>
              <option value="artist_desc">Artist (Z → A)</option>
            </select>
          </div>
        </div>
        <div style="margin-bottom:8px; font-size:11px; color:var(--text-muted); display:flex; justify-content:space-between;" id="browse-modal-summary"></div>
        <div class="table-scroll" style="max-height:50vh;">
          <table>
            <thead><tr><th class="idx">#</th><th>Song Title</th><th>Artist</th></tr></thead>
            <tbody id="browse-modal-tbody"></tbody>
          </table>
        </div>
      </div>
    </div>
  </div>

  <!-- Merge Completion & Unmerged Songs Summary Modal -->
  <div class="modal-backdrop" id="summary-modal">
    <div class="modal-window" style="max-width:620px;">
      <div class="modal-header">
        <h3 class="modal-title" id="summary-modal-title">Merge Operation Complete</h3>
        <button class="modal-btn-close" onclick="closeSummaryModal()">
          <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12"/></svg>
        </button>
      </div>
      <div class="modal-content">
        <div class="summary-card">
          <div class="summary-row">
            <span style="color:var(--text-muted);">Target Playlist</span>
            <strong id="summary-pl-name" style="color:var(--text-main);">-</strong>
          </div>
          <div class="summary-row">
            <span style="color:var(--text-muted);">Total Tracks in Target Playlist</span>
            <strong id="summary-total-tracks" style="font-variant-numeric:tabular-nums; color:var(--text-main);">-</strong>
          </div>
          <div class="summary-row">
            <span style="color:var(--text-muted);">Songs Added in This Run</span>
            <strong id="summary-added-count" style="font-variant-numeric:tabular-nums; color:var(--spotify);">-</strong>
          </div>
          <div class="summary-row">
            <span style="color:var(--text-muted);">Destination Platform</span>
            <span id="summary-platform" style="font-weight:600;">-</span>
          </div>
        </div>

        <div id="unmerged-section" style="display:none;" class="unresolved-alert">
          <div class="unresolved-alert-title">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"/></svg>
            <span id="unmerged-count-label">0 Songs Could Not Be Matched</span>
          </div>
          <p style="font-size:11px; color:#cbd5e1; margin-bottom:10px;">
            The following songs could not be resolved on the destination catalog (or have restricted licensing in this region):
          </p>
          <div class="table-scroll" style="max-height:160px;">
            <table>
              <thead><tr><th class="idx">#</th><th>Song Title</th><th>Artist</th></tr></thead>
              <tbody id="unmerged-tbody"></tbody>
            </table>
          </div>
          <div style="margin-top:10px; display:flex; justify-content:flex-end;">
            <button class="btn btn-secondary btn-sm" onclick="copyUnmergedSongs()">Copy Unmatched List</button>
          </div>
        </div>

        <div style="margin-top:20px; display:flex; justify-content:flex-end;">
          <button class="btn btn-primary btn-sm" onclick="closeSummaryModal()" style="padding:8px 18px; font-size:12px;">Close</button>
        </div>
      </div>
    </div>
  </div>

  <script>
    let comparisonData = null;
    let lastSummaryData = null;

    window.addEventListener('pywebviewready', function() {
      refreshAuthState();
      fetchLogs();
      setInterval(fetchLogs, 1500);
    });

    function showBanner(text, isError) {
      const b = document.getElementById('status-banner');
      b.style.display = 'block';
      b.className = 'msg-banner ' + (isError ? 'error' : 'success');
      b.innerText = text;
      setTimeout(() => { b.style.display = 'none'; }, 8000);
    }

    function refreshAuthState() {
      pywebview.api.get_auth_state().then(state => {
        const spDot = document.getElementById('sp-dot');
        const spLbl = document.getElementById('sp-label');
        const spAct = document.getElementById('sp-actions');
        if (state.spotify_authenticated) {
          spDot.className = 'status-dot active';
          spLbl.innerText = state.spotify_user;
          spAct.innerHTML = `
            <button class="btn btn-secondary btn-sm" onclick="disconnectSpotify()">Sign Out</button>
            <button class="btn btn-secondary btn-sm" onclick="importSpotifyFile()">
              <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12"/></svg>
              Import CSV
            </button>
          `;
        } else {
          spDot.className = 'status-dot';
          spLbl.innerText = 'Not signed in';
          spAct.innerHTML = `
            <button class="btn btn-primary btn-sm" onclick="loginSpotify()">Sign In</button>
            <button class="btn btn-secondary btn-sm" onclick="importSpotifyFile()">
              <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12"/></svg>
              Import CSV
            </button>
          `;
        }

        const ytDot = document.getElementById('yt-dot');
        const ytLbl = document.getElementById('yt-label');
        const ytAct = document.getElementById('yt-actions');
        if (state.youtube_authenticated) {
          ytDot.className = 'status-dot active';
          ytLbl.innerText = state.youtube_user;
          ytAct.innerHTML = '<button class="btn btn-secondary btn-sm" onclick="disconnectYouTube()">Sign Out</button>';
        } else {
          ytDot.className = 'status-dot';
          ytLbl.innerText = 'Not signed in';
          ytAct.innerHTML = '<button class="btn btn-yt btn-sm" onclick="loginYouTube()">Sign In</button>';
        }
      });
    }

    function loginSpotify() {
      showBanner('Opening Spotify sign-in window...', false);
      pywebview.api.login_spotify();
    }

    function disconnectSpotify() {
      pywebview.api.disconnect_spotify().then(() => {
        refreshAuthState();
        showBanner('Signed out of Spotify.', false);
      });
    }

    let currentAppMode = 'transfer';

    function setAppMode(mode) {
      currentAppMode = mode;
      const btnTransfer = document.getElementById('tab-mode-transfer');
      const btnCompare = document.getElementById('tab-mode-compare');
      const colTransfer = document.getElementById('col-target-transfer');
      const colCompare = document.getElementById('col-target-compare');
      const actTransfer = document.getElementById('action-btn-transfer-wrap');
      const actCompare = document.getElementById('action-btn-compare-wrap');
      const resBox = document.getElementById('result-box');
      const mergeBox = document.getElementById('merge-box');

      if (mode === 'transfer') {
        btnTransfer.className = 'mode-tab-btn active';
        btnCompare.className = 'mode-tab-btn';
        colTransfer.style.display = 'block';
        colCompare.style.display = 'none';
        actTransfer.style.display = 'block';
        actCompare.style.display = 'none';
        resBox.style.display = 'none';
        mergeBox.style.display = 'none';
      } else {
        btnTransfer.className = 'mode-tab-btn';
        btnCompare.className = 'mode-tab-btn active';
        colTransfer.style.display = 'none';
        colCompare.style.display = 'block';
        actTransfer.style.display = 'none';
        actCompare.style.display = 'block';
        if (comparisonData) {
          resBox.style.display = 'block';
          mergeBox.style.display = 'block';
        }
      }
    }

    function startDirectTransfer() {
      const sp = document.getElementById('sp-input').value.trim();
      if (!sp && !document.getElementById('sp-loaded-badge').innerText) {
        showBanner('Please provide a Spotify playlist link or import a CSV/JSON file.', true);
        return;
      }
      const targetName = document.getElementById('direct-target-pl-name').value.trim();
      const btn = document.getElementById('btn-direct-transfer');
      btn.disabled = true;

      const pBox = document.getElementById('direct-progress-box');
      pBox.style.display = 'block';
      document.getElementById('direct-progress-fill').style.width = '5%';
      document.getElementById('direct-progress-text').innerText = 'Initializing direct transfer...';

      showBanner('Starting direct transfer to YouTube Music...', false);
      pywebview.api.start_direct_transfer(sp, targetName);
    }

    function importSpotifyFile() {
      showBanner('Opening file browser to select CSV or JSON export...', false);
      pywebview.api.import_spotify_file().then(res => {
        if (res.status === 'ok') {
          document.getElementById('sp-input').value = res.filename;
          document.getElementById('sp-loaded-badge').innerText = '✓ ' + res.count + ' songs';
          const defaultName = (res.filename || '').replace(/\.[^/.]+$/, '').replace(/_/g, ' ');
          const directTarget = document.getElementById('direct-target-pl-name');
          if (directTarget && !directTarget.value) {
            directTarget.value = defaultName + ' (' + res.count + ' Songs)';
          }
          showBanner(`Successfully loaded ${res.count} tracks from ${res.filename}!`, false);
        } else if (res.status === 'error') {
          showBanner(res.message, true);
        }
      });
    }

    function browseSpotifySongs() {
      const val = document.getElementById('sp-input').value.trim();
      showBanner('Loading Spotify songs for browsing...', false);
      pywebview.api.preview_spotify_tracks(val).then(res => {
        if (res.status === 'ok') {
          openBrowseModal('Spotify: ' + (res.name || 'Playlist Tracks'), res.count, res.tracks);
        } else {
          showBanner(res.message, true);
        }
      });
    }

    function browseYouTubeSongs() {
      const val = document.getElementById('yt-input').value.trim();
      if (!val) {
        showBanner('Please paste a YouTube Music playlist link first.', true);
        return;
      }
      showBanner('Loading YouTube Music songs for browsing...', false);
      pywebview.api.preview_youtube_tracks(val).then(res => {
        if (res.status === 'ok') {
          openBrowseModal('YouTube Music: Playlist Tracks', res.count, res.tracks);
        } else {
          showBanner(res.message, true);
        }
      });
    }

    let currentBrowseSongs = [];

    function openBrowseModal(title, count, tracks) {
      document.getElementById('browse-modal-title').innerText = title;
      currentBrowseSongs = tracks || [];
      document.getElementById('browse-search').value = '';
      document.getElementById('browse-sort').value = 'original';
      renderBrowseSongs();
      document.getElementById('browse-modal').style.display = 'flex';
    }

    function renderBrowseSongs() {
      const q = (document.getElementById('browse-search').value || '').trim().toLowerCase();
      const sort = document.getElementById('browse-sort').value;
      
      let filtered = currentBrowseSongs.map((t, idx) => ({ ...t, _orig_idx: idx + 1 }));

      if (q) {
        filtered = filtered.filter(t => 
          (t.name || '').toLowerCase().includes(q) || 
          (t.artist || '').toLowerCase().includes(q)
        );
      }

      if (sort === 'reverse') {
        filtered.reverse();
      } else if (sort === 'title_asc') {
        filtered.sort((a, b) => (a.name || '').localeCompare(b.name || ''));
      } else if (sort === 'title_desc') {
        filtered.sort((a, b) => (b.name || '').localeCompare(a.name || ''));
      } else if (sort === 'artist_asc') {
        filtered.sort((a, b) => (a.artist || '').localeCompare(b.artist || ''));
      } else if (sort === 'artist_desc') {
        filtered.sort((a, b) => (b.artist || '').localeCompare(a.artist || ''));
      }

      document.getElementById('browse-modal-summary').innerHTML = 
        `<span>Showing <strong>${filtered.length}</strong> of ${currentBrowseSongs.length} tracks</span>` +
        (q ? `<span>Filtered by: "<em>${escapeHtml(q)}</em>"</span>` : '');

      const tbody = document.getElementById('browse-modal-tbody');
      if (!filtered.length) {
        tbody.innerHTML = '<tr><td colspan="3" style="text-align:center; color:#666; padding:18px;">No songs match your search filter.</td></tr>';
        return;
      }

      tbody.innerHTML = filtered.map((t) =>
        `<tr><td class="idx">${t._orig_idx}</td><td class="title-cell">${escapeHtml(t.name)}</td><td class="artist-cell">${escapeHtml(t.artist)}</td></tr>`
      ).join('');
    }

    function closeBrowseModal() {
      document.getElementById('browse-modal').style.display = 'none';
    }

    function updatePlaylistNameSuggestion() {
      if (!comparisonData) return;
      const dir = document.getElementById('merge-direction').value;
      const nameInput = document.getElementById('new-pl-name');
      const estimatedMaster = comparisonData.both_count + (comparisonData.only_in_spotify ? comparisonData.only_in_spotify.length : 0) + (comparisonData.only_in_yt ? comparisonData.only_in_yt.length : 0);

      if (dir === 'master_youtube') {
        nameInput.value = `Master Merged Playlist (${estimatedMaster} Songs)`;
      } else if (dir === 'master_spotify') {
        nameInput.value = `Master Merged Playlist (${estimatedMaster} Songs)`;
      } else if (dir === 'to_youtube') {
        const count = comparisonData.only_in_spotify ? comparisonData.only_in_spotify.length : 0;
        nameInput.value = `Spotify to YouTube Music (${count} Songs)`;
      } else if (dir === 'to_spotify') {
        const count = comparisonData.only_in_yt ? comparisonData.only_in_yt.length : 0;
        nameInput.value = `YouTube to Spotify (${count} Songs)`;
      } else {
        nameInput.value = `Synchronized Playlist (${estimatedMaster} Songs)`;
      }
    }

    function onMergeDirectionChange() {
      updatePlaylistNameSuggestion();
    }

    function loginYouTube() {
      showBanner('Opening YouTube Music in popup window... Log in and your session will be auto-saved!', false);
      pywebview.api.login_youtube();
    }

    function disconnectYouTube() {
      pywebview.api.disconnect_youtube().then(() => {
        refreshAuthState();
        showBanner('Signed out of YouTube Music.', false);
      });
    }

    window.onAuthComplete = function(platform, ok, msg) {
      showBanner(msg, !ok);
      refreshAuthState();
    };

    function toggleNewPlaylistFields() {
      const mode = document.getElementById('merge-mode').value;
      document.getElementById('new-playlist-fields').style.display = (mode === 'new') ? 'block' : 'none';
    }

    function startCompare() {
      const sp = document.getElementById('sp-input').value.trim();
      const yt = document.getElementById('yt-input').value.trim();
      if (!sp && !document.getElementById('sp-loaded-badge').innerText) {
        showBanner('Please provide a Spotify playlist link or import a CSV/JSON file.', true);
        return;
      }
      if (!yt) {
        showBanner('Please provide a YouTube Music playlist link.', true);
        return;
      }
      const btn = document.getElementById('btn-compare');
      btn.disabled = true;
      btn.innerText = 'Comparing Playlists...';
      showBanner('Comparing playlists and identifying unique tracks...', false);
      pywebview.api.compare_playlists(sp, yt);
    }

    window.onCompareSuccess = function(data) {
      comparisonData = data;
      document.getElementById('btn-compare').disabled = false;
      document.getElementById('btn-compare').innerHTML = `
        <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" style="width:16px; height:16px;"><path stroke-linecap="round" stroke-linejoin="round" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/></svg>
        Compare Playlists
      `;

      document.getElementById('stat-sp').innerText = data.spotify_count;
      document.getElementById('stat-yt').innerText = data.yt_count;
      document.getElementById('stat-both').innerText = data.both_count;
      document.getElementById('stat-missing-yt').innerText = data.only_in_spotify.length;
      document.getElementById('stat-missing-sp').innerText = data.only_in_yt.length;

      document.getElementById('count-missing-yt').innerText = data.only_in_spotify.length;
      document.getElementById('count-missing-sp').innerText = data.only_in_yt.length;

      updatePlaylistNameSuggestion();

      document.getElementById('missing-search').value = '';
      filterMissingSongs();

      document.getElementById('result-box').style.display = 'block';
      document.getElementById('merge-box').style.display = 'block';
      showBanner('Playlist comparison complete!', false);
    };

    window.onCompareError = function(err) {
      document.getElementById('btn-compare').disabled = false;
      document.getElementById('btn-compare').innerHTML = `
        <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" style="width:16px; height:16px;"><path stroke-linecap="round" stroke-linejoin="round" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/></svg>
        Compare Playlists
      `;
      showBanner('Comparison failed: ' + err, true);
    };

    function switchTab(tab) {
      document.getElementById('tab-btn-sp').className = 'tab-pill' + (tab === 'sp' ? ' active' : '');
      document.getElementById('tab-btn-yt').className = 'tab-pill' + (tab === 'yt' ? ' active' : '');
      document.getElementById('tab-content-sp').style.display = tab === 'sp' ? 'block' : 'none';
      document.getElementById('tab-content-yt').style.display = tab === 'yt' ? 'block' : 'none';
      filterMissingSongs();
    }

    function filterMissingSongs() {
      if (!comparisonData) return;
      const q = (document.getElementById('missing-search').value || '').trim().toLowerCase();

      // Filter Spotify missing in YouTube
      const tbodySp = document.getElementById('tbody-sp');
      let spList = comparisonData.only_in_spotify || [];
      if (q) {
        spList = spList.filter(t => (t.name || '').toLowerCase().includes(q) || (t.artist || '').toLowerCase().includes(q) || (t.artists && t.artists.join(' ').toLowerCase().includes(q)));
      }
      tbodySp.innerHTML = spList.length ? spList.map((t, i) => {
        const artist = t.artist || (t.artists ? t.artists.join(', ') : '');
        return `<tr><td class="idx">${i+1}</td><td class="title-cell">${escapeHtml(t.name)}</td><td class="artist-cell">${escapeHtml(artist)}</td></tr>`;
      }).join('') : `<tr><td colspan="3" style="text-align:center; color:#556077; padding:16px;">${q ? 'No songs match your search.' : 'All Spotify songs are already present in YouTube Music.'}</td></tr>`;

      // Filter YouTube missing in Spotify
      const tbodyYt = document.getElementById('tbody-yt');
      let ytList = comparisonData.only_in_yt || [];
      if (q) {
        ytList = ytList.filter(t => (t.title || '').toLowerCase().includes(q) || (t.artist || '').toLowerCase().includes(q) || (t.artists && JSON.stringify(t.artists).toLowerCase().includes(q)));
      }
      tbodyYt.innerHTML = ytList.length ? ytList.map((t, i) => {
        let artist = t.artist || '';
        if (!artist && t.artists) {
          artist = t.artists.map(a => typeof a === 'object' ? a.name : a).join(', ');
        }
        return `<tr><td class="idx">${i+1}</td><td class="title-cell">${escapeHtml(t.title)}</td><td class="artist-cell">${escapeHtml(artist)}</td></tr>`;
      }).join('') : `<tr><td colspan="3" style="text-align:center; color:#556077; padding:16px;">${q ? 'No songs match your search.' : 'All YouTube Music songs are already present in Spotify.'}</td></tr>`;
    }

    function startMerge() {
      const dir = document.getElementById('merge-direction').value;
      const mode = document.getElementById('merge-mode').value;
      const name = document.getElementById('new-pl-name').value;

      document.getElementById('btn-merge').disabled = true;
      document.getElementById('progress-box').style.display = 'block';
      document.getElementById('progress-fill').style.width = '5%';
      document.getElementById('progress-text').innerText = 'Starting non-destructive merge...';

      pywebview.api.start_merge(dir, mode, name, null);
    }

    window.onProgressUpdate = function(pct, total, text) {
      const fill1 = document.getElementById('progress-fill');
      const text1 = document.getElementById('progress-text');
      if (fill1) fill1.style.width = pct + '%';
      if (text1) text1.innerText = text;

      const fill2 = document.getElementById('direct-progress-fill');
      const text2 = document.getElementById('direct-progress-text');
      if (fill2) fill2.style.width = pct + '%';
      if (text2) text2.innerText = text;
    };

    window.onMergeSuccess = function(summary) {
      document.getElementById('btn-merge').disabled = false;
      const dtBtn = document.getElementById('btn-direct-transfer');
      if (dtBtn) dtBtn.disabled = false;
      document.getElementById('progress-fill').style.width = '100%';
      document.getElementById('progress-text').innerText = 'Merge complete!';

      lastSummaryData = summary;
      if (typeof summary === 'object' && summary !== null) {
        document.getElementById('summary-pl-name').innerText = summary.playlist_title || 'Merged Playlist';
        document.getElementById('summary-total-tracks').innerText = summary.total_tracks || summary.added_count;
        document.getElementById('summary-added-count').innerText = summary.added_count + ' tracks';
        document.getElementById('summary-platform').innerText = summary.destination || 'YouTube Music';

        const unmergedSec = document.getElementById('unmerged-section');
        const unmergedList = summary.unresolved_tracks || [];
        if (unmergedList.length > 0) {
          unmergedSec.style.display = 'block';
          document.getElementById('unmerged-count-label').innerText = `${unmergedList.length} Songs Could Not Be Matched on ${summary.destination}`;
          const tbody = document.getElementById('unmerged-tbody');
          tbody.innerHTML = unmergedList.map((t, idx) => `
            <tr>
              <td class="idx">${idx + 1}</td>
              <td class="title-cell">${escapeHtml(t.title)}</td>
              <td class="artist-cell">${escapeHtml(t.artists)}</td>
            </tr>
          `).join('');
        } else {
          unmergedSec.style.display = 'none';
        }
        document.getElementById('summary-modal').style.display = 'flex';
      } else {
        showBanner(summary || 'Merge finished successfully!', false);
      }
    };

    function closeSummaryModal() {
      document.getElementById('summary-modal').style.display = 'none';
    }

    function copyUnmergedSongs() {
      if (!lastSummaryData || !lastSummaryData.unresolved_tracks) return;
      const lines = lastSummaryData.unresolved_tracks.map((t, i) => `${i + 1}. ${t.title} - ${t.artists}`);
      const text = lines.join('\\n');
      navigator.clipboard.writeText(text).catch(() => {});
      if (window.pywebview && pywebview.api && pywebview.api.copy_single_log) {
        pywebview.api.copy_single_log(text);
      }
      showBanner(`Copied ${lines.length} unmerged songs to clipboard!`, false);
    }

    window.onMergeError = function(err) {
      document.getElementById('btn-merge').disabled = false;
      showBanner('Merge failed: ' + err, true);
    };

    let lastLogCount = 0;
    function fetchLogs() {
      pywebview.api.get_logs().then(logs => {
        const c = document.getElementById('logs-console');
        document.getElementById('log-count').innerText = logs.length + ' entries';
        if (logs.length === lastLogCount) return;
        lastLogCount = logs.length;

        const isAtBottom = (c.scrollTop + c.clientHeight >= c.scrollHeight - 35);
        c.innerHTML = logs.map(l => {
          let lvl = 'info';
          if (l.includes('[ERROR]')) lvl = 'error';
          else if (l.includes('[WARNING]')) lvl = 'warning';

          // Extract timestamp if present [YYYY-MM-DD HH:MM:SS]
          const m = l.match(/^\\[([^\\]]+)\\]\\s*\\[(\\w+)\\]\\s*(.*)$/);
          if (m) {
            const timePart = m[1].split(' ').pop();
            const tag = m[2];
            const msg = m[3];
            return `<div class="log-row" onclick="copyLogLine(this, event)" title="Click to copy log line">` +
                   `<span class="log-time">${escapeHtml(timePart)}</span>` +
                   `<span class="log-tag ${lvl}">${escapeHtml(tag)}</span>` +
                   `<span class="log-text">${escapeHtml(msg)}</span>` +
                   `<span class="log-copy-pill">Copy</span>` +
                   `</div>`;
          }

          return `<div class="log-row" onclick="copyLogLine(this, event)" title="Click to copy log line">` +
                 `<span class="log-tag ${lvl}">${lvl}</span>` +
                 `<span class="log-text">${escapeHtml(l)}</span>` +
                 `<span class="log-copy-pill">Copy</span>` +
                 `</div>`;
        }).join('');

        if (isAtBottom) {
          c.scrollTop = c.scrollHeight;
        }
      });
    }

    function copyLogLine(el, e) {
      const textEl = el.querySelector('.log-text');
      const text = textEl ? textEl.innerText : el.innerText;
      const act = el.querySelector('.log-copy-pill');
      navigator.clipboard.writeText(text).catch(() => {});
      if (window.pywebview && pywebview.api && pywebview.api.copy_single_log) {
        pywebview.api.copy_single_log(text);
      }
      if (act) {
        act.innerText = '✓ Copied';
        act.style.color = '#10b981';
        act.style.opacity = '1';
        setTimeout(() => {
          act.innerText = 'Copy';
          act.style.color = '#38bdf8';
          act.style.opacity = '';
        }, 1500);
      }
    }

    function copyLogs() {
      pywebview.api.copy_logs().then(res => {
        showBanner('Copied all ' + res.count + ' log entries to clipboard!', false);
      });
    }

    function clearLogsUI() {
      pywebview.api.clear_all_logs().then(() => {
        document.getElementById('logs-console').innerText = '';
        document.getElementById('log-count').innerText = '0 entries';
        showBanner('Logs cleared.', false);
      });
    }

    function escapeHtml(str) {
      if (!str) return '';
      return String(str).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
    }
  </script>
</body>
</html>
"""
