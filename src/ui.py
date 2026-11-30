DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Spotify to YouTube Music Syncer</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
  body { background: #0b0b10; color: #f0f0f5; min-height: 100vh; display: flex; flex-direction: column; align-items: center; justify-content: flex-start; padding: 20px 16px; }
  .card { background: #151522; border: 1px solid #262638; border-radius: 16px; width: 100%; max-width: 740px; padding: 24px 28px; box-shadow: 0 16px 40px rgba(0,0,0,0.6); }
  
  .header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px; }
  .header-left { display: flex; align-items: center; gap: 14px; }
  .logo-box { width: 44px; height: 44px; border-radius: 12px; background: linear-gradient(135deg, #1DB954 0%, #FF0000 100%); display: flex; align-items: center; justify-content: center; font-size: 22px; box-shadow: 0 4px 12px rgba(29, 185, 84, 0.25); }
  h1 { font-size: 20px; font-weight: 700; color: #fff; letter-spacing: -0.3px; }
  .subtitle { color: #8e8ea0; font-size: 12.5px; margin-top: 2px; }

  /* Auth status header pill */
  .auth-pill { display: flex; align-items: center; gap: 8px; background: #1c1c2b; border: 1px solid #2e2e42; padding: 6px 14px; border-radius: 20px; font-size: 12px; font-weight: 600; cursor: pointer; transition: all 0.2s; }
  .auth-pill:hover { border-color: #3e3e58; }
  .auth-dot { width: 10px; height: 10px; border-radius: 50%; background: #ff3b30; }
  .auth-dot.connected { background: #34c759; box-shadow: 0 0 8px #34c759; }

  /* Tabs */
  .tab-nav { display: flex; gap: 8px; margin-bottom: 18px; border-bottom: 1px solid #262638; padding-bottom: 10px; }
  .tab-btn { background: transparent; border: none; color: #8e8ea0; font-size: 13px; font-weight: 600; padding: 8px 14px; border-radius: 8px; cursor: pointer; transition: all 0.2s; }
  .tab-btn:hover { color: #fff; background: #1c1c2a; }
  .tab-btn.active { color: #fff; background: #222234; border: 1px solid #33334c; }

  /* Sections */
  .section-box { background: #191928; border: 1px solid #2b2b3e; border-radius: 12px; padding: 18px; margin-bottom: 18px; }
  .section-title { font-size: 13.5px; font-weight: 700; color: #fff; margin-bottom: 12px; display: flex; align-items: center; gap: 8px; }

  .form-group { margin-bottom: 14px; }
  label { display: block; font-size: 11.5px; font-weight: 600; color: #9c9cb2; margin-bottom: 6px; text-transform: uppercase; letter-spacing: 0.5px; }
  input, select { width: 100%; background: #13131e; border: 1px solid #2b2b3e; border-radius: 8px; padding: 10px 12px; color: #fff; font-size: 13.5px; outline: none; transition: border-color 0.2s; }
  input:focus, select:focus { border-color: #1DB954; }

  .file-picker-row { display: flex; gap: 10px; align-items: center; }
  .file-name-display { flex: 1; background: #13131e; border: 1px solid #2b2b3e; border-radius: 8px; padding: 10px 12px; font-size: 13px; color: #aaa; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

  .stats-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 18px; }
  .stat-card { background: #1c1c2b; border: 1px solid #28283c; border-radius: 10px; padding: 12px 10px; text-align: center; }
  .stat-val { font-size: 19px; font-weight: 700; color: #fff; }
  .stat-val.highlight { color: #1DB954; }
  .stat-lbl { font-size: 10.5px; color: #8e8ea0; margin-top: 3px; text-transform: uppercase; letter-spacing: 0.5px; font-weight: 600; }

  .btn { background: #1DB954; color: #fff; border: none; border-radius: 8px; padding: 10px 18px; font-size: 13px; font-weight: 600; cursor: pointer; transition: all 0.2s; display: inline-flex; align-items: center; gap: 8px; text-decoration: none; }
  .btn:hover { background: #1aa34a; transform: translateY(-1px); }
  .btn-yt { background: #FF0000; }
  .btn-yt:hover { background: #cc0000; }
  .btn-secondary { background: #272738; color: #ddd; border: 1px solid #38384e; }
  .btn-secondary:hover { background: #323248; color: #fff; }
  .btn:disabled { opacity: 0.4; cursor: not-allowed; transform: none; }

  .msg-banner { padding: 10px 14px; border-radius: 8px; font-size: 12px; margin-bottom: 16px; display: none; }
  .msg-banner.error { background: rgba(255, 59, 48, 0.15); border: 1px solid rgba(255, 59, 48, 0.4); color: #ff6b60; }
  .msg-banner.success { background: rgba(52, 199, 89, 0.15); border: 1px solid rgba(52, 199, 89, 0.4); color: #34c759; }

  .progress-wrap { margin-top: 16px; display: none; background: #191928; padding: 14px; border-radius: 10px; border: 1px solid #2c2c40; }
  .progress-bar-bg { width: 100%; height: 8px; background: #262638; border-radius: 4px; overflow: hidden; margin-top: 8px; }
  .progress-bar-fill { height: 100%; width: 0%; background: linear-gradient(90deg, #1DB954, #FF0000); transition: width 0.3s; }
  .status-text { font-size: 12px; color: #a0a0b2; margin-top: 6px; font-weight: 500; }

  .success-box { margin-top: 16px; padding: 16px; background: rgba(52, 199, 89, 0.12); border: 1px solid rgba(52, 199, 89, 0.4); border-radius: 10px; display: none; }
  .success-title { font-weight: 700; color: #34c759; margin-bottom: 6px; font-size: 14.5px; }

  /* Logs Drawer */
  .logs-section { margin-top: 20px; border-top: 1px solid #222234; padding-top: 14px; }
  .logs-header { display: flex; justify-content: space-between; align-items: center; cursor: pointer; user-select: none; }
  .logs-title { font-size: 11.5px; font-weight: 700; color: #8e8ea0; text-transform: uppercase; letter-spacing: 0.5px; display: flex; align-items: center; gap: 6px; }
  .logs-title:hover { color: #fff; }
  .logs-console { background: #0c0c12; border: 1px solid #1f1f2e; border-radius: 8px; padding: 10px; margin-top: 10px; height: 130px; overflow-y: auto; font-family: "Consolas", monospace; font-size: 11px; line-height: 1.4; display: none; }
  .log-line { margin-bottom: 3px; word-break: break-all; }
  .log-time { color: #666; }
  .log-INFO { color: #88c0d0; }
  .log-WARNING { color: #ebcb8b; }
  .log-ERROR { color: #bf616a; font-weight: bold; }
  .log-actions { display: flex; gap: 8px; margin-top: 6px; display: none; justify-content: flex-end; }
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
      <div class="auth-pill" id="auth-pill" onclick="trigger1ClickLogin()">
        <div class="auth-dot" id="auth-dot"></div>
        <span id="auth-pill-text">Checking YouTube...</span>
      </div>
    </div>

    <!-- Banner -->
    <div class="msg-banner" id="status-banner"></div>

    <!-- Tab Navigation -->
    <div class="tab-nav">
      <button class="tab-btn active" id="tab-btn-sync" onclick="switchTab('sync')">⚡ Sync to YouTube Music</button>
      <button class="tab-btn" id="tab-btn-custom" onclick="switchTab('custom')">🔄 Import Custom Playlist & CSV</button>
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
        <button class="btn" id="btn-sync" style="width: 100%; justify-content: center; padding: 13px; font-size: 14px;" onclick="startSync()">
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

        <div class="section-title" style="margin-top: 18px;">Step 2: Choose Your Spotify Liked Songs CSV</div>
        <div class="form-group">
          <label>Spotify Liked Songs File (CSV format)</label>
          <div class="file-picker-row">
            <div class="file-name-display" id="csv-display">Liked_Songs.csv</div>
            <button class="btn btn-secondary" onclick="pickSpotifyCSV()">📁 Browse CSV...</button>
          </div>
          <div style="font-size: 11.5px; color: #777; margin-top: 5px;">
            Export your Spotify liked songs with 1 click using <a href="https://exportify.net" target="_blank" style="color: #1DB954; text-decoration: none;">Exportify.net</a> (free & open source).
          </div>
        </div>

        <button class="btn btn-secondary" id="btn-analyze" style="width: 100%; justify-content: center; padding: 12px; margin-top: 10px;" onclick="startAnalysis()">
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
      <p style="font-size:12.5px; color:#c4c4d4; margin-bottom:12px;" id="success-desc">All tracks have been uploaded in priority sequence to YouTube Music.</p>
      <a href="#" target="_blank" class="btn btn-yt" id="final-link" style="padding:9px 16px; font-size:13px;">Open on YouTube Music ↗</a>
    </div>

    <!-- Real-Time Logs Section -->
    <div class="logs-section">
      <div class="logs-header" onclick="toggleLogs()">
        <span class="logs-title">📋 <span id="log-toggle-label">Show Live Logs</span></span>
        <span style="font-size:11px; color:#777;" id="log-count">0 entries</span>
      </div>
      <div class="logs-console" id="logs-console"></div>
      <div class="log-actions" id="log-actions">
        <button class="btn btn-secondary" style="padding: 4px 10px; font-size: 11px;" onclick="copyLogs()">📋 Copy Logs</button>
        <button class="btn btn-secondary" style="padding: 4px 10px; font-size: 11px;" onclick="clearLogsUI()">Clear</button>
      </div>
    </div>
  </div>

  <script>
    let isAuthed = false;
    let logsVisible = false;
    let logPollTimer = null;
    let selectedCsvPath = "Liked_Songs.csv";

    window.addEventListener('pywebviewready', function() {
      refreshStats();
      startLogPolling();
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

    function switchTab(tab) {
      document.getElementById('tab-sync-pane').style.display = tab === 'sync' ? 'block' : 'none';
      document.getElementById('tab-custom-pane').style.display = tab === 'custom' ? 'block' : 'none';
      document.getElementById('tab-btn-sync').className = 'tab-btn ' + (tab === 'sync' ? 'active' : '');
      document.getElementById('tab-btn-custom').className = 'tab-btn ' + (tab === 'custom' ? 'active' : '');
    }

    function refreshStats() {
      pywebview.api.get_stats().then(data => {
        isAuthed = data.authenticated;
        updateAuthUI(isAuthed);
        if (data.summary) {
          if (data.summary.original_yt_count !== undefined) document.getElementById('val-yt').innerText = data.summary.original_yt_count.toLocaleString();
          if (data.summary.spotify_liked_count !== undefined) document.getElementById('val-spotify').innerText = data.summary.spotify_liked_count.toLocaleString();
          if (data.summary.matched_count !== undefined) document.getElementById('val-dupes').innerText = data.summary.matched_count.toLocaleString();
        }
        if (data.total !== undefined) {
          document.getElementById('val-total').innerText = data.total.toLocaleString();
          const syncBtn = document.getElementById('btn-sync');
          syncBtn.innerText = `⚡ Build & Sync Merged Playlist (${data.total.toLocaleString()} Tracks)`;
          syncBtn.disabled = !isAuthed || data.total === 0;
        }
      });
    }

    function updateAuthUI(authed) {
      const dot = document.getElementById('auth-dot');
      const text = document.getElementById('auth-pill-text');
      const syncBtn = document.getElementById('btn-sync');

      if (authed) {
        dot.className = 'auth-dot connected';
        text.innerText = 'Connected (YouTube)';
        syncBtn.disabled = false;
      } else {
        dot.className = 'auth-dot';
        text.innerText = '1-Click Connect';
        syncBtn.disabled = true;
      }
    }

    function trigger1ClickLogin() {
      const text = document.getElementById('auth-pill-text');
      text.innerText = 'Detecting...';
      showBanner('Detecting your browser YouTube session...', false);

      pywebview.api.one_click_login().then(res => {
        if (res.success) {
          showBanner(res.message, false);
          refreshStats();
        } else {
          showBanner(res.message, true);
          updateAuthUI(false);
        }
      }).catch(err => {
        showBanner('Error: ' + err, true);
        updateAuthUI(false);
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

    function toggleLogs() {
      logsVisible = !logsVisible;
      document.getElementById('logs-console').style.display = logsVisible ? 'block' : 'none';
      document.getElementById('log-actions').style.display = logsVisible ? 'flex' : 'none';
      document.getElementById('log-toggle-label').innerText = logsVisible ? 'Hide Live Logs' : 'Show Live Logs';
      if (logsVisible) fetchLogs();
    }

    function startLogPolling() {
      if (logPollTimer) clearInterval(logPollTimer);
      logPollTimer = setInterval(() => {
        if (logsVisible) fetchLogs();
      }, 1500);
    }

    function fetchLogs() {
      pywebview.api.get_logs().then(logs => {
        const consoleEl = document.getElementById('logs-console');
        document.getElementById('log-count').innerText = logs.length + ' entries';
        if (!logsVisible) return;

        const atBottom = consoleEl.scrollHeight - consoleEl.scrollTop <= consoleEl.clientHeight + 40;
        consoleEl.innerHTML = logs.map(l => 
          `<div class="log-line"><span class="log-time">[${l.time}]</span> <span class="log-${l.level}">[${l.level}]</span> [${l.module}] ${escapeHtml(l.message)}</div>`
        ).join('');

        if (atBottom) consoleEl.scrollTop = consoleEl.scrollHeight;
      });
    }

    function copyLogs() {
      pywebview.api.get_logs().then(logs => {
        const text = logs.map(l => `[${l.time}] [${l.level}] [${l.module}] ${l.message}`).join('\\n');
        navigator.clipboard.writeText(text).then(() => {
          alert('Logs copied to clipboard!');
        });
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
