import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from threading import Thread

from llm_bench.client import AIClient, ChatMessage


MOCK_MODELS = [
    {"id": "gpt-5.4", "name": "GPT-5.4", "owned_by": "openai"},
    {"id": "claude-sonnet-4.6", "name": "Claude Sonnet 4.6", "owned_by": "anthropic"},
    {"id": "gemini-3.1-pro", "name": "Gemini 3.1 Pro", "owned_by": "google"},
]


class MockHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_GET(self):
        if self.path == "/models":
            self._json_response({"data": MOCK_MODELS})

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length)) if length else {}
        model = body.get("model", "unknown")
        self._json_response({
            "choices": [{"message": {"content": f"Response from {model}: def fizzbuzz():\n  for i in range(1,101):\n    print(i)"}}],
            "model": model,
            "usage": {"prompt_tokens": 15, "completion_tokens": 25, "total_tokens": 40},
        })

    def _json_response(self, data):
        out = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)


def _start_server():
    server = HTTPServer(("127.0.0.1", 0), MockHandler)
    port = server.server_address[1]
    t = Thread(target=server.serve_forever, daemon=True)
    t.start()
    return server, port


class TestAIClient:
    def setup_method(self):
        self.server, self.port = _start_server()
        self.client = AIClient(api_key="test-key", base_url=f"http://127.0.0.1:{self.port}")

    def teardown_method(self):
        self.client.close()
        self.server.shutdown()

    def test_fetch_models(self):
        models = self.client.fetch_models()
        assert len(models) == 3
        assert models[0].id == "gpt-5.4"
        assert models[2].provider == "google"

    def test_chat(self):
        resp = self.client.chat("gpt-5.4", [ChatMessage(role="user", content="Hi")])
        assert "Response from gpt-5.4" in resp.content
        assert resp.model == "gpt-5.4"
        assert resp.prompt_tokens == 15
        assert resp.completion_tokens == 25
