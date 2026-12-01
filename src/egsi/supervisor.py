"""Evidence-bounded supervisor. It proposes/logs only and never executes."""

from __future__ import annotations

import base64
import json
import os
from pathlib import Path
from urllib.parse import urlparse

from .models import SupervisorDecision, UnifiedSurgicalState
from .rag import HybridRetriever
from .safety import SafetyValidator
from .workflow import WorkflowGraph


def _phase_label(state: UnifiedSurgicalState) -> str | None:
    if state.phase is None:
        return None
    value = state.phase.value
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return str(value.get("name") or value.get("label") or value.get("title") or "")
    return str(value)


class OpenAICompatibleVLM:
    """Optional local VLM client; remote hosts are denied unless explicitly enabled."""

    def __init__(self):
        self.base_url = os.getenv("VLM_BASE_URL", "http://127.0.0.1:8000/v1")
        self.model = os.getenv("VLM_MODEL", "Qwen/Qwen3-VL-8B-Instruct")
        self.api_key = os.getenv("VLM_API_KEY", "local")

    def _client(self):
        parsed = urlparse(self.base_url)
        host = parsed.hostname or ""
        local_hosts = {"localhost", "127.0.0.1", "::1"}
        if host not in local_hosts and os.getenv("EGSI_ALLOW_REMOTE_VLM") != "1":
            raise RuntimeError(
                "Sending surgical data to a remote VLM is disabled. "
                "Use a loopback endpoint or explicitly set EGSI_ALLOW_REMOTE_VLM=1."
            )
        try:
            from openai import OpenAI
        except ImportError as error:
            raise RuntimeError(
                'VLM inference needs the optional dependency: pip install -e ".[vlm]"'
            ) from error
        return OpenAI(base_url=self.base_url, api_key=self.api_key)

    @staticmethod
    def _image_data_url(path: str | Path) -> str:
        image_path = Path(path)
        if not image_path.is_file():
            raise FileNotFoundError(f"image not found: {image_path}")
        if image_path.stat().st_size > 20 * 1024 * 1024:
            raise ValueError("image must be 20 MiB or smaller")
        suffix = image_path.suffix.casefold()
        mime = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}.get(suffix)
        if mime is None:
            raise ValueError("only JPEG and PNG frame paths are supported")
        encoded = base64.b64encode(image_path.read_bytes()).decode("ascii")
        return f"data:{mime};base64,{encoded}"

    def decide(self, state: UnifiedSurgicalState, evidence: list[dict], image_path=None) -> dict:
        content: list[dict] = [
            {
                "type": "text",
                "text": json.dumps(
                    {
                        "task": "Return JSON only. Suggest a task only when explicitly supported by the supplied expert-reviewed guideline and workflow node.",
                        "state": state.model_dump(mode="json"),
                        "reviewed_guideline_evidence": evidence,
                        "safety": "This is shadow-mode research software. Never authorize or execute actions. If evidence, preconditions, or completion criteria are missing, return proposed_task null and request clarification.",
                    },
                    ensure_ascii=False,
                ),
            }
        ]
        if image_path:
            content.append(
                {"type": "image_url", "image_url": {"url": self._image_data_url(image_path)}}
            )
        response = self._client().chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "You are an evidence-bounded research assistant, not a clinician or robot controller. Do not infer that a phase is complete from its label.",
                },
                {"role": "user", "content": content},
            ],
            temperature=0,
            max_tokens=512,
        )
        text = response.choices[0].message.content or "{}"
        start, end = text.find("{"), text.rfind("}")
        if start < 0 or end < start:
            raise ValueError("VLM did not return a JSON object")
        result = json.loads(text[start : end + 1])
        if not isinstance(result, dict):
            raise ValueError("VLM response must be a JSON object")
        return result

    def observe_frame(self, image_path: str | Path) -> dict:
        """Extract frame-only hypotheses; these do not become approved state."""
        content = [
            {
                "type": "text",
                "text": (
                    "Inspect this single laparoscopic frame for visible evidence only. "
                    "Do not infer a completed clinical task, recommend a next step, "
                    "diagnose a complication, or issue an instruction. Use null/empty "
                    "when uncertain. Return JSON with `findings` (array of objects "
                    "with category: anatomy|instrument|phase|visibility, label, "
                    "confidence 0..1, visual_evidence) and `limitations` (array)."
                ),
            },
            {
                "type": "image_url",
                "image_url": {"url": self._image_data_url(image_path)},
            },
        ]
        response = self._client().chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a frame-description component for an offline surgical research prototype, not a clinician.",
                },
                {"role": "user", "content": content},
            ],
            temperature=0,
            max_tokens=512,
        )
        text = response.choices[0].message.content or "{}"
        start, end = text.find("{"), text.rfind("}")
        if start < 0 or end < start:
            raise ValueError("VLM did not return a JSON object")
        result = json.loads(text[start : end + 1])
        if not isinstance(result, dict):
            raise ValueError("VLM response must be a JSON object")
        valid_categories = {"anatomy", "instrument", "phase", "visibility"}
        findings = []
        for item in result.get("findings", []):
            if not isinstance(item, dict) or item.get("category") not in valid_categories:
                continue
            confidence = item.get("confidence")
            if not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
                confidence = None
            findings.append(
                {
                    "category": item["category"],
                    "label": str(item.get("label") or ""),
                    "confidence": confidence,
                    "visual_evidence": str(item.get("visual_evidence") or ""),
                    "provenance": "model_inference",
                    "expert_reviewed": False,
                }
            )
        limitations = result.get("limitations", [])
        if not isinstance(limitations, list):
            limitations = []
        return {
            "findings": findings,
            "limitations": [str(item) for item in limitations[:20]],
            "frame_name": Path(image_path).name,
            "state_updated": False,
            "execution_authorized": False,
        }


class SurgicalSupervisor:
    def __init__(
        self,
        workflow: WorkflowGraph,
        retriever: HybridRetriever,
        validator: SafetyValidator | None = None,
        vlm: OpenAICompatibleVLM | None = None,
    ):
        self.workflow = workflow
        self.retriever = retriever
        self.validator = validator or SafetyValidator(workflow)
        self.vlm = vlm or OpenAICompatibleVLM()

    def retrieve_experience(
        self, query: str, *, top_k: int = 5
    ):
        # Explicit method keeps observed demonstrations out of guideline reasoning.
        return self.retriever.retrieve(
            query,
            document_type="experience",
            procedure="laparoscopic_gastrectomy",
            top_k=top_k,
        )

    def decide(
        self,
        state: UnifiedSurgicalState,
        *,
        image_path: str | Path | None = None,
        use_vlm: bool = False,
    ) -> tuple[SupervisorDecision, dict]:
        phase = _phase_label(state)
        node = self.workflow.by_title(phase)
        search_query = " ".join(
            [
                state.procedure,
                phase or "",
                " ".join(str(item.value) for item in state.anatomy),
                " ".join(str(item.value) for item in state.instruments),
                str(state.surgeon_intent.value) if state.surgeon_intent else "",
            ]
        ).strip()
        evidence = self.retriever.retrieve(
            search_query,
            document_type="guideline",
            procedure=state.procedure,
            stage_id=node.get("id") if node else None,
            top_k=5,
        )
        known_evidence = {item.evidence_id for item in evidence}
        uncertainty = []
        if not phase:
            uncertainty.append("No current surgical phase observation is available.")
        if not evidence:
            uncertainty.append("No expert-reviewed guideline evidence is indexed.")
        if not node:
            uncertainty.append("The current phase is not mapped to a workflow node.")
        elif not node.get("candidate_tasks"):
            uncertainty.append("The current workflow node has no reviewed candidate tasks.")
        if state.is_stale():
            uncertainty.append("The unified state is stale.")

        payload: dict = {}
        if use_vlm and evidence and node and node.get("candidate_tasks"):
            try:
                payload = self.vlm.decide(
                    state,
                    [item.model_dump(mode="json") for item in evidence],
                    image_path=image_path,
                )
            except (RuntimeError, ValueError, OSError) as error:
                uncertainty.append(f"VLM unavailable or response invalid: {error}")

        allowed_ids = [item.evidence_id for item in evidence]
        raw_task = payload.get("proposed_task")
        proposed_task = raw_task if isinstance(raw_task, str) and raw_task.strip() else None
        raw_ids = payload.get("evidence_ids")
        requested_ids = raw_ids if isinstance(raw_ids, list) else []
        raw_uncertainty = payload.get("uncertainty")
        model_uncertainty = (
            [str(item) for item in raw_uncertainty]
            if isinstance(raw_uncertainty, list)
            else []
        )
        raw_clarification = payload.get("needs_clarification")
        decision = SupervisorDecision(
            current_phase=phase,
            proposed_task=proposed_task,
            rationale=str(
                payload.get("rationale")
                or (
                    "No task proposed. This prototype needs an expert-reviewed guideline, "
                    "workflow preconditions, and task candidates before it can make a "
                    "guideline-grounded suggestion."
                )
            ),
            evidence_ids=[
                identifier
                for identifier in requested_ids
                if isinstance(identifier, str) and identifier in known_evidence
            ]
            or allowed_ids,
            uncertainty=uncertainty + model_uncertainty,
            needs_clarification=bool(
                raw_clarification
                if isinstance(raw_clarification, bool)
                else not bool(evidence and node and node.get("candidate_tasks"))
            ),
            requires_confirmation=True,
            execution_authorized=False,
            mode="shadow",
        )
        validation = self.validator.validate(decision.proposed_task, state)
        # The validator result is returned alongside the immutable shadow decision.
        return decision, {
            "validation": validation.model_dump(mode="json"),
            "retrieved_evidence": [item.model_dump(mode="json") for item in evidence],
            "model_used": bool(payload),
        }
