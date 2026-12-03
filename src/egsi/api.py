"""Loopback-only JSON API for the shadow-mode prototype."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from pydantic import ValidationError

from .models import UnifiedSurgicalState, jsonable
from .service import EGSIService

MAX_BODY_BYTES = 4 * 1024 * 1024


class EGSIHTTPServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address, service: EGSIService):
        super().__init__(address, EGSIRequestHandler)
        self.service = service


class EGSIRequestHandler(BaseHTTPRequestHandler):
    server: EGSIHTTPServer

    def log_message(self, format_string, *args):
        # Keep local service logs concise and avoid logging full medical payloads.
        print(f"[egsi-api] {self.address_string()} {args[0] if args else ''}")

    def _send(self, status: int, payload: dict):
        body = json.dumps(
            jsonable(payload), ensure_ascii=False, allow_nan=False, default=str
        ).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _body(self) -> dict:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError as error:
            raise ValueError("invalid Content-Length") from error
        if length < 0 or length > MAX_BODY_BYTES:
            raise ValueError("request body must be at most 4 MiB")
        try:
            value = json.loads(self.rfile.read(length) or b"{}")
        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            raise ValueError("request body must be valid JSON") from error
        if not isinstance(value, dict):
            raise ValueError("request body must be a JSON object")
        return value

    def do_GET(self):
        path = urlsplit(self.path)
        service = self.server.service
        try:
            if path.path == "/health":
                self._send(
                    200,
                    {
                        "status": "ok",
                        "mode": "shadow",
                        "execution_enabled": False,
                        "procedure": service.workflow.procedure,
                    },
                )
            elif path.path == "/api/state":
                self._send(200, {"state": service.current_state().model_dump(mode="json")})
            elif path.path == "/api/workflow":
                self._send(200, service.workflow.public_view())
            elif path.path == "/api/events":
                query = parse_qs(path.query)
                limit = int(query.get("limit", ["100"])[0])
                self._send(200, {"events": service.store.list_events(limit=limit)})
            else:
                self._send(404, {"error": "not found"})
        except (ValueError, TypeError) as error:
            self._send(400, {"error": str(error)})

    def do_POST(self):
        path = urlsplit(self.path).path
        service = self.server.service
        try:
            body = self._body()
            if path == "/api/state":
                state = UnifiedSurgicalState.model_validate(body)
                saved = service.update_state(state)
                self._send(200, {"state": saved.model_dump(mode="json")})
            elif path == "/api/decision":
                state = (
                    UnifiedSurgicalState.model_validate(body["state"])
                    if isinstance(body.get("state"), dict)
                    else None
                )
                result = service.decide(
                    state,
                    image_path=body.get("image_path"),
                    use_vlm=body.get("use_vlm") is True,
                )
                self._send(200, result)
            elif path == "/api/observe-frame":
                if not body.get("image_path"):
                    raise ValueError("image_path is required")
                self._send(200, service.observe_frame(body["image_path"]))
            elif path == "/api/retrieve":
                stage_id = body.get("stage_id")
                if stage_id is not None and not isinstance(stage_id, str):
                    raise ValueError("stage_id must be a string")
                result = service.retrieve(
                    str(body.get("query", "")),
                    document_type=str(body.get("document_type", "guideline")),
                    top_k=int(body.get("top_k", 5)),
                    stage_id=stage_id,
                )
                self._send(200, {"evidence": result})
            elif path == "/api/validate":
                self._send(200, service.validate(body.get("proposed_task")))
            else:
                self._send(404, {"error": "not found"})
        except ValidationError as error:
            self._send(422, {"error": "state validation failed", "details": error.errors()})
        except (ValueError, TypeError, RuntimeError, OSError) as error:
            self._send(400, {"error": str(error)})


def serve(service: EGSIService, *, host: str = "127.0.0.1", port: int = 8090):
    if host not in ("127.0.0.1", "localhost", "::1"):
        raise ValueError("the EGSI API must bind to a loopback address")
    with EGSIHTTPServer((host, port), service) as server:
        print(
            f"EGSI shadow-mode API: http://{host}:{server.server_port} "
            "(no robot execution endpoint)",
            flush=True,
        )
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
