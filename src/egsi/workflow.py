"""Inspectable workflow taxonomy/graph loader."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


class WorkflowError(ValueError):
    pass


class WorkflowGraph:
    def __init__(self, definition: dict[str, Any]):
        self.definition = definition
        self.procedure = definition.get("procedure", "")
        self.status = definition.get("status", "unverified")
        self.source = definition.get("source", {})
        nodes = definition.get("nodes", [])
        if not isinstance(nodes, list):
            raise WorkflowError("workflow nodes must be a list")
        self.nodes = {}
        for node in nodes:
            if not isinstance(node, dict) or not node.get("id"):
                raise WorkflowError("every workflow node needs an id")
            if node["id"] in self.nodes:
                raise WorkflowError(f"duplicate workflow node id: {node['id']}")
            self.nodes[node["id"]] = node
        self.transitions = definition.get("transitions", [])
        if not isinstance(self.transitions, list):
            raise WorkflowError("workflow transitions must be a list")
        for edge in self.transitions:
            if edge.get("from") not in self.nodes or edge.get("to") not in self.nodes:
                raise WorkflowError("workflow transition references an unknown node")

    @classmethod
    def load(cls, path: str | Path) -> "WorkflowGraph":
        with Path(path).open(encoding="utf-8") as stream:
            data = yaml.safe_load(stream)
        if not isinstance(data, dict):
            raise WorkflowError("workflow file must contain a YAML mapping")
        return cls(data)

    def by_title(self, title: str | None) -> dict[str, Any] | None:
        if not title:
            return None
        normalized = title.casefold().strip()
        return next(
            (
                node
                for node in self.nodes.values()
                if node.get("title", "").casefold().strip() == normalized
            ),
            None,
        )

    def candidate_tasks(self, stage_id: str | None) -> list[str]:
        node = self.nodes.get(stage_id or "")
        if not node:
            return []
        tasks = node.get("candidate_tasks", [])
        return [str(task) for task in tasks if isinstance(task, (str, int))]

    def neighbors(self, node_id: str | None) -> list[dict[str, Any]]:
        if not node_id:
            return []
        neighbor_ids = {
            edge["to"] for edge in self.transitions if edge.get("from") == node_id
        }
        return [self.nodes[node_id] for node_id in sorted(neighbor_ids)]

    def public_view(self) -> dict[str, Any]:
        return {
            "procedure": self.procedure,
            "status": self.status,
            "source": self.source,
            "nodes": list(self.nodes.values()),
            "transitions": self.transitions,
        }
