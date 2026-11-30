DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Spotify to YouTube Music Syncer</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
  body { background: #0c0c12; color: #f0f0f5; min-height: 100vh; display: flex; flex-direction: column; align-items: center; justify-content: flex-start; padding: 18px 16px; }
  .card { background: #161624; border: 1px solid #28283c; border-radius: 16px; width: 100%; max-width: 740px; padding: 22px 26px; box-shadow: 0 16px 40px rgba(0,0,0,0.6); position: relative; }
  
  .header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 18px; }
  .header-left { display: flex; align-items: center; gap: 12px; }
  .logo-box { width: 42px; height: 42px; border-radius: 10px; background: linear-gradient(135deg, #1DB954 0%, #FF0000 100%); display: flex; align-items: center; justify-content: center; font-size: 20px; box-shadow: 0 4px 12px rgba(29, 185, 84, 0.25); }
  h1 { font-size: 19px; font-weight: 700; color: #fff; letter-spacing: -0.3px; }
  .subtitle { color: #8e8ea0; font-size: 12px; margin-top: 2px; }

  /* Auth status header pill */
  .auth-pill { display: flex; align-items: center; gap: 8px; background: #1d1d2e; border: 1px solid #32324a; padding: 6px 14px; border-radius: 20px; font-size: 12px; font-weight: 600; cursor: pointer; transition: all 0.2s; }
  .auth-pill:hover { border-color: #484866; transform: translateY(-1px); }
  .auth-dot { width: 10px; height: 10px; border-radius: 50%; background: #ff3b30; }
  .auth-dot.connected { background: #34c759; box-shadow: 0 0 8px #34c759; }

  /* Tabs */
  .tab-nav { display: flex; gap: 8px; margin-bottom: 16px; border-bottom: 1px solid #262638; padding-bottom: 10px; }
  .tab-btn { background: transparent; border: none; color: #8e8ea0; font-size: 13px; font-weight: 600; padding: 7px 14px; border-radius: 8px; cursor: pointer; transition: all 0.2s; }
  .tab-btn:hover { color: #fff; background: #1c1c2a; }
  .tab-btn.active { color: #fff; background: #222234; border: 1px solid #33334c; }

  /* Sections */
  .section-box { background: #1a1a2a; border: 1px solid #2b2b40; border-radius: 12px; padding: 16px; margin-bottom: 16px; }
  .section-title { font-size: 13px; font-weight: 700; color: #fff; margin-bottom: 10px; display: flex; align-items: center; gap: 8px; }

  .form-group { margin-bottom: 14px; }
  label { display: block; font-size: 11px; font-weight: 600; color: #9c9cb2; margin-bottom: 5px; text-transform: uppercase; letter-spacing: 0.5px; }
  input, select { width: 100%; background: #12121e; border: 1px solid #2c2c42; border-radius: 8px; padding: 9px 12px; color: #fff; font-size: 13px; outline: none; transition: border-color 0.2s; }
  input:focus, select:focus { border-color: #1DB954; }

  .file-picker-row { display: flex; gap: 10px; align-items: center; }
  .file-name-display { flex: 1; background: #12121e; border: 1px solid #2c2c42; border-radius: 8px; padding: 9px 12px; font-size: 12.5px; color: #ccc; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

  .stats-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 16px; }
  .stat-card { background: #1c1c2d; border: 1px solid #2a2a40; border-radius: 10px; padding: 12px 10px; text-align: center; }
  .stat-val { font-size: 18px; font-weight: 700; color: #fff; }
  .stat-val.highlight { color: #1DB954; }
  .stat-lbl { font-size: 10.5px; color: #8e8ea0; margin-top: 3px; text-transform: uppercase; letter-spacing: 0.5px; font-weight: 600; }

  .btn { background: #1DB954; color: #fff; border: none; border-radius: 8px; padding: 9px 16px; font-size: 13px; font-weight: 600; cursor: pointer; transition: all 0.2s; display: inline-flex; align-items: center; gap: 8px; text-decoration: none; }
  .btn:hover { background: #1aa34a; transform: translateY(-1px); }
  .btn-yt { background: #FF0000; }
  .btn-yt:hover { background: #cc0000; }
  .btn-danger { background: #962222; }
  .btn-danger:hover { background: #b02626; }
  .btn-secondary { background: #262638; color: #ddd; border: 1px solid #383850; }
  .btn-secondary:hover { background: #323248; color: #fff; }
  .btn:disabled { opacity: 0.4; cursor: not-allowed; transform: none; }

  .msg-banner { padding: 9px 13px; border-radius: 8px; font-size: 12px; margin-bottom: 14px; display: none; }
  .msg-banner.error { background: rgba(255, 59, 48, 0.15); border: 1px solid rgba(255, 59, 48, 0.4); color: #ff6b60; }
  .msg-banner.success { background: rgba(52, 199, 89, 0.15); border: 1px solid rgba(52, 199, 89, 0.4); color: #34c759; }

  .progress-wrap { margin-top: 14px; display: none; background: #191928; padding: 14px; border-radius: 10px; border: 1px solid #2c2c40; }
  .progress-bar-bg { width: 100%; height: 7px; background: #262638; border-radius: 4px; overflow: hidden; margin-top: 7px; }
  .progress-bar-fill { height: 100%; width: 0%; background: linear-gradient(90deg, #1DB954, #FF0000); transition: width 0.3s; }
  .status-text { font-size: 11.5px; color: #a0a0b2; margin-top: 6px; font-weight: 500; }

  .success-box { margin-top: 14px; padding: 14px; background: rgba(52, 199, 89, 0.12); border: 1px solid rgba(52, 199, 89, 0.4); border-radius: 10px; display: none; }
  .success-title { font-weight: 700; color: #34c759; margin-bottom: 5px; font-size: 14px; }

  /* Live Logs Section (Always Open) */
  .logs-section { margin-top: 18px; border-top: 1px solid #222236; padding-top: 12px; }
  .logs-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
  .logs-title { font-size: 11.5px; font-weight: 700; color: #8e8ea0; text-transform: uppercase; letter-spacing: 0.5px; display: flex; align-items: center; gap: 6px; }
  .logs-console { background: #09090f; border: 1px solid #202030; border-radius: 8px; padding: 10px 12px; height: 120px; overflow-y: auto; font-family: "Consolas", monospace; font-size: 11px; line-height: 1.45; }
  .log-line { margin-bottom: 3px; word-break: break-all; }
  .log-time { color: #666; }
  .log-INFO { color: #88c0d0; }
  .log-WARNING { color: #ebcb8b; }
  .log-ERROR { color: #bf616a; font-weight: bold; }
  .log-actions { display: flex; gap: 8px; margin-top: 6px; justify-content: flex-end; }

  /* Modal */
  .modal-overlay { position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0,0,0,0.75); backdrop-filter: blur(4px); display: none; align-items: center; justify-content: center; z-index: 1000; padding: 20px; }
  .modal-card { background: #181828; border: 1px solid #32324c; border-radius: 14px; width: 100%; max-width: 580px; padding: 22px; box-shadow: 0 20px 50px rgba(0,0,0,0.8); max-height: 90vh; overflow-y: auto; }
  .modal-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; }
  .modal-title { font-size: 16.5px; font-weight: 700; color: #fff; }
  .close-btn { background: transparent; border: none; color: #8e8ea0; font-size: 20px; cursor: pointer; padding: 2px 6px; }
  .close-btn:hover { color: #fff; }
  .auth-method-card { background: #1f1f32; border: 1px solid #32324c; border-radius: 10px; padding: 14px; margin-bottom: 12px; }
  .auth-method-title { font-size: 13px; font-weight: 700; color: #fff; margin-bottom: 6px; }
  .auth-method-desc { font-size: 12px; color: #a0a0b8; margin-bottom: 10px; line-height: 1.4; }
  textarea { width: 100%; height: 80px; background: #12121e; border: 1px solid #2c2c42; border-radius: 8px; padding: 8px; color: #fff; font-family: monospace; font-size: 11px; resize: vertical; outline: none; margin-bottom: 8px; }
</style>
</head>
<body>
  <div class="card">
    <div class="header">
      <div class="header-left">
        <div class="logo-box">🎵</div>
        <div>
          <h1>Spotify to YouTube Music</h1>
          <div class="subtitle">Smart playlist merger & priority deduplication engine</div>
        </div>
      </div>
      <div class="auth-pill" id="auth-pill" onclick="openAuthModal()">
        <div class="auth-dot" id="auth-dot"></div>
        <span id="auth-pill-text">Checking YouTube...</span>
      </div>
    </div>

    <!-- Banner -->
    <div class="msg-banner" id="status-banner"></div>

    <!-- Tab Navigation -->
    <div class="tab-nav">
      <button class="tab-btn active" id="tab-btn-sync" onclick="switchTab('sync')">⚡ Sync Playlist to YouTube</button>
      <button class="tab-btn" id="tab-btn-custom" onclick="switchTab('custom')">🔄 Import Custom Playlist & CSV</button>
      <button class="tab-btn" id="tab-btn-auth" onclick="openAuthModal()">🔑 Account & Login Settings</button>
    </div>

    <!-- TAB 1: Fast Sync (Uses analyzed / current playlist) -->
    <div id="tab-sync-pane">
      <!-- Stats Grid -->
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-val" id="val-yt">-</div>
          <div class="stat-lbl">Original YT</div>
        </div>
        <div class="stat-card">
          <div class="stat-val" id="val-spotify">-</div>
          <div class="stat-lbl">Spotify Songs</div>
        </div>
        <div class="stat-card">
          <div class="stat-val" id="val-dupes">-</div>
          <div class="stat-lbl">Duplicates</div>
        </div>
        <div class="stat-card">
          <div class="stat-val highlight" id="val-total">-</div>
          <div class="stat-lbl">Final Tracks</div>
        </div>
      </div>

      <div class="section-box">
        <div class="form-group">
          <label>Target Playlist Name on YouTube Music</label>
          <input type="text" id="playlist-name" value="Master Library (YT + Spotify)">
        </div>
        <div class="form-group">
          <label>Privacy Setting</label>
          <select id="playlist-privacy">
            <option value="UNLISTED" selected>Unlisted (Recommended - Anyone with link)</option>
            <option value="PRIVATE">Private (Only you)</option>
            <option value="PUBLIC">Public</option>
          </select>
        </div>
        <button class="btn" id="btn-sync" style="width: 100%; justify-content: center; padding: 12px; font-size: 14px;" onclick="startSync()">
          ⚡ Build & Sync Merged Playlist
        </button>
      </div>
    </div>

    <!-- TAB 2: Custom / Multi-User Analysis -->
    <div id="tab-custom-pane" style="display:none;">
      <div class="section-box">
        <div class="section-title">Step 1: Choose Your Source YouTube Playlist</div>
        <div class="form-group">
          <label>YouTube Playlist URL or ID to prioritize</label>
          <input type="text" id="custom-yt-input" placeholder="e.g. https://music.youtube.com/playlist?list=PL... or PL..." value="https://music.youtube.com/playlist?list=PL0hR5c7V9z1xUeAwe3pZf6T5iN1rC7eQ4">
        </div>

        <div class="section-title" style="margin-top: 16px;">Step 2: Choose Your Spotify Liked Songs CSV</div>
        <div class="form-group">
          <label>Spotify Liked Songs File (CSV format)</label>
          <div class="file-picker-row">
            <div class="file-name-display" id="csv-display">Liked_Songs.csv</div>
            <button class="btn btn-secondary" onclick="pickSpotifyCSV()">📁 Browse CSV...</button>
          </div>
          <div style="font-size: 11px; color: #777; margin-top: 4px;">
            Export Spotify liked songs via <a href="https://exportify.net" target="_blank" style="color: #1DB954; text-decoration: none;">Exportify.net</a>.
          </div>
        </div>

        <button class="btn btn-secondary" id="btn-analyze" style="width: 100%; justify-content: center; padding: 11px; margin-top: 8px;" onclick="startAnalysis()">
          🔍 Analyze, Deduplicate & Prepare Tracks
        </button>
      </div>
    </div>

    <!-- Progress Wrap -->
    <div class="progress-wrap" id="progress-container">
      <div style="display:flex; justify-content:space-between; font-size:12px; font-weight:600;">
        <span id="progress-phase">Processing...</span>
        <span id="progress-pct">0%</span>
      </div>
      <div class="progress-bar-bg">
        <div class="progress-bar-fill" id="progress-fill"></div>
      </div>
      <div class="status-text" id="status-detail">Preparing...</div>
    </div>

    <!-- Success Box -->
    <div class="success-box" id="success-box">
      <div class="success-title">🎉 Playlist Created Successfully!</div>
      <p style="font-size:12px; color:#c4c4d4; margin-bottom:10px;" id="success-desc">All tracks have been uploaded in priority sequence to YouTube Music.</p>
      <a href="#" target="_blank" class="btn btn-yt" id="final-link" style="padding:8px 16px; font-size:12.5px;">Open on YouTube Music ↗</a>
    </div>

    <!-- Real-Time Logs Console (Always Open) -->
    <div class="logs-section">
      <div class="logs-header">
        <span class="logs-title">📋 Live Application Logs</span>
        <div class="log-actions" style="margin-top:0;">
          <span style="font-size:11px; color:#666; margin-right:8px;" id="log-count">0 entries</span>
          <button class="btn btn-secondary" style="padding: 3px 8px; font-size: 11px;" onclick="copyLogs()">Copy</button>
          <button class="btn btn-secondary" style="padding: 3px 8px; font-size: 11px;" onclick="clearLogsUI()">Clear</button>
        </div>
      </div>
      <div class="logs-console" id="logs-console"></div>
    </div>
  </div>

  <!-- Account & Login Modal -->
  <div class="modal-overlay" id="auth-modal">
    <div class="modal-card">
      <div class="modal-header">
        <div class="modal-title">YouTube Music Account & Login</div>
        <button class="close-btn" onclick="closeAuthModal()">✕</button>
      </div>

      <div class="msg-banner" id="modal-banner"></div>

      <!-- Current Account Card -->
      <div class="auth-method-card" id="current-account-box" style="border-color: #383858;">
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <div>
            <div class="auth-method-title" id="modal-account-status">Checking status...</div>
            <div style="font-size: 12px; color: #8e8ea0;" id="modal-account-sub">Connected session allows creating playlists on your account</div>
          </div>
          <button class="btn btn-danger" id="btn-disconnect" style="padding: 6px 12px; font-size: 12px;" onclick="disconnectAccount()">Switch / Log Out</button>
        </div>
      </div>

      <!-- Option 1: Interactive Browser Login -->
      <div class="auth-method-card">
        <div class="auth-method-title">Option 1: Interactive Browser Login (Log in yourself)</div>
        <div class="auth-method-desc">
          Opens YouTube Music in your normal browser so you can sign into any Google account or choose your profile.
        </div>
        <div style="display:flex; gap: 8px; flex-wrap: wrap;">
          <button class="btn btn-secondary" onclick="openBrowserLogin()">🌐 1. Open YouTube Music in Browser</button>
          <button class="btn btn-yt" onclick="captureSession()">✓ 2. I'm Signed In (Capture Session)</button>
        </div>
      </div>

      <!-- Option 2: Quick Auto-Detect -->
      <div class="auth-method-card">
        <div class="auth-method-title">Option 2: 1-Click Auto-Detect</div>
        <div class="auth-method-desc">
          Instantly captures your active YouTube session from Chrome or Firefox.
        </div>
        <button class="btn btn-secondary" onclick="quickAutoDetect()">⚡ Quick Auto-Detect</button>
      </div>

      <!-- Option 3: Manual / Custom Headers -->
      <div class="auth-method-card">
        <div class="auth-method-title" style="cursor: pointer;" onclick="toggleManualSection()">
          <span>Option 3: Manual Session Paste</span>
          <span style="font-size: 11px; color: #8e8ea0; margin-left: 6px;">(Click to expand)</span>
        </div>
        <div id="manual-section" style="display: none; margin-top: 10px;">
          <div class="auth-method-desc">Paste your custom headers, cookie string, or browser.json here:</div>
          <textarea id="manual-headers-input" placeholder="Paste headers or JSON here..."></textarea>
          <button class="btn btn-secondary" style="padding: 6px 14px; font-size: 12px;" onclick="saveManualSession()">Save Custom Session</button>
        </div>
      </div>
    </div>
  </div>

  <script>
    let isAuthed = false;
    let selectedCsvPath = "Liked_Songs.csv";

    // Globally expose updateAuthUI so Python can invoke it anytime via evaluate_js
    window.updateAuthUI = function(authed, accountName) {
      isAuthed = authed;
      const dot = document.getElementById('auth-dot');
      const text = document.getElementById('auth-pill-text');
      const syncBtn = document.getElementById('btn-sync');
      const modalStatus = document.getElementById('modal-account-status');
      const modalSub = document.getElementById('modal-account-sub');
      const disBtn = document.getElementById('btn-disconnect');

      if (authed) {
        dot.className = 'auth-dot connected';
        text.innerText = 'Connected (YouTube)';
        syncBtn.disabled = false;
        if (modalStatus) modalStatus.innerText = '🟢 Connected to YouTube Music';
        if (modalSub) modalSub.innerText = 'Ready to build playlists on your account';
        if (disBtn) disBtn.style.display = 'inline-flex';
        hideBanner();
      } else {
        dot.className = 'auth-dot';
        text.innerText = 'Log In to YouTube';
        syncBtn.disabled = true;
        if (modalStatus) modalStatus.innerText = '🔴 Not Connected';
        if (modalSub) modalSub.innerText = 'Choose a login method below to sign into your YouTube account';
        if (disBtn) disBtn.style.display = 'none';
      }
    };

    window.addEventListener('pywebviewready', function() {
      appendLocalLog('INFO', 'UI', 'Application window loaded. Checking session...');
      refreshStats();
      fetchLogs();
      setInterval(fetchLogs, 1500);
    });

    function showBanner(text, isError) {
      const b = document.getElementById('status-banner');
      b.style.display = 'block';
      b.className = 'msg-banner ' + (isError ? 'error' : 'success');
      b.innerText = text;
    }

    function hideBanner() {
      document.getElementById('status-banner').style.display = 'none';
    }

    function showModalBanner(text, isError) {
      const b = document.getElementById('modal-banner');
      b.style.display = 'block';
      b.className = 'msg-banner ' + (isError ? 'error' : 'success');
      b.innerText = text;
    }

    function hideModalBanner() {
      document.getElementById('modal-banner').style.display = 'none';
    }

    function openAuthModal() {
      document.getElementById('auth-modal').style.display = 'flex';
      hideModalBanner();
      refreshStats();
    }

    function closeAuthModal() {
      document.getElementById('auth-modal').style.display = 'none';
      refreshStats();
    }

    function openBrowserLogin() {
      showModalBanner('Opening YouTube Music in your browser. Log into your account there!', false);
      pywebview.api.open_login_browser();
    }

    function captureSession() {
      showModalBanner('Capturing your active browser session...', false);
      pywebview.api.capture_browser_session().then(res => {
        if (res.success) {
          showModalBanner(res.message, false);
          window.updateAuthUI(true);
          refreshStats();
          setTimeout(closeAuthModal, 1200);
        } else {
          showModalBanner(res.message, true);
        }
      }).catch(err => {
        showModalBanner('Error: ' + err, true);
      });
    }

    function quickAutoDetect() {
      showModalBanner('Detecting active YouTube session in Chrome/Firefox...', false);
      pywebview.api.capture_browser_session().then(res => {
        if (res.success) {
          showModalBanner(res.message, false);
          window.updateAuthUI(true);
          refreshStats();
          setTimeout(closeAuthModal, 1200);
        } else {
          showModalBanner(res.message, true);
        }
      });
    }

    function disconnectAccount() {
      if (!confirm('Are you sure you want to disconnect / log out?')) return;
      pywebview.api.disconnect_account().then(res => {
        window.updateAuthUI(false);
        showModalBanner('Disconnected successfully. You can now log into a different account.', false);
        refreshStats();
      });
    }

    function toggleManualSection() {
      const s = document.getElementById('manual-section');
      s.style.display = s.style.display === 'none' ? 'block' : 'none';
    }

    function saveManualSession() {
      const text = document.getElementById('manual-headers-input').value.trim();
      if (!text) {
        showModalBanner('Please paste headers or JSON first.', true);
        return;
      }
      pywebview.api.save_manual_headers(text).then(res => {
        if (res.success) {
          showModalBanner(res.message, false);
          window.updateAuthUI(true);
          refreshStats();
          setTimeout(closeAuthModal, 1200);
        } else {
          showModalBanner(res.message, true);
        }
      });
    }

    function switchTab(tab) {
      document.getElementById('tab-sync-pane').style.display = tab === 'sync' ? 'block' : 'none';
      document.getElementById('tab-custom-pane').style.display = tab === 'custom' ? 'block' : 'none';
      document.getElementById('tab-btn-sync').className = 'tab-btn ' + (tab === 'sync' ? 'active' : '');
      document.getElementById('tab-btn-custom').className = 'tab-btn ' + (tab === 'custom' ? 'active' : '');
    }

    function refreshStats() {
      pywebview.api.get_stats().then(data => {
        window.updateAuthUI(data.authenticated, data.account_name);
        if (data.summary) {
          if (data.summary.original_yt_count !== undefined) document.getElementById('val-yt').innerText = data.summary.original_yt_count.toLocaleString();
          const spotifyVal = data.summary.spotify_liked_count !== undefined ? data.summary.spotify_liked_count : data.summary.added_spotify_count;
          if (spotifyVal !== undefined) document.getElementById('val-spotify').innerText = spotifyVal.toLocaleString();
          const dupesVal = data.summary.matched_count !== undefined ? data.summary.matched_count : (data.summary.unresolved_spotify_count !== undefined ? data.summary.unresolved_spotify_count : 0);
          document.getElementById('val-dupes').innerText = dupesVal.toLocaleString();
        }
        if (data.total !== undefined) {
          document.getElementById('val-total').innerText = data.total.toLocaleString();
          const syncBtn = document.getElementById('btn-sync');
          syncBtn.innerText = `⚡ Build & Sync Merged Playlist (${data.total.toLocaleString()} Tracks)`;
          syncBtn.disabled = !data.authenticated || data.total === 0;
        }
      }).catch(err => {
        appendLocalLog('ERROR', 'UI', 'get_stats failed: ' + err);
      });
    }

    function pickSpotifyCSV() {
      pywebview.api.select_spotify_csv().then(res => {
        if (res && res.path) {
          selectedCsvPath = res.path;
          document.getElementById('csv-display').innerText = res.filename || res.path;
        }
      });
    }

    function startAnalysis() {
      const ytUrl = document.getElementById('custom-yt-input').value.trim();
      if (!ytUrl) {
        showBanner('Please provide a YouTube playlist URL or ID.', true);
        return;
      }
      document.getElementById('btn-analyze').disabled = true;
      document.getElementById('progress-container').style.display = 'block';
      document.getElementById('success-box').style.display = 'none';
      hideBanner();

      pywebview.api.start_analysis(ytUrl, selectedCsvPath);
    }

    function startSync() {
      const name = document.getElementById('playlist-name').value;
      const privacy = document.getElementById('playlist-privacy').value;
      document.getElementById('btn-sync').disabled = true;
      document.getElementById('progress-container').style.display = 'block';
      document.getElementById('success-box').style.display = 'none';
      hideBanner();
      pywebview.api.start_sync(name, privacy);
    }

    window.updateProgress = function(pct, text, completed, error, url, isAnalysis) {
      document.getElementById('progress-pct').innerText = pct + '%';
      document.getElementById('progress-fill').style.width = pct + '%';
      document.getElementById('status-detail').innerText = text;

      if (error) {
        document.getElementById('status-detail').style.color = '#ff3b30';
        document.getElementById('btn-sync').disabled = false;
        document.getElementById('btn-analyze').disabled = false;
      }
      if (completed) {
        document.getElementById('btn-analyze').disabled = false;
        if (isAnalysis) {
          showBanner(text, false);
          document.getElementById('progress-container').style.display = 'none';
          switchTab('sync');
          refreshStats();
        } else {
          document.getElementById('progress-container').style.display = 'none';
          document.getElementById('success-box').style.display = 'block';
          const link = document.getElementById('final-link');
          link.href = url;
          link.onclick = function(e) {
            e.preventDefault();
            pywebview.api.open_external_url(url);
          };
        }
      }
    };

    function appendLocalLog(level, module, message) {
      const consoleEl = document.getElementById('logs-console');
      const time = new Date().toTimeString().split(' ')[0];
      const div = document.createElement('div');
      div.className = 'log-line';
      div.innerHTML = `<span class="log-time">[${time}]</span> <span class="log-${level}">[${level}]</span> [${module}] ${escapeHtml(message)}`;
      consoleEl.appendChild(div);
      consoleEl.scrollTop = consoleEl.scrollHeight;
    }

    function fetchLogs() {
      pywebview.api.get_logs().then(logs => {
        if (!logs) return;
        const consoleEl = document.getElementById('logs-console');
        document.getElementById('log-count').innerText = logs.length + ' entries';

        const atBottom = consoleEl.scrollHeight - consoleEl.scrollTop <= consoleEl.clientHeight + 40;
        consoleEl.innerHTML = logs.map(l => 
          `<div class="log-line"><span class="log-time">[${l.time}]</span> <span class="log-${l.level}">[${l.level}]</span> [${l.module}] ${escapeHtml(l.message)}</div>`
        ).join('');

        if (atBottom) consoleEl.scrollTop = consoleEl.scrollHeight;
      }).catch(err => {
        appendLocalLog('ERROR', 'UI', 'get_logs error: ' + err);
      });
    }

    function copyLogs() {
      pywebview.api.copy_logs_to_clipboard().then(res => {
        if (res && res.success) {
          showBanner('Copied ' + res.count + ' log entries to clipboard!', false);
        } else {
          showBanner('Copy failed: ' + (res ? res.error : 'Unknown error'), true);
        }
      }).catch(err => {
        showBanner('Copy failed: ' + err, true);
      });
    }

    function clearLogsUI() {
      pywebview.api.clear_logs().then(() => {
        document.getElementById('logs-console').innerHTML = '';
        document.getElementById('log-count').innerText = '0 entries';
      });
    }

    function escapeHtml(str) {
      return (str || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    }
  </script>
</body>
</html>
"""
