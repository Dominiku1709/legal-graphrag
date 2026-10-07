"""llm_backends.call qua MAY CHU GIA cuc bo (khong ra mang): dung tham so gui di cho tung cong, doc dung so token,
bo the <think>, va tu lui ve temperature mac dinh khi mo hinh Claude tu choi temperature."""
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

pytest.importorskip("openai")
pytest.importorskip("anthropic")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import llm_backends  # noqa: E402

SEEN = []


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        SEEN.append((self.path, body))
        if self.path.endswith("/chat/completions"):
            return self._send(200, {"id": "x", "object": "chat.completion", "created": 0, "model": body["model"],
                                    "choices": [{"index": 0, "finish_reason": "stop", "message": {
                                        "role": "assistant", "content": "<think>...</think>Đáp [L.D1]."}}],
                                    "usage": {"prompt_tokens": 123, "completion_tokens": 7, "total_tokens": 130}})
        if self.path.endswith("/messages/count_tokens"):
            return self._send(200, {"input_tokens": 456})
        if self.path.endswith("/messages"):
            if body["model"] == "claude-khong-temp" and "temperature" in body:
                return self._send(400, {"type": "error", "error": {"type": "invalid_request_error",
                                                                     "message": "temperature is not supported"}})
            return self._send(200, {"id": "m", "type": "message", "role": "assistant", "model": body["model"],
                                    "stop_reason": "end_turn", "stop_sequence": None,
                                    "content": [{"type": "text", "text": "Đáp [L.D1]."}],
                                    "usage": {"input_tokens": 321, "output_tokens": 9}})
        return self._send(404, {})


@pytest.fixture(scope="module", autouse=True)
def server():
    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{srv.server_address[1]}"
    mp = pytest.MonkeyPatch()
    for k, v in {"NO_PROXY": "127.0.0.1,localhost", "no_proxy": "127.0.0.1,localhost", "VLLM_BASE_URL": url + "/v1",
                 "OLLAMA_BASE_URL": url + "/v1", "OPENAI_BASE_URL": url + "/v1", "OPENAI_API_KEY": "gia",
                 "ANTHROPIC_BASE_URL": url, "ANTHROPIC_API_KEY": "gia"}.items():
        mp.setenv(k, v)
    yield
    mp.undo()
    srv.shutdown()


def test_vllm_tat_suy_nghi_qwen3_va_bo_the_think():
    r = llm_backends.call("vllm:Qwen/Qwen3-8B", "S", "U", 600)
    path, body = SEEN[-1]
    assert r["text"] == "Đáp [L.D1]." and (r["in_tok"], r["out_tok"]) == (123, 7)
    assert body["temperature"] == 0 and body["chat_template_kwargs"] == {"enable_thinking": False}


def test_openai_mo_hinh_suy_luan_khong_gui_temperature():
    llm_backends.call("openai:gpt-5-mini", "S", "U", 600)
    body = SEEN[-1][1]
    assert "temperature" not in body and body["reasoning_effort"] == "minimal" and body["max_completion_tokens"] == 600


def test_anthropic_temperature_0_va_lui_ve_mac_dinh():
    r = llm_backends.call("anthropic:claude-haiku-4-5", "S", "U", 600)
    assert SEEN[-1][1]["temperature"] == 0 and r["tham_so"]["temperature"] == 0 and r["in_tok"] == 321
    r = llm_backends.call("anthropic:claude-khong-temp", "S", "U", 600)
    assert "temperature" not in SEEN[-1][1] and r["tham_so"]["temperature"].startswith("mac_dinh")
    assert llm_backends.count_claude("claude-sonnet-5", "S", "U") == 456
