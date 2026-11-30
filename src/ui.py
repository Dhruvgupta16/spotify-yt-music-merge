DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Spotify &harr; YouTube Music Merger</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
  body { background: #0c0c12; color: #f0f0f5; min-height: 100vh; display: flex; flex-direction: column; align-items: center; padding: 18px 16px; }
  .card { background: #161624; border: 1px solid #28283c; border-radius: 16px; width: 100%; max-width: 780px; padding: 22px 26px; box-shadow: 0 16px 40px rgba(0,0,0,0.6); }

  .header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 16px; gap: 12px; flex-wrap: wrap; }
  .header-left { display: flex; align-items: center; gap: 12px; }
  .logo-box { width: 42px; height: 42px; border-radius: 10px; background: linear-gradient(135deg, #1DB954 0%, #FF0000 100%); display: flex; align-items: center; justify-content: center; font-size: 20px; }
  h1 { font-size: 19px; font-weight: 700; color: #fff; }
  .subtitle { color: #8e8ea0; font-size: 12px; margin-top: 2px; }

  .accounts-bar { display: grid; grid-template-columns: 1fr 1fr auto; gap: 10px; margin-bottom: 16px; }
  .acct-card { background: #1a1a2c; border: 1px solid #2e2e46; border-radius: 10px; padding: 10px 14px; display: flex; align-items: center; justify-content: space-between; gap: 8px; }
  .acct-info { display: flex; align-items: center; gap: 8px; min-width: 0; }
  .dot { width: 9px; height: 9px; border-radius: 50%; background: #ff3b30; flex-shrink: 0; }
  .dot.on { background: #34c759; box-shadow: 0 0 8px #34c759; }
  .acct-name { font-size: 12.5px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

  .section-box { background: #1a1a2a; border: 1px solid #2b2b40; border-radius: 12px; padding: 16px; margin-bottom: 14px; }
  .section-title { font-size: 13px; font-weight: 700; color: #fff; margin-bottom: 12px; }
  .two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
  .form-group { margin-bottom: 12px; }
  label { display: block; font-size: 11px; font-weight: 600; color: #9c9cb2; margin-bottom: 5px; text-transform: uppercase; letter-spacing: 0.4px; }
  input, select { width: 100%; background: #12121e; border: 1px solid #2c2c42; border-radius: 8px; padding: 9px 11px; color: #fff; font-size: 13px; outline: none; }
  input:focus, select:focus { border-color: #1DB954; }

  .stats-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 14px; }
  .stat-card { background: #1c1c2d; border: 1px solid #2a2a40; border-radius: 10px; padding: 11px 8px; text-align: center; }
  .stat-val { font-size: 18px; font-weight: 700; color: #fff; }
  .stat-val.sp { color: #1DB954; }
  .stat-val.yt { color: #ff5555; }
  .stat-lbl { font-size: 10.5px; color: #8e8ea0; margin-top: 3px; text-transform: uppercase; font-weight: 600; }

  .btn { background: #1DB954; color: #fff; border: none; border-radius: 8px; padding: 8px 14px; font-size: 12.5px; font-weight: 600; cursor: pointer; transition: all 0.15s; display: inline-flex; align-items: center; justify-content: center; gap: 6px; text-decoration: none; }
  .btn:hover { opacity: 0.92; transform: translateY(-1px); }
  .btn-yt { background: #FF0000; }
  .btn-secondary { background: #262638; color: #ddd; border: 1px solid #383850; }
  .btn-sm { padding: 5px 10px; font-size: 11.5px; }
  .btn:disabled { opacity: 0.4; cursor: not-allowed; transform: none; }

  .msg-banner { padding: 9px 13px; border-radius: 8px; font-size: 12px; margin-bottom: 14px; display: none; }
  .msg-banner.error { background: rgba(255, 59, 48, 0.15); border: 1px solid rgba(255, 59, 48, 0.4); color: #ff6b60; }
  .msg-banner.success { background: rgba(52, 199, 89, 0.15); border: 1px solid rgba(52, 199, 89, 0.4); color: #34c759; }

  .progress-wrap { margin-top: 12px; margin-bottom: 12px; display: none; background: #191928; padding: 12px 14px; border-radius: 10px; border: 1px solid #2c2c40; }
  .progress-bar-bg { width: 100%; height: 7px; background: #262638; border-radius: 4px; overflow: hidden; margin-top: 6px; }
  .progress-bar-fill { height: 100%; width: 0%; background: linear-gradient(90deg, #1DB954, #FF0000); transition: width 0.25s; }
  .status-text { font-size: 11.5px; color: #a0a0b2; margin-top: 6px; }

  .success-box { margin-bottom: 14px; padding: 14px; background: rgba(52, 199, 89, 0.12); border: 1px solid rgba(52, 199, 89, 0.4); border-radius: 10px; display: none; }
  .success-title { font-weight: 700; color: #34c759; margin-bottom: 6px; font-size: 14px; }

  /* Live Logs Section - explicitly selectable text */
  .logs-section { margin-top: 14px; border-top: 1px solid #222236; padding-top: 12px; }
  .logs-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
  .logs-title { font-size: 11.5px; font-weight: 700; color: #8e8ea0; text-transform: uppercase; letter-spacing: 0.5px; }
  .logs-console {
    background: #09090f;
    border: 1px solid #202030;
    border-radius: 8px;
    padding: 10px 12px;
    height: 130px;
    overflow-y: auto;
    font-family: "Consolas", monospace;
    font-size: 11px;
    line-height: 1.45;
    user-select: text;
    -webkit-user-select: text;
    cursor: text;
  }
  .log-line { margin-bottom: 3px; word-break: break-all; user-select: text; -webkit-user-select: text; }
  .log-time { color: #666; }
  .log-INFO { color: #88c0d0; }
  .log-WARNING { color: #ebcb8b; }
  .log-ERROR { color: #bf616a; font-weight: bold; }

  /* Modal */
  .modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.75); display: none; align-items: center; justify-content: center; z-index: 1000; padding: 20px; }
  .modal-card { background: #181828; border: 1px solid #32324c; border-radius: 14px; width: 100%; max-width: 560px; padding: 22px; max-height: 90vh; overflow-y: auto; }
  .modal-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; }
  .close-btn { background: transparent; border: none; color: #8e8ea0; font-size: 20px; cursor: pointer; }
  .hint { font-size: 11.5px; color: #8e8ea0; line-height: 1.45; margin-bottom: 12px; background: #12121e; padding: 10px; border-radius: 8px; border: 1px solid #262638; }
  code { color: #1DB954; background: #1d1d2e; padding: 1px 4px; border-radius: 4px; }
</style>
</head>
<body>
  <div class="card">
    <div class="header">
      <div class="header-left">
        <div class="logo-box">🎵</div>
        <div>
          <h1>Spotify &harr; YouTube Music Merger</h1>
          <div class="subtitle">Compare two playlists and merge missing tracks either way</div>
        </div>
      </div>
    </div>

    <!-- Accounts Bar -->
    <div class="accounts-bar">
      <div class="acct-card">
        <div class="acct-info">
          <div class="dot" id="sp-dot"></div>
          <span class="acct-name" id="sp-label">Spotify: Not signed in</span>
        </div>
        <div id="sp-actions">
          <button class="btn btn-sm" onclick="loginSpotify()">Sign In</button>
        </div>
      </div>

      <div class="acct-card">
        <div class="acct-info">
          <div class="dot" id="yt-dot"></div>
          <span class="acct-name" id="yt-label">YouTube: Not signed in</span>
        </div>
        <div id="yt-actions">
          <button class="btn btn-yt btn-sm" onclick="loginYouTube()">Sign In</button>
        </div>
      </div>

      <button class="btn btn-secondary btn-sm" onclick="openConfigModal()">⚙ API Setup</button>
    </div>

    <div class="msg-banner" id="status-banner"></div>

    <!-- Step 1: Choose Playlists -->
    <div class="section-box">
      <div class="section-title">Step 1: Select Playlists to Compare</div>
      <div class="two-col">
        <div>
          <div class="form-group">
            <label>Spotify Playlist (Pick or Paste URL)</label>
            <select id="sp-select" onchange="onSelectPlaylist('sp')" style="margin-bottom:6px;">
              <option value="">-- Sign in to load your Spotify playlists --</option>
            </select>
            <input type="text" id="sp-input" placeholder="Or paste Spotify playlist URL / ID (or 'liked')">
          </div>
        </div>
        <div>
          <div class="form-group">
            <label>YouTube Music Playlist (Pick or Paste URL)</label>
            <select id="yt-select" onchange="onSelectPlaylist('yt')" style="margin-bottom:6px;">
              <option value="">-- Sign in to load your YouTube playlists --</option>
            </select>
            <input type="text" id="yt-input" placeholder="Or paste YouTube playlist URL / ID">
          </div>
        </div>
      </div>
      <button class="btn btn-secondary" id="btn-compare" style="width:100%;" onclick="startCompare()">
        🔍 Compare & Find Missing Songs
      </button>
    </div>

    <!-- Comparison Stats -->
    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-val sp" id="val-sp">-</div>
        <div class="stat-lbl">Spotify Tracks</div>
      </div>
      <div class="stat-card">
        <div class="stat-val yt" id="val-yt">-</div>
        <div class="stat-lbl">YouTube Tracks</div>
      </div>
      <div class="stat-card">
        <div class="stat-val" id="val-only-sp">-</div>
        <div class="stat-lbl">Only in Spotify</div>
      </div>
      <div class="stat-card">
        <div class="stat-val" id="val-only-yt">-</div>
        <div class="stat-lbl">Only in YouTube</div>
      </div>
    </div>

    <!-- Step 2: Merge Options -->
    <div class="section-box">
      <div class="section-title">Step 2: Choose Merge Destination</div>
      <div class="two-col">
        <div class="form-group">
          <label>Merge Into</label>
          <select id="target-platform">
            <option value="youtube" selected>YouTube Music Playlist</option>
            <option value="spotify">Spotify Playlist</option>
          </select>
        </div>
        <div class="form-group">
          <label>Playlist Mode</label>
          <select id="merge-mode" onchange="toggleNewPlaylistFields()">
            <option value="new" selected>Create a brand-new merged playlist (Default)</option>
            <option value="existing">Add missing songs to existing playlist</option>
          </select>
        </div>
      </div>

      <div class="two-col" id="new-playlist-fields">
        <div class="form-group">
          <label>New Playlist Name</label>
          <input type="text" id="new-playlist-name" value="Merged Library (Spotify + YouTube)">
        </div>
        <div class="form-group">
          <label>Privacy</label>
          <select id="new-playlist-privacy">
            <option value="UNLISTED" selected>Unlisted</option>
            <option value="PRIVATE">Private</option>
            <option value="PUBLIC">Public</option>
          </select>
        </div>
      </div>

      <button class="btn" id="btn-merge" style="width:100%; padding:11px; font-size:14px;" onclick="startMerge()" disabled>
        ⚡ Merge Playlists Now
      </button>
    </div>

    <!-- Progress -->
    <div class="progress-wrap" id="progress-container">
      <div style="display:flex; justify-content:space-between; font-size:12px; font-weight:600;">
        <span id="progress-phase">Working...</span>
        <span id="progress-pct">0%</span>
      </div>
      <div class="progress-bar-bg"><div class="progress-bar-fill" id="progress-fill"></div></div>
      <div class="status-text" id="status-detail">Preparing...</div>
    </div>

    <!-- Success -->
    <div class="success-box" id="success-box">
      <div class="success-title">🎉 Merge Complete!</div>
      <p style="font-size:12px; color:#c4c4d4; margin-bottom:10px;" id="success-desc"></p>
      <a href="#" class="btn btn-sm" id="final-link">Open Playlist ↗</a>
    </div>

    <!-- Live Logs -->
    <div class="logs-section">
      <div class="logs-header">
        <span class="logs-title">📋 Live Application Logs (Selectable)</span>
        <div style="display:flex; gap:8px; align-items:center;">
          <span style="font-size:11px; color:#666;" id="log-count">0 entries</span>
          <button class="btn btn-secondary btn-sm" onclick="copyLogs()">Copy</button>
          <button class="btn btn-secondary btn-sm" onclick="clearLogsUI()">Clear</button>
        </div>
      </div>
      <div class="logs-console" id="logs-console"></div>
    </div>
  </div>

  <!-- API Credentials Modal -->
  <div class="modal-overlay" id="config-modal">
    <div class="modal-card">
      <div class="modal-header">
        <div style="font-size:16px; font-weight:700;">OAuth API Credentials</div>
        <button class="close-btn" onclick="closeConfigModal()">✕</button>
      </div>
      <div class="hint">
        To use official Spotify &amp; Google login popups, add these redirect URIs in your developer dashboards:<br>
        • Spotify Redirect URI: <code>http://127.0.0.1:8765/callback/spotify</code><br>
        • Google Redirect URI: <code>http://127.0.0.1:8765/callback/google</code>
      </div>
      <div class="form-group">
        <label>Spotify Client ID (from developer.spotify.com)</label>
        <input type="text" id="cfg-sp-id" placeholder="Paste Spotify Client ID...">
      </div>
      <div class="form-group">
        <label>Google Client ID (from console.cloud.google.com)</label>
        <input type="text" id="cfg-g-id" placeholder="Paste Google OAuth Client ID...">
      </div>
      <div class="form-group">
        <label>Google Client Secret</label>
        <input type="password" id="cfg-g-secret" placeholder="Paste Google OAuth Client Secret...">
      </div>
      <button class="btn" style="width:100%;" onclick="saveConfig()">Save Credentials</button>
    </div>
  </div>

  <script>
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
    }

    function refreshAuthState() {
      pywebview.api.get_auth_state().then(state => {
        const spDot = document.getElementById('sp-dot');
        const spLbl = document.getElementById('sp-label');
        const spAct = document.getElementById('sp-actions');
        if (state.spotify_authenticated) {
          spDot.className = 'dot on';
          spLbl.innerText = 'Spotify: ' + state.spotify_name;
          spAct.innerHTML = '<button class="btn btn-secondary btn-sm" onclick="disconnectSpotify()">Log Out</button>';
        } else {
          spDot.className = 'dot';
          spLbl.innerText = 'Spotify: Not signed in';
          spAct.innerHTML = '<button class="btn btn-sm" onclick="loginSpotify()">Sign In</button>';
        }

        const ytDot = document.getElementById('yt-dot');
        const ytLbl = document.getElementById('yt-label');
        const ytAct = document.getElementById('yt-actions');
        if (state.youtube_authenticated) {
          ytDot.className = 'dot on';
          ytLbl.innerText = 'YouTube: ' + state.youtube_name;
          ytAct.innerHTML = '<button class="btn btn-secondary btn-sm" onclick="disconnectYouTube()">Log Out</button>';
        } else {
          ytDot.className = 'dot';
          ytLbl.innerText = 'YouTube: Not signed in';
          ytAct.innerHTML = '<button class="btn btn-yt btn-sm" onclick="loginYouTube()">Sign In</button>';
        }

        if (state.spotify_authenticated || state.youtube_authenticated) {
          loadPlaylistsDropdowns();
        }
      });
    }

    function loadPlaylistsDropdowns() {
      pywebview.api.get_user_playlists().then(res => {
        const spSel = document.getElementById('sp-select');
        if (res.spotify && res.spotify.length > 0) {
          spSel.innerHTML = '<option value="">-- Select a Spotify playlist --</option>' +
            res.spotify.map(p => `<option value="${p.id}">${escapeHtml(p.name)}${p.tracks_total !== null ? ' (' + p.tracks_total + ')' : ''}</option>`).join('');
        }
        const ytSel = document.getElementById('yt-select');
        if (res.youtube && res.youtube.length > 0) {
          ytSel.innerHTML = '<option value="">-- Select a YouTube playlist --</option>' +
            res.youtube.map(p => `<option value="${p.id}">${escapeHtml(p.name)} (${p.tracks_total})</option>`).join('');
        }
      });
    }

    function onSelectPlaylist(platform) {
      if (platform === 'sp') {
        const v = document.getElementById('sp-select').value;
        if (v) document.getElementById('sp-input').value = v;
      } else {
        const v = document.getElementById('yt-select').value;
        if (v) document.getElementById('yt-input').value = v;
      }
    }

    function loginSpotify() {
      showBanner('Opening Spotify login popup in your browser...', false);
      pywebview.api.login_spotify();
    }

    function disconnectSpotify() {
      pywebview.api.disconnect_spotify().then(() => {
        refreshAuthState();
        showBanner('Signed out of Spotify.', false);
      });
    }

    function loginYouTube() {
      showBanner('Opening Google / YouTube login popup in your browser...', false);
      pywebview.api.login_youtube();
    }

    function disconnectYouTube() {
      pywebview.api.disconnect_youtube().then(() => {
        refreshAuthState();
        showBanner('Signed out of YouTube.', false);
      });
    }

    window.onAuthComplete = function(platform, ok, msg) {
      showBanner(msg, !ok);
      if (!ok && msg.includes('API Settings')) {
        openConfigModal();
      }
      refreshAuthState();
    };

    function openConfigModal() {
      pywebview.api.get_oauth_config().then(cfg => {
        document.getElementById('cfg-sp-id').value = cfg.spotify_client_id || '';
        document.getElementById('cfg-g-id').value = cfg.google_client_id || '';
        document.getElementById('cfg-g-secret').value = cfg.google_client_secret || '';
        document.getElementById('config-modal').style.display = 'flex';
      });
    }

    function closeConfigModal() {
      document.getElementById('config-modal').style.display = 'none';
    }

    function saveConfig() {
      const spId = document.getElementById('cfg-sp-id').value;
      const gId = document.getElementById('cfg-g-id').value;
      const gSec = document.getElementById('cfg-g-secret').value;
      pywebview.api.save_oauth_config(spId, gId, gSec).then(res => {
        closeConfigModal();
        showBanner(res.message, false);
        refreshAuthState();
      });
    }

    function toggleNewPlaylistFields() {
      const mode = document.getElementById('merge-mode').value;
      document.getElementById('new-playlist-fields').style.display = (mode === 'new') ? 'grid' : 'none';
    }

    function startCompare() {
      const sp = document.getElementById('sp-input').value.trim();
      const yt = document.getElementById('yt-input').value.trim();
      document.getElementById('btn-compare').disabled = true;
      document.getElementById('progress-container').style.display = 'block';
      document.getElementById('success-box').style.display = 'none';
      pywebview.api.start_compare(sp, yt);
    }

    window.onCompareComplete = function(summary) {
      document.getElementById('val-sp').innerText = summary.spotify_count.toLocaleString();
      document.getElementById('val-yt').innerText = summary.yt_count.toLocaleString();
      document.getElementById('val-only-sp').innerText = summary.only_in_spotify_count.toLocaleString();
      document.getElementById('val-only-yt').innerText = summary.only_in_yt_count.toLocaleString();
      document.getElementById('btn-merge').disabled = false;
    };

    function startMerge() {
      const target = document.getElementById('target-platform').value;
      const mode = document.getElementById('merge-mode').value;
      const name = document.getElementById('new-playlist-name').value;
      const privacy = document.getElementById('new-playlist-privacy').value;
      document.getElementById('btn-merge').disabled = true;
      document.getElementById('progress-container').style.display = 'block';
      document.getElementById('success-box').style.display = 'none';
      pywebview.api.start_merge(target, mode, name, privacy);
    }

    window.updateProgress = function(pct, text, completed, error, url, isCompare) {
      document.getElementById('progress-pct').innerText = pct + '%';
      document.getElementById('progress-fill').style.width = pct + '%';
      const detail = document.getElementById('status-detail');
      detail.innerText = text;
      detail.style.color = error ? '#ff6b60' : '#a0a0b2';

      if (error) {
        document.getElementById('btn-compare').disabled = false;
        document.getElementById('btn-merge').disabled = false;
      }
      if (completed) {
        document.getElementById('btn-compare').disabled = false;
        if (isCompare) {
          showBanner(text, false);
          document.getElementById('progress-container').style.display = 'none';
        } else {
          document.getElementById('btn-merge').disabled = false;
          document.getElementById('progress-container').style.display = 'none';
          document.getElementById('success-box').style.display = 'block';
          document.getElementById('success-desc').innerText = text;
          const link = document.getElementById('final-link');
          link.href = url;
          link.onclick = function(e) {
            e.preventDefault();
            pywebview.api.open_external_url(url);
          };
        }
      }
    };

    function fetchLogs() {
      pywebview.api.get_logs().then(logs => {
        if (!logs) return;
        const el = document.getElementById('logs-console');
        document.getElementById('log-count').innerText = logs.length + ' entries';

        // Do not overwrite DOM if user is currently highlighting text to copy manually
        const sel = window.getSelection();
        if (sel && sel.toString().length > 0 && el.contains(sel.anchorNode)) {
          return;
        }

        const atBottom = el.scrollHeight - el.scrollTop <= el.clientHeight + 40;
        el.innerHTML = logs.map(l =>
          `<div class="log-line"><span class="log-time">[${l.time}]</span> <span class="log-${l.level}">[${l.level}]</span> [${l.module}] ${escapeHtml(l.message)}</div>`
        ).join('');
        if (atBottom) el.scrollTop = el.scrollHeight;
      });
    }

    function copyLogs() {
      pywebview.api.copy_logs_to_clipboard().then(res => {
        if (res && res.success) {
          showBanner('Copied ' + res.count + ' log entries to clipboard!', false);
        } else {
          showBanner('Copy failed: ' + (res ? res.error : 'Unknown error'), true);
        }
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
