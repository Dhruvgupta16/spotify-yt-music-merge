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
        <div class="brand-icon">
          <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2">
            <path stroke-linecap="round" stroke-linejoin="round" d="M8 7h12m0 0l-4-4m4 4l-4 4m0 6H4m0 0l4 4m-4-4l4-4"/>
          </svg>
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
        <h2 class="panel-title">Step 1: Select Source &amp; Target Playlists</h2>
      </div>
      <div class="two-col-grid">
        <!-- Spotify Input Column -->
        <div>
          <div class="form-group">
            <label class="form-label">
              <span>Spotify Playlist / Export</span>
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

        <!-- YouTube Music Input Column -->
        <div>
          <div class="form-group">
            <label class="form-label">
              <span>YouTube Music Playlist</span>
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

      <div style="margin-top: 18px;">
        <button class="btn btn-action-primary" onclick="startCompare()" id="btn-compare">
          <svg fill="none" viewBox="0 0 24 24" stroke="currentColor" stroke-width="2" style="width:16px; height:16px;"><path stroke-linecap="round" stroke-linejoin="round" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/></svg>
          Compare Playlists
        </button>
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

    function importSpotifyFile() {
      showBanner('Opening file browser to select CSV or JSON export...', false);
      pywebview.api.import_spotify_file().then(res => {
        if (res.status === 'ok') {
          document.getElementById('sp-input').value = res.filename;
          document.getElementById('sp-loaded-badge').innerText = '✓ ' + res.count + ' songs';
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
      document.getElementById('progress-fill').style.width = pct + '%';
      document.getElementById('progress-text').innerText = text;
    };

    window.onMergeSuccess = function(summary) {
      document.getElementById('btn-merge').disabled = false;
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
