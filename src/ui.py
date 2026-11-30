DASHBOARD_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Spotify to YouTube Music</title>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
  body { background: #0f0f13; color: #f0f0f5; min-height: 100vh; display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 24px; }
  .card { background: #181822; border: 1px solid #2a2a3c; border-radius: 16px; width: 100%; max-width: 680px; padding: 32px; box-shadow: 0 16px 40px rgba(0,0,0,0.5); }
  .header { display: flex; align-items: center; gap: 16px; margin-bottom: 24px; }
  .logo-box { width: 52px; height: 52px; border-radius: 12px; background: linear-gradient(135deg, #1DB954 0%, #FF0000 100%); display: flex; align-items: center; justify-content: center; font-size: 26px; }
  h1 { font-size: 24px; font-weight: 700; color: #fff; }
  .subtitle { color: #8e8ea0; font-size: 14px; margin-top: 4px; }
  .stats-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; margin-bottom: 28px; }
  .stat-card { background: #20202e; border: 1px solid #2f2f45; border-radius: 12px; padding: 14px 18px; }
  .stat-val { font-size: 22px; font-weight: 700; color: #fff; }
  .stat-val.highlight { color: #1DB954; }
  .stat-lbl { font-size: 13px; color: #8e8ea0; margin-top: 2px; }
  .auth-banner { background: #232334; border: 1px solid #383850; border-radius: 12px; padding: 18px; display: flex; align-items: center; justify-content: space-between; margin-bottom: 24px; }
  .auth-info { display: flex; align-items: center; gap: 12px; }
  .auth-badge { width: 12px; height: 12px; border-radius: 50%; background: #ff3b30; }
  .auth-badge.connected { background: #34c759; box-shadow: 0 0 10px #34c759; }
  .auth-text { font-size: 14px; font-weight: 500; }
  .btn { background: #1DB954; color: #fff; border: none; border-radius: 10px; padding: 12px 22px; font-size: 14px; font-weight: 600; cursor: pointer; transition: all 0.2s; display: inline-flex; align-items: center; gap: 8px; text-decoration: none; }
  .btn:hover { background: #1aa34a; transform: translateY(-1px); }
  .btn-yt { background: #FF0000; }
  .btn-yt:hover { background: #cc0000; }
  .btn:disabled { opacity: 0.4; cursor: not-allowed; transform: none; }
  .form-group { margin-bottom: 18px; }
  label { display: block; font-size: 13px; font-weight: 600; color: #aaa; margin-bottom: 6px; }
  input, select { width: 100%; background: #20202e; border: 1px solid #333348; border-radius: 10px; padding: 12px 14px; color: #fff; font-size: 14px; outline: none; transition: border-color 0.2s; }
  input:focus, select:focus { border-color: #1DB954; }
  .progress-wrap { margin-top: 24px; display: none; }
  .progress-bar-bg { width: 100%; height: 10px; background: #222233; border-radius: 5px; overflow: hidden; margin-top: 8px; }
  .progress-bar-fill { height: 100%; width: 0%; background: linear-gradient(90deg, #1DB954, #FF0000); transition: width 0.3s; }
  .status-text { font-size: 13px; color: #aaa; margin-top: 8px; font-weight: 500; }
  .success-box { margin-top: 20px; padding: 16px; background: rgba(52, 199, 89, 0.1); border: 1px solid rgba(52, 199, 89, 0.3); border-radius: 12px; display: none; }
  .success-title { font-weight: 700; color: #34c759; margin-bottom: 8px; font-size: 15px; }
</style>
</head>
<body>
  <div class="card">
    <div class="header">
      <div class="logo-box">🎵</div>
      <div>
        <h1>Music Library Syncer</h1>
        <div class="subtitle">Merge YouTube Music & Spotify with smart deduplication</div>
      </div>
    </div>

    <div class="stats-grid">
      <div class="stat-card">
        <div class="stat-val" id="val-yt">-</div>
        <div class="stat-lbl">Original YouTube Tracks</div>
      </div>
      <div class="stat-card">
        <div class="stat-val" id="val-spotify">-</div>
        <div class="stat-lbl">Spotify Liked Songs Analyzed</div>
      </div>
      <div class="stat-card">
        <div class="stat-val" id="val-dupes">-</div>
        <div class="stat-lbl">Duplicates Skipped</div>
      </div>
      <div class="stat-card">
        <div class="stat-val highlight" id="val-total">-</div>
        <div class="stat-lbl">Total Final Playlist Size</div>
      </div>
    </div>

    <div class="auth-banner">
      <div class="auth-info">
        <div class="auth-badge" id="auth-indicator"></div>
        <div>
          <div class="auth-text" id="auth-status-text">Checking connection...</div>
          <div class="subtitle" id="auth-subtext" style="margin-top:2px;">Required to create playlists on your account</div>
        </div>
      </div>
      <button class="btn btn-yt" id="btn-login" onclick="startLogin()">Sign In with YouTube</button>
    </div>

    <div id="playlist-form">
      <div class="form-group">
        <label>New Playlist Name</label>
        <input type="text" id="playlist-name" value="Master Library (YT + Spotify)">
      </div>
      <div class="form-group">
        <label>Privacy Setting</label>
        <select id="playlist-privacy">
          <option value="UNLISTED" selected>Unlisted (Anyone with link)</option>
          <option value="PRIVATE">Private (Only you)</option>
          <option value="PUBLIC">Public</option>
        </select>
      </div>
      <button class="btn" id="btn-sync" style="width: 100%; justify-content: center; padding: 14px; font-size: 15px;" onclick="startSync()">
        ⚡ Build & Sync Merged Playlist
      </button>
    </div>

    <div class="progress-wrap" id="progress-container">
      <div style="display:flex; justify-content:space-between; font-size:13px; font-weight:600;">
        <span id="progress-phase">Uploading songs...</span>
        <span id="progress-pct">0%</span>
      </div>
      <div class="progress-bar-bg">
        <div class="progress-bar-fill" id="progress-fill"></div>
      </div>
      <div class="status-text" id="status-detail">Preparing...</div>
    </div>

    <div class="success-box" id="success-box">
      <div class="success-title">🎉 Playlist Created Successfully!</div>
      <p style="font-size:13px; color:#ccc; margin-bottom:12px;">All songs have been added in priority sequence.</p>
      <a href="#" target="_blank" class="btn btn-yt" id="final-link" style="padding:10px 18px; font-size:13px;">Open on YouTube Music ↗</a>
    </div>
  </div>

  <script>
    let isAuthed = false;

    window.addEventListener('pywebviewready', function() {
      pywebview.api.get_stats().then(data => {
        isAuthed = data.authenticated;
        updateAuthUI(isAuthed);
        if (data.summary) {
          if (data.summary.original_yt_count) document.getElementById('val-yt').innerText = data.summary.original_yt_count.toLocaleString();
          if (data.summary.spotify_liked_count) document.getElementById('val-spotify').innerText = data.summary.spotify_liked_count.toLocaleString();
          if (data.summary.matched_count) document.getElementById('val-dupes').innerText = data.summary.matched_count.toLocaleString();
          if (data.total) document.getElementById('val-total').innerText = data.total.toLocaleString();
        }
      });
    });

    function updateAuthUI(authed) {
      const ind = document.getElementById('auth-indicator');
      const text = document.getElementById('auth-status-text');
      const sub = document.getElementById('auth-subtext');
      const btn = document.getElementById('btn-login');
      const syncBtn = document.getElementById('btn-sync');

      if (authed) {
        ind.className = 'auth-badge connected';
        text.innerText = 'Connected to YouTube Music';
        sub.innerText = 'Ready to sync tracks to your account';
        btn.innerText = '✓ Connected';
        btn.disabled = true;
        btn.style.background = '#282836';
        syncBtn.disabled = false;
      } else {
        ind.className = 'auth-badge';
        text.innerText = 'Not Connected';
        sub.innerText = 'Sign in once to authorize playlist creation';
        btn.innerText = 'Sign In with YouTube';
        btn.disabled = false;
        syncBtn.disabled = true;
      }
    }

    function startLogin() {
      const btn = document.getElementById('btn-login');
      btn.innerText = 'Opening Sign In...';
      btn.disabled = true;
      pywebview.api.start_login();
    }

    function startSync() {
      const name = document.getElementById('playlist-name').value;
      const privacy = document.getElementById('playlist-privacy').value;
      document.getElementById('btn-sync').disabled = true;
      document.getElementById('progress-container').style.display = 'block';
      document.getElementById('success-box').style.display = 'none';
      pywebview.api.start_sync(name, privacy);
    }

    window.updateProgress = function(pct, text, completed, error, url) {
      document.getElementById('progress-pct').innerText = pct + '%';
      document.getElementById('progress-fill').style.width = pct + '%';
      document.getElementById('status-detail').innerText = text;

      if (error) {
        document.getElementById('status-detail').style.color = '#ff3b30';
        document.getElementById('btn-sync').disabled = false;
      }
      if (completed) {
        document.getElementById('progress-container').style.display = 'none';
        document.getElementById('success-box').style.display = 'block';
        const link = document.getElementById('final-link');
        link.href = url;
        link.onclick = function() { window.open(url); };
      }
    };
  </script>
</body>
</html>
"""
