import threading
import urllib.parse
from http.server import HTTPServer, BaseHTTPRequestHandler
from typing import Optional, Dict, Tuple
from src.logger import get_logger

logger = get_logger()

OAUTH_PORT = 8765
SPOTIFY_REDIRECT_URI = f"http://127.0.0.1:{OAUTH_PORT}/callback/spotify"
GOOGLE_REDIRECT_URI = f"http://127.0.0.1:{OAUTH_PORT}/callback/google"

SUCCESS_HTML = """<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Authentication Complete</title>
<style>
  body { background: #0c0c12; color: #f0f0f5; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; display: flex; align-items: center; justify-content: center; height: 100vh; margin: 0; }
  .box { background: #161624; border: 1px solid #2c2c42; border-radius: 16px; padding: 36px 44px; text-align: center; box-shadow: 0 16px 40px rgba(0,0,0,0.6); max-width: 420px; }
  .icon { font-size: 48px; margin-bottom: 12px; }
  h2 { margin: 0 0 8px 0; color: #34c759; }
  p { color: #9c9cb2; font-size: 14px; line-height: 1.5; }
</style>
</head>
<body>
  <div class="box">
    <div class="icon">✅</div>
    <h2>Signed In Successfully!</h2>
    <p>You can close this browser tab now and return to <strong>Spotify &harr; YouTube Music Merger</strong>.</p>
  </div>
  <script>setTimeout(() => window.close(), 2500);</script>
</body>
</html>"""

ERROR_HTML = """<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Authentication Failed</title>
<style>
  body { background: #0c0c12; color: #f0f0f5; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; display: flex; align-items: center; justify-content: center; height: 100vh; margin: 0; }
  .box { background: #161624; border: 1px solid #4a2626; border-radius: 16px; padding: 36px 44px; text-align: center; max-width: 420px; }
  .icon { font-size: 48px; margin-bottom: 12px; }
  h2 { margin: 0 0 8px 0; color: #ff6b60; }
  p { color: #9c9cb2; font-size: 14px; }
</style>
</head>
<body>
  <div class="box">
    <div class="icon">❌</div>
    <h2>Authentication Cancelled or Failed</h2>
    <p>{error}</p>
  </div>
</body>
</html>"""


class _ReusableHTTPServer(HTTPServer):
    allow_reuse_address = True


def wait_for_oauth_callback(expected_path: str, timeout: int = 180) -> Tuple[Optional[str], Optional[str]]:
    """
    Starts a temporary local HTTP server on 127.0.0.1:8765 and waits for a single
    OAuth callback on `expected_path` (e.g. '/callback/spotify' or '/callback/google').
    Returns (auth_code, error_message).
    """
    result: Dict[str, Optional[str]] = {"code": None, "error": None}
    done_event = threading.Event()

    class CallbackHandler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            # Silence default stderr HTTP logging
            pass

        def do_GET(self):
            parsed = urllib.parse.urlparse(self.path)
            if parsed.path != expected_path:
                self.send_response(404)
                self.end_headers()
                return

            params = urllib.parse.parse_qs(parsed.query)
            if "error" in params:
                err = params["error"][0]
                result["error"] = err
                body = ERROR_HTML.format(error=err).encode("utf-8")
                self.send_response(400)
            elif "code" in params:
                result["code"] = params["code"][0]
                body = SUCCESS_HTML.encode("utf-8")
                self.send_response(200)
            else:
                result["error"] = "No authorization code received."
                body = ERROR_HTML.format(error=result["error"]).encode("utf-8")
                self.send_response(400)

            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            done_event.set()

    server = _ReusableHTTPServer(("127.0.0.1", OAUTH_PORT), CallbackHandler)
    server.timeout = 1.0

    def _serve():
        while not done_event.is_set():
            server.handle_request()

    thread = threading.Thread(target=_serve, daemon=True)
    thread.start()

    logger.info(f"OAuth callback server listening on http://127.0.0.1:{OAUTH_PORT}{expected_path}")
    finished = done_event.wait(timeout=timeout)
    try:
        server.server_close()
    except Exception:
        pass

    if not finished:
        return None, "Login timed out after 3 minutes. Please try again."
    return result["code"], result["error"]
