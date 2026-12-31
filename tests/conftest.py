"""Ál-LLM-szerver a tesztekhez: OpenAI-kompatibilis /chat/completions végpont, előre megadott válaszokkal.

Így a CI valódi API-kulcs és hálózat nélkül is ellenőrizni tudja a klienst.
"""
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class AlSzerver:
    def __init__(self):
        self.valaszok = []   # (státusz, tartalom) párok sorban
        self.keresek = []    # {"path", "headers", "body"}
        szerver = self

        class Kezelo(BaseHTTPRequestHandler):
            def do_POST(self):
                hossz = int(self.headers.get("Content-Length", 0))
                torzs = json.loads(self.rfile.read(hossz) or b"{}")
                szerver.keresek.append({"path": self.path, "headers": dict(self.headers), "body": torzs})
                statusz, tartalom = szerver.valaszok.pop(0) if szerver.valaszok else (500, "nincs több válasz")
                if statusz == 200:
                    adat = {"choices": [{"index": 0, "message": {"role": "assistant", "content": tartalom}}]}
                else:
                    adat = {"error": {"message": tartalom}}
                kimenet = json.dumps(adat).encode()
                self.send_response(statusz)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(kimenet)))
                self.end_headers()
                self.wfile.write(kimenet)

            def log_message(self, *a):
                pass

        self.httpd = HTTPServer(("127.0.0.1", 0), Kezelo)
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.httpd.server_port}/v1"


@pytest.fixture
def llm(monkeypatch):
    s = AlSzerver()
    monkeypatch.setenv("LLM_BASE_URL", s.url + "/")
    monkeypatch.setenv("LLM_API_KEY", "teszt-kulcs")
    monkeypatch.setenv("LLM_MODEL", "teszt-modell")
    monkeypatch.setattr(time, "sleep", lambda mp: None)  # az újrapróbálás ne várjon a tesztben
    yield s
    s.httpd.shutdown()
