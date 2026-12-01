import json
from pathlib import Path
from threading import Thread
from urllib.request import Request, urlopen

from egsi.api import EGSIHTTPServer
from egsi.service import EGSIService


def test_loopback_api_health_and_shadow_decision(tmp_path):
    project_root = Path(__file__).resolve().parents[1]
    service = EGSIService(
        root=project_root,
        db_path=tmp_path / "state.sqlite3",
        qdrant_path=tmp_path / "qdrant",
    )
    server = EGSIHTTPServer(("127.0.0.1", 0), service)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base_url = f"http://127.0.0.1:{server.server_port}"
    try:
        with urlopen(f"{base_url}/health") as response:
            health = json.load(response)
        request = Request(
            f"{base_url}/api/decision",
            data=b"{}",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request) as response:
            result = json.load(response)
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)

    assert health["execution_enabled"] is False
    assert result["decision"]["proposed_task"] is None
    assert result["decision"]["execution_authorized"] is False
