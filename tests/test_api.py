import json
from pathlib import Path
from threading import Thread
from urllib.request import Request, urlopen

import yaml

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


def test_retrieve_api_filters_dataset_observations_by_stage(tmp_path):
    knowledge = tmp_path / "knowledge"
    (knowledge / "dataset_observations").mkdir(parents=True)
    (knowledge / "workflow_graph.yaml").write_text(
        yaml.safe_dump(
            {
                "procedure": "laparoscopic_gastrectomy",
                "nodes": [],
                "transitions": [],
            }
        ),
        encoding="utf-8",
    )
    (knowledge / "dataset_observations" / "clip.yaml").write_text(
        yaml.safe_dump(
            {
                "id": "gastro28-clip-1",
                "document_type": "dataset_observation",
                "title": "Hepatic artery exposure annotation",
                "procedure": "laparoscopic_gastrectomy",
                "text": "The doctor adjusts the liver retractor.",
                "metadata": {"stage_ids": ["phase_02"]},
                "source": {"expert_reviewed": False, "dataset_id": "Gastro28"},
            }
        ),
        encoding="utf-8",
    )
    service = EGSIService(
        root=tmp_path,
        db_path=tmp_path / "state.sqlite3",
        qdrant_path=tmp_path / "qdrant",
    )
    server = EGSIHTTPServer(("127.0.0.1", 0), service)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    request = Request(
        f"http://127.0.0.1:{server.server_port}/api/retrieve",
        data=json.dumps(
            {
                "query": "liver retractor",
                "document_type": "dataset_observation",
                "stage_id": "phase_02",
            }
        ).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urlopen(request) as response:
            result = json.load(response)
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)

    assert [item["evidence_id"] for item in result["evidence"]] == [
        "gastro28-clip-1"
    ]
