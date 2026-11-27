"""Cross-application integration checks using controlled HTTP fixtures (no demo_app import)."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading
import urllib.request

from agent.config import BASE_DIR, settings
from agent.services.application_context import load_application_context
from agent.services.execution import validate_execution_target


class _HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            body = b'<!doctype html><title>External AUT</title><nav><a data-testid="nav-cart">Cart <span data-testid="cart-count">0</span></a></nav>'
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_response(404)
        self.end_headers()

    def log_message(self, format, *args):
        return


def test_relocated_application_context_is_loaded_and_preserved():
    ctx_path = settings.get_application_context_path().resolve()
    assert ctx_path == (BASE_DIR / "config" / "application_context.json").resolve()
    assert ctx_path.is_file()

    ctx = load_application_context()
    assert ctx.get("application_name") == "ShopEase"
    assert ctx.get("base_url") == "http://127.0.0.1:5001"
    assert ctx.get("regression_story_ids") == [36, 37, 38, 39, 40, 41, 42, 43, 44, 45]
    assert "routes" in ctx and "workflows" in ctx


def test_external_http_aut_target_validation_without_embedded_app_imports():
    server = ThreadingHTTPServer(("127.0.0.1", 0), _HealthHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base_url = f"http://127.0.0.1:{server.server_port}"
        assert validate_execution_target(base_url, "local-demo", "") is None
        with urllib.request.urlopen(base_url + "/", timeout=5) as resp:
            html = resp.read().decode("utf-8")
            assert resp.status == 200
            assert 'data-testid="cart-count"' in html
    finally:
        server.shutdown()
        thread.join(timeout=5)
        server.server_close()
