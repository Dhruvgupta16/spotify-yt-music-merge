DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Spotify &lt;-&gt; YouTube Music Merger</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      background: #0f0f1a;
      color: #e2e8f0;
      user-select: text;
      overflow-x: hidden;
      font-size: 13px;
    }
    .app-wrap { max-width: 1040px; margin: 0 auto; padding: 20px 24px 40px; }
    
    /* Header */
    .header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;
      padding-bottom: 14px;
      border-bottom: 1px solid #232338;
    }
    .brand { display: flex; align-items: center; gap: 12px; }
    .brand-icon {
      width: 38px; height: 38px; border-radius: 10px;
      background: linear-gradient(135deg, #1db954 0%, #ff0000 100%);
      display: flex; align-items: center; justify-content: center;
      font-size: 18px; font-weight: bold; color: white;
    }
    .title { font-size: 20px; font-weight: 700; color: #fff; letter-spacing: -0.3px; }
    .subtitle { font-size: 12px; color: #8c8ca1; margin-top: 2px; }

    /* Safety banner */
    .safety-badge {
      display: flex; align-items: center; gap: 8px;
      background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.3);
      padding: 7px 12px; border-radius: 8px; font-size: 11px; color: #6ee7b7;
      font-weight: 500; margin-bottom: 16px;
    }

    /* Account Status Bar */
    .accounts-bar {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 14px;
      margin-bottom: 16px;
    }
    .acct-card {
      background: #181828;
      border: 1px solid #28283f;
      border-radius: 12px;
      padding: 12px 16px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .acct-info { display: flex; align-items: center; gap: 10px; }
    .dot { width: 9px; height: 9px; border-radius: 50%; background: #555; }
    .dot.on { background: #10b981; box-shadow: 0 0 8px rgba(16, 185, 129, 0.4); }
    .acct-name { font-weight: 600; font-size: 13px; }

    /* Buttons */
    .btn {
      background: #1db954; color: #fff; border: none; border-radius: 8px;
      padding: 7px 14px; font-size: 12px; font-weight: 600; cursor: pointer;
      display: inline-flex; align-items: center; gap: 6px; transition: all 0.15s;
    }
    .btn:hover { background: #1ed760; filter: brightness(1.05); }
    .btn-yt { background: #ff0000; }
    .btn-yt:hover { background: #e60000; }
    .btn-secondary { background: #28283f; color: #cbd5e1; }
    .btn-secondary:hover { background: #343452; color: #fff; }
    .btn-primary-big {
      background: linear-gradient(135deg, #1db954 0%, #0d9488 100%);
      color: #fff; font-size: 14px; padding: 12px 24px; border-radius: 10px;
      border: none; font-weight: 700; cursor: pointer; width: 100%;
      box-shadow: 0 4px 14px rgba(29, 185, 84, 0.3); transition: all 0.2s;
    }
    .btn-primary-big:hover { transform: translateY(-1px); box-shadow: 0 6px 18px rgba(29, 185, 84, 0.4); }
    .btn-sm { padding: 5px 11px; font-size: 11px; }

    /* Status Banner */
    .msg-banner {
      padding: 10px 14px; border-radius: 8px; font-size: 12px;
      margin-bottom: 16px; display: none; line-height: 1.4;
    }
    .msg-banner.error { background: rgba(239, 68, 68, 0.15); border: 1px solid #ef4444; color: #fca5a5; }
    .msg-banner.success { background: rgba(16, 185, 129, 0.15); border: 1px solid #10b981; color: #6ee7b7; }

    /* Cards */
    .section-box {
      background: #141422;
      border: 1px solid #232338;
      border-radius: 14px;
      padding: 18px 20px;
      margin-bottom: 18px;
    }
    .section-title {
      font-size: 14px; font-weight: 700; color: #f1f5f9;
      margin-bottom: 14px; display: flex; align-items: center; justify-content: space-between;
    }
    .two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }

    /* Form inputs */
    .form-group { margin-bottom: 10px; }
    .form-group label {
      display: flex; justify-content: space-between; align-items: center;
      font-size: 11px; font-weight: 600; color: #94a3b8; margin-bottom: 6px;
      text-transform: uppercase; letter-spacing: 0.5px;
    }
    input[type="text"], select {
      width: 100%; background: #1c1c30; border: 1px solid #2e2e4a;
      border-radius: 8px; padding: 9px 12px; color: #fff; font-size: 12px;
      outline: none; transition: border-color 0.2s;
    }
    input[type="text"]:focus, select:focus { border-color: #1db954; }

    .action-row { display: flex; gap: 8px; margin-top: 8px; align-items: center; }

    /* Stats Grid */
    .stats-grid {
      display: grid;
      grid-template-columns: repeat(5, 1fr);
      gap: 10px;
      margin-bottom: 16px;
    }
    .stat-card {
      background: #1a1a2e; border: 1px solid #282844;
      border-radius: 10px; padding: 12px 10px; text-align: center;
    }
    .stat-val { font-size: 22px; font-weight: 800; color: #fff; margin-bottom: 2px; }
    .stat-lbl { font-size: 10px; color: #94a3b8; font-weight: 600; text-transform: uppercase; }

    /* Tracks Preview Table */
    .table-container {
      max-height: 240px; overflow-y: auto; border: 1px solid #24243a;
      border-radius: 8px; background: #11111d; margin-top: 10px;
    }
    table { width: 100%; border-collapse: collapse; font-size: 12px; }
    th {
      background: #171727; padding: 8px 12px; text-align: left;
      font-weight: 600; color: #94a3b8; position: sticky; top: 0; z-index: 10;
      border-bottom: 1px solid #282840;
    }
    td { padding: 7px 12px; border-bottom: 1px solid #1a1a28; color: #cbd5e1; }
    tr:hover td { background: #18182b; }

    /* Tab switcher */
    .tab-bar { display: flex; gap: 8px; margin-bottom: 8px; }
    .tab-btn {
      background: #1e1e32; border: 1px solid #2e2e4a; border-radius: 6px;
      padding: 5px 12px; font-size: 11px; font-weight: 600; color: #94a3b8; cursor: pointer;
    }
    .tab-btn.active { background: #1db954; color: #fff; border-color: #1db954; }

    /* Progress Bar */
    .progress-box { display: none; margin-top: 14px; }
    .progress-track {
      height: 8px; background: #222238; border-radius: 4px; overflow: hidden; margin-bottom: 6px;
    }
    .progress-fill {
      height: 100%; background: linear-gradient(90deg, #1db954, #10b981);
      width: 0%; transition: width 0.3s ease;
    }
    .progress-text { font-size: 11px; color: #94a3b8; text-align: center; }

    /* Logs Console */
    .logs-header {
      display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;
    }
    .logs-console {
      background: #08080f; border: 1px solid #1f1f33; border-radius: 8px;
      padding: 6px 8px; height: 145px; overflow-y: auto; font-family: Consolas, monospace;
      font-size: 11px; line-height: 1.45; color: #94a3b8;
    }
    .log-item {
      display: flex; align-items: baseline; justify-content: space-between;
      padding: 3px 6px; border-radius: 4px; margin-bottom: 2px;
      cursor: pointer; transition: background 0.12s ease;
      user-select: text; -webkit-user-select: text;
    }
    .log-item:hover {
      background: rgba(255, 255, 255, 0.08);
    }
    .log-item.info { color: #94a3b8; }
    .log-item.warning { color: #fbbf24; }
    .log-item.error { color: #f87171; background: rgba(239, 68, 68, 0.12); }
    .log-item-text {
      flex: 1; word-break: break-all; margin-right: 8px;
      user-select: text; -webkit-user-select: text;
    }
    .log-item-action {
      opacity: 0; font-size: 10px; color: #38bdf8; white-space: nowrap;
      user-select: none; transition: opacity 0.15s ease;
    }
    .log-item:hover .log-item-action {
      opacity: 1;
    }

    /* Modal for Browsing Songs */
    .modal-overlay {
      position: fixed; inset: 0; background: rgba(0,0,0,0.8);
      display: none; align-items: center; justify-content: center; z-index: 999;
      padding: 20px;
    }
    .modal-content {
      background: #161626; border: 1px solid #2e2e48; border-radius: 14px;
      width: 100%; max-width: 720px; max-height: 84vh; display: flex; flex-direction: column;
      box-shadow: 0 10px 30px rgba(0,0,0,0.5);
    }
    .modal-head {
      display: flex; justify-content: space-between; align-items: center;
      padding: 14px 18px; border-bottom: 1px solid #26263e;
    }
    .modal-title { font-weight: 700; font-size: 14px; }
    .modal-close {
      background: none; border: none; color: #888; font-size: 18px; cursor: pointer;
    }
    .modal-close:hover { color: #fff; }
    .modal-body { padding: 14px 18px; overflow-y: auto; flex: 1; }
  </style>
</head>
<body>
  <div class="app-wrap">
    <!-- Header -->
    <div class="header">
      <div class="brand">
        <div class="brand-icon">⇄</div>
        <div>
          <div class="title">Spotify &lt;—&gt; YouTube Music Merger</div>
          <div class="subtitle">Bidirectionally compare playlists and sync missing songs with zero hassle</div>
        </div>
      </div>
    </div>

    <!-- Safety Guarantee -->
    <div class="safety-badge">
      <span>🛡️</span>
      <span><strong>Safety Guarantee:</strong> 100% Non-destructive mode. Existing playlists and tracks will <strong>never</strong> be deleted or overwritten.</span>
    </div>

    <!-- Accounts Bar -->
    <div class="accounts-bar">
      <div class="acct-card">
        <div class="acct-info">
          <div class="dot" id="sp-dot"></div>
          <span class="acct-name" id="sp-label">Spotify: Not signed in</span>
        </div>
        <div id="sp-actions" style="display:flex; gap:6px;">
          <button class="btn btn-primary btn-sm" onclick="loginSpotify()">Sign In</button>
          <button class="btn btn-secondary btn-sm" onclick="importSpotifyFile()">📂 Import CSV</button>
        </div>
      </div>

      <div class="acct-card">
        <div class="acct-info">
          <div class="dot" id="yt-dot"></div>
          <span class="acct-name" id="yt-label">YouTube Music: Checking...</span>
        </div>
        <div id="yt-actions">
          <button class="btn btn-yt btn-sm" onclick="loginYouTube()">Sign In</button>
        </div>
      </div>
    </div>

    <!-- Status Banner -->
    <div class="msg-banner" id="status-banner"></div>

    <!-- Step 1: Select Playlists -->
    <div class="section-box">
      <div class="section-title">Step 1: Select Your Playlists</div>
      <div class="two-col">
        <!-- Spotify Column -->
        <div>
          <div class="form-group">
            <label>
              <span>Spotify Playlist</span>
              <span id="sp-loaded-badge" style="color:#10b981; font-weight:normal; text-transform:none;"></span>
            </label>
            <input type="text" id="sp-input" placeholder="Paste Spotify Playlist URL (public/unlisted) or import CSV...">
          </div>
          <div class="action-row">
            <button class="btn btn-secondary btn-sm" onclick="importSpotifyFile()">📂 Import CSV / JSON</button>
            <button class="btn btn-secondary btn-sm" onclick="browseSpotifySongs()">👁️ Browse Songs</button>
          </div>
        </div>

        <!-- YouTube Music Column -->
        <div>
          <div class="form-group">
            <label>
              <span>YouTube Music Playlist</span>
              <span id="yt-loaded-badge" style="color:#10b981; font-weight:normal; text-transform:none;"></span>
            </label>
            <input type="text" id="yt-input" placeholder="Paste YouTube Music Playlist URL (public/unlisted/link)...">
          </div>
          <div class="action-row">
            <button class="btn btn-secondary btn-sm" onclick="browseYouTubeSongs()">👁️ Browse Songs</button>
          </div>
        </div>
      </div>

      <div style="margin-top:16px;">
        <button class="btn-primary-big" onclick="startCompare()" id="btn-compare">
          🔍 Compare Playlists
        </button>
      </div>
    </div>

    <!-- Step 2: Comparison Result -->
    <div class="section-box" id="result-box" style="display:none;">
      <div class="section-title">Step 2: Comparison Results</div>
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-val" id="stat-sp">0</div>
          <div class="stat-lbl">Spotify Songs</div>
        </div>
        <div class="stat-card">
          <div class="stat-val" id="stat-yt">0</div>
          <div class="stat-lbl">YouTube Songs</div>
        </div>
        <div class="stat-card">
          <div class="stat-val" id="stat-both" style="color:#10b981;">0</div>
          <div class="stat-lbl">In Both</div>
        </div>
        <div class="stat-card">
          <div class="stat-val" id="stat-missing-yt" style="color:#f59e0b;">0</div>
          <div class="stat-lbl">Missing in YouTube</div>
        </div>
        <div class="stat-card">
          <div class="stat-val" id="stat-missing-sp" style="color:#f59e0b;">0</div>
          <div class="stat-lbl">Missing in Spotify</div>
        </div>
      </div>

      <!-- Preview missing tabs & search filter -->
      <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:10px; gap:10px; flex-wrap:wrap;">
        <div class="tab-bar" style="margin-bottom:0;">
          <button class="tab-btn active" id="tab-btn-sp" onclick="switchTab('sp')">
            Songs Missing in YouTube Music (<span id="count-missing-yt">0</span>)
          </button>
          <button class="tab-btn" id="tab-btn-yt" onclick="switchTab('yt')">
            Songs Missing in Spotify (<span id="count-missing-sp">0</span>)
          </button>
        </div>
        <input type="text" id="missing-search" placeholder="🔍 Filter missing songs..." oninput="filterMissingSongs()" style="padding:6px 12px; font-size:11px; background:#0e0e18; border:1px solid #2e2e48; border-radius:6px; color:#fff; min-width:210px;">
      </div>

      <div class="table-container" id="tab-content-sp">
        <table>
          <thead><tr><th>#</th><th>Song Title</th><th>Artist</th></tr></thead>
          <tbody id="tbody-sp"></tbody>
        </table>
      </div>

      <div class="table-container" id="tab-content-yt" style="display:none;">
        <table>
          <thead><tr><th>#</th><th>Song Title</th><th>Artist</th></tr></thead>
          <tbody id="tbody-yt"></tbody>
        </table>
      </div>
    </div>

    <!-- Step 3: Merge Options -->
    <div class="section-box" id="merge-box" style="display:none;">
      <div class="section-title">Step 3: Choose Merge Action</div>
      
      <div class="two-col" style="margin-bottom:14px;">
        <div class="form-group">
          <label>Merge Action</label>
          <select id="merge-direction" onchange="onMergeDirectionChange()">
            <option value="master_youtube" selected>★ Create Master Merged Playlist on YouTube Music (All Songs Combined)</option>
            <option value="to_youtube">Add Missing Songs Into YouTube Music</option>
            <option value="master_spotify">★ Create Master Merged Playlist on Spotify (All Songs Combined)</option>
            <option value="to_spotify">Add Missing Songs Into Spotify</option>
            <option value="both_ways">Sync Both Ways (Make Both Identical)</option>
          </select>
        </div>
        <div class="form-group">
          <label>Destination Playlist</label>
          <select id="merge-mode" onchange="toggleNewPlaylistFields()">
            <option value="new">Create Brand New Merged Playlist (Recommended &amp; 100% Safe)</option>
            <option value="existing">Add (Append) Directly Into Existing Playlist</option>
          </select>
        </div>
      </div>

      <div class="form-group" id="new-playlist-fields">
        <label>New Playlist Name</label>
        <input type="text" id="new-pl-name" value="Master Merged Playlist">
      </div>

      <button class="btn-primary-big" onclick="startMerge()" id="btn-merge">
        ⚡ Start Merge
      </button>

      <div class="progress-box" id="progress-box">
        <div class="progress-track">
          <div class="progress-fill" id="progress-fill"></div>
        </div>
        <div class="progress-text" id="progress-text">Processing...</div>
      </div>
    </div>

    <!-- Live Activity Logs -->
    <div class="section-box">
      <div class="logs-header">
        <span style="font-weight:700; color:#f1f5f9;">📋 Live Activity Logs</span>
        <div style="display:flex; gap:8px; align-items:center;">
          <span style="font-size:11px; color:#666;" id="log-count">0 entries</span>
          <button class="btn btn-secondary btn-sm" onclick="copyLogs()">📋 Copy All Logs</button>
          <button class="btn btn-secondary btn-sm" onclick="clearLogsUI()">🗑 Clear</button>
        </div>
      </div>
      <div class="logs-console" id="logs-console"></div>
    </div>
  </div>

  <!-- Browse Songs Modal -->
  <div class="modal-overlay" id="browse-modal">
    <div class="modal-content">
      <div class="modal-head">
        <div class="modal-title" id="browse-modal-title">Playlist Songs</div>
        <button class="modal-close" onclick="closeBrowseModal()">✕</button>
      </div>
      <div class="modal-body">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px; gap:10px; flex-wrap:wrap;">
          <input type="text" id="browse-search" placeholder="🔍 Search by song title or artist..." oninput="renderBrowseSongs()" style="flex:1; min-width:220px; padding:7px 10px; font-size:12px; background:#0e0e18; border:1px solid #2e2e48; border-radius:6px; color:#fff;">
          <div style="display:flex; align-items:center; gap:8px;">
            <label style="font-size:11px; color:#94a3b8; margin:0; text-transform:none;">Sort by:</label>
            <select id="browse-sort" onchange="renderBrowseSongs()" style="padding:6px 10px; font-size:11px; background:#0e0e18; border:1px solid #2e2e48; border-radius:6px; color:#cbd5e1; cursor:pointer;">
              <option value="original">Original Order (As Fetched)</option>
              <option value="reverse">Reverse Order (Newest First)</option>
              <option value="title_asc">Title (A → Z)</option>
              <option value="title_desc">Title (Z → A)</option>
              <option value="artist_asc">Artist (A → Z)</option>
              <option value="artist_desc">Artist (Z → A)</option>
            </select>
          </div>
        </div>
        <div style="margin-bottom:8px; font-size:11px; color:#94a3b8; display:flex; justify-content:space-between;" id="browse-modal-summary"></div>
        <div class="table-container" style="max-height:52vh;">
          <table>
            <thead><tr><th>#</th><th>Song Title</th><th>Artist</th></tr></thead>
            <tbody id="browse-modal-tbody"></tbody>
          </table>
        </div>
      </div>
    </div>
  </div>

  <script>
    let comparisonData = null;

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
          spDot.className = 'dot on';
          spLbl.innerText = 'Spotify: ' + state.spotify_user;
          spAct.innerHTML = `
            <button class="btn btn-secondary btn-sm" onclick="disconnectSpotify()">Log Out</button>
            <button class="btn btn-secondary btn-sm" onclick="importSpotifyFile()">📂 Import CSV</button>
          `;
        } else {
          spDot.className = 'dot';
          spLbl.innerText = 'Spotify: Not signed in';
          spAct.innerHTML = `
            <button class="btn btn-primary btn-sm" onclick="loginSpotify()">Sign In</button>
            <button class="btn btn-secondary btn-sm" onclick="importSpotifyFile()">📂 Import CSV</button>
          `;
        }

        const ytDot = document.getElementById('yt-dot');
        const ytLbl = document.getElementById('yt-label');
        const ytAct = document.getElementById('yt-actions');
        if (state.youtube_authenticated) {
          ytDot.className = 'dot on';
          ytLbl.innerText = 'YouTube Music: ' + state.youtube_user;
          ytAct.innerHTML = '<button class="btn btn-secondary btn-sm" onclick="disconnectYouTube()">Log Out</button>';
        } else {
          ytDot.className = 'dot';
          ytLbl.innerText = 'YouTube Music: Not signed in';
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
      showBanner('Opening file browser to select CSV or JSON file...', false);
      pywebview.api.import_spotify_file().then(res => {
        if (res.status === 'ok') {
          document.getElementById('sp-input').value = res.filename;
          document.getElementById('sp-loaded-badge').innerText = '✓ ' + res.count + ' songs loaded';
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
          openBrowseModal('YouTube Music Playlist Tracks', res.count, res.tracks);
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

      tbody.innerHTML = filtered.map((t, i) =>
        `<tr><td>${t._orig_idx}</td><td><strong>${escapeHtml(t.name)}</strong></td><td>${escapeHtml(t.artist)}</td></tr>`
      ).join('');
    }

    function closeBrowseModal() {
      document.getElementById('browse-modal').style.display = 'none';
    }

    function onMergeDirectionChange() {
      const dir = document.getElementById('merge-direction').value;
      const nameInput = document.getElementById('new-pl-name');
      const modeSelect = document.getElementById('merge-mode');
      if (dir === 'master_youtube') {
        nameInput.value = 'YouTube Music Master Playlist';
        modeSelect.value = 'new';
        toggleNewPlaylistFields();
      } else if (dir === 'master_spotify') {
        nameInput.value = 'Spotify Master Playlist';
        modeSelect.value = 'new';
        toggleNewPlaylistFields();
      }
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
      btn.innerText = '⏳ Comparing Playlists...';
      showBanner('Fetching and comparing playlists...', false);
      pywebview.api.compare_playlists(sp, yt);
    }

    window.onCompareSuccess = function(data) {
      comparisonData = data;
      document.getElementById('btn-compare').disabled = false;
      document.getElementById('btn-compare').innerText = '🔍 Compare Playlists';

      document.getElementById('stat-sp').innerText = data.spotify_count;
      document.getElementById('stat-yt').innerText = data.yt_count;
      document.getElementById('stat-both').innerText = data.both_count;
      document.getElementById('stat-missing-yt').innerText = data.only_in_spotify.length;
      document.getElementById('stat-missing-sp').innerText = data.only_in_yt.length;

      document.getElementById('count-missing-yt').innerText = data.only_in_spotify.length;
      document.getElementById('count-missing-sp').innerText = data.only_in_yt.length;

      document.getElementById('missing-search').value = '';
      filterMissingSongs();

      document.getElementById('result-box').style.display = 'block';
      document.getElementById('merge-box').style.display = 'block';
      showBanner('Comparison complete!', false);
    };

    window.onCompareError = function(err) {
      document.getElementById('btn-compare').disabled = false;
      document.getElementById('btn-compare').innerText = '🔍 Compare Playlists';
      showBanner('Comparison failed: ' + err, true);
    };

    function switchTab(tab) {
      document.getElementById('tab-btn-sp').className = 'tab-btn' + (tab === 'sp' ? ' active' : '');
      document.getElementById('tab-btn-yt').className = 'tab-btn' + (tab === 'yt' ? ' active' : '');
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
        spList = spList.filter(t => (t.name || '').toLowerCase().includes(q) || (t.artist || '').toLowerCase().includes(q));
      }
      tbodySp.innerHTML = spList.length ? spList.map((t, i) =>
        `<tr><td>${i+1}</td><td><strong>${escapeHtml(t.name)}</strong></td><td>${escapeHtml(t.artist)}</td></tr>`
      ).join('') : `<tr><td colspan="3" style="text-align:center; color:#666; padding:14px;">${q ? 'No songs match your search.' : 'No missing songs! All Spotify songs are in YouTube Music.'}</td></tr>`;

      // Filter YouTube missing in Spotify
      const tbodyYt = document.getElementById('tbody-yt');
      let ytList = comparisonData.only_in_yt || [];
      if (q) {
        ytList = ytList.filter(t => (t.title || '').toLowerCase().includes(q) || (t.artist || '').toLowerCase().includes(q));
      }
      tbodyYt.innerHTML = ytList.length ? ytList.map((t, i) =>
        `<tr><td>${i+1}</td><td><strong>${escapeHtml(t.title)}</strong></td><td>${escapeHtml(t.artist)}</td></tr>`
      ).join('') : `<tr><td colspan="3" style="text-align:center; color:#666; padding:14px;">${q ? 'No songs match your search.' : 'No missing songs! All YouTube Music songs are in Spotify.'}</td></tr>`;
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

    window.onMergeSuccess = function(msg) {
      document.getElementById('btn-merge').disabled = false;
      document.getElementById('progress-fill').style.width = '100%';
      document.getElementById('progress-text').innerText = 'Completed!';
      showBanner(msg, false);
    };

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
          return `<div class="log-item ${lvl}" onclick="copyLogLine(this, event)" title="Click to copy this log line">` +
                 `<span class="log-item-text">${escapeHtml(l)}</span>` +
                 `<span class="log-item-action">Copy</span>` +
                 `</div>`;
        }).join('');

        if (isAtBottom) {
          c.scrollTop = c.scrollHeight;
        }
      });
    }

    function copyLogLine(el, e) {
      const textEl = el.querySelector('.log-item-text');
      const text = textEl ? textEl.innerText : el.innerText;
      const act = el.querySelector('.log-item-action');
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
