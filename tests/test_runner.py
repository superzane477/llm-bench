import json
import tempfile
from http.server import HTTPServer, BaseHTTPRequestHandler
from threading import Thread
from pathlib import Path

import yaml

from llm_bench.client import AIClient
from llm_bench.runner import BenchRunner, load_suite, SuiteConfig, TaskConfig


class MockHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(length)) if length else {}
        model = body.get("model", "unknown")
        self._json_response({
            "choices": [{"message": {"content": f"Output by {model}"}}],
            "model": model,
            "usage": {"prompt_tokens": 10, "completion_tokens": 20, "total_tokens": 30},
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
    Thread(target=server.serve_forever, daemon=True).start()
    return server, port


class TestBenchRunner:
    def setup_method(self):
        self.server, self.port = _start_server()
        self.client = AIClient(api_key="test-key", base_url=f"http://127.0.0.1:{self.port}")

    def teardown_method(self):
        self.client.close()
        self.server.shutdown()

    def test_run_basic(self):
        suite = SuiteConfig(
            suite="test",
            models=["model-a", "model-b"],
            tasks=[TaskConfig(name="t1", prompt="Do something")],
            runs_per_model=2,
        )
        runner = BenchRunner(self.client)
        results = runner.run(suite)
        assert len(results) == 4  # 1 task x 2 models x 2 runs
        assert results[0].task == "t1"
        assert results[0].model == "model-a"
        assert results[0].latency_ms > 0

    def test_model_override(self):
        suite = SuiteConfig(suite="t", models=["a"], tasks=[TaskConfig(name="t1", prompt="P")], runs_per_model=1)
        runner = BenchRunner(self.client)
        results = runner.run(suite, model_override=["override"])
        assert len(results) == 1
        assert results[0].model == "override"

    def test_runs_override(self):
        suite = SuiteConfig(suite="t", models=["a"], tasks=[TaskConfig(name="t1", prompt="P")], runs_per_model=1)
        runner = BenchRunner(self.client)
        results = runner.run(suite, runs_override=5)
        assert len(results) == 5


class TestLoadSuite:
    def test_load_yaml(self):
        content = {
            "suite": "test-suite",
            "models": ["m1", "m2"],
            "runs_per_model": 2,
            "tasks": [
                {"name": "task1", "prompt": "Do X"},
                {"name": "task2", "prompt": "Do Y"},
            ],
        }
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            yaml.dump(content, f)
            path = f.name
        suite = load_suite(path)
        assert suite.suite == "test-suite"
        assert len(suite.models) == 2
        assert len(suite.tasks) == 2
        assert suite.runs_per_model == 2
        Path(path).unlink()
