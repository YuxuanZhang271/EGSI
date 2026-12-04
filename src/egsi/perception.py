"""JSON-safe SCOPE observations and image-space candidates."""

from __future__ import annotations

import math


INSTRUMENT_IDS = {12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 25, 27}


def polygon_centroid(points: list[list[float]]) -> tuple[float, float] | None:
    if len(points) < 3:
        if not points:
            return None
        return (
            sum(point[0] for point in points) / len(points),
            sum(point[1] for point in points) / len(points),
        )
    area2 = cx = cy = 0.0
    for index, point in enumerate(points):
        next_point = points[(index + 1) % len(points)]
        cross = point[0] * next_point[1] - next_point[0] * point[1]
        area2 += cross
        cx += (point[0] + next_point[0]) * cross
        cy += (point[1] + next_point[1]) * cross
    if abs(area2) < 1e-8:
        return (
            sum(point[0] for point in points) / len(points),
            sum(point[1] for point in points) / len(points),
        )
    return cx / (3.0 * area2), cy / (3.0 * area2)


def serialize_detections(
    detections, categories: dict[int, str], width: int, height: int
) -> list[dict]:
    rows = []
    for item in detections:
        polygon = [list(map(float, point)) for point in item.polygon]
        if len(polygon) > 100:
            stride = math.ceil(len(polygon) / 100)
            polygon = polygon[::stride]
        x1, y1, x2, y2 = map(int, item.bounds)
        center = polygon_centroid(polygon) or ((x1 + x2) / 2, (y1 + y2) / 2)
        rows.append(
            {
                "class_id": int(item.class_id),
                "label": categories.get(int(item.class_id), f"class-{item.class_id}"),
                "confidence": round(float(item.confidence), 4),
                "bounds": [x1, y1, x2, y2],
                "center_px": [round(center[0], 1), round(center[1], 1)],
                "center_norm": [
                    round(center[0] / max(1, width), 5),
                    round(center[1] / max(1, height), 5),
                ],
                "polygon": polygon,
            }
        )
    return rows


def serialize_refined_masks(
    masks, categories: dict[int, str], width: int, height: int
) -> list[dict]:
    if not masks:
        return []
    import cv2

    rows = []
    for class_id, mask in masks.items():
        mask_height, mask_width = mask.shape[:2]
        contours, _ = cv2.findContours(
            mask.astype("uint8"), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        scale_x = width / max(1, mask_width)
        scale_y = height / max(1, mask_height)
        for contour in contours:
            points = contour.reshape(-1, 2).tolist()
            if len(points) < 3:
                continue
            stride = max(1, math.ceil(len(points) / 100))
            polygon = [
                [round(point[0] * scale_x, 1), round(point[1] * scale_y, 1)]
                for point in points[::stride]
            ]
            rows.append(
                {
                    "class_id": int(class_id),
                    "label": categories.get(int(class_id), f"class-{class_id}"),
                    "polygon": polygon,
                }
            )
    return rows


def target_candidates(detections: list[dict], width: int, height: int) -> list[dict]:
    tools = [item for item in detections if item["class_id"] in INSTRUMENT_IDS]
    if not tools:
        return []

    weights = [max(0.01, item["confidence"]) for item in tools]
    total_weight = sum(weights)
    center_x = sum(
        item["center_px"][0] * weight for item, weight in zip(tools, weights)
    ) / total_weight
    center_y = sum(
        item["center_px"][1] * weight for item, weight in zip(tools, weights)
    ) / total_weight
    candidates = [
        {
            "id": "workspace_centroid",
            "label": "confidence-weighted centroid of segmented instrument masks",
            "x_px": round(center_x, 1),
            "y_px": round(center_y, 1),
            "x_norm": round(center_x / max(1, width), 5),
            "y_norm": round(center_y / max(1, height), 5),
            "basis_labels": sorted({item["label"] for item in tools}),
        }
    ]
    x1 = min(item["bounds"][0] for item in tools)
    y1 = min(item["bounds"][1] for item in tools)
    x2 = max(item["bounds"][2] for item in tools)
    y2 = max(item["bounds"][3] for item in tools)
    bbox_x, bbox_y = (x1 + x2) / 2, (y1 + y2) / 2
    candidates.append(
        {
            "id": "instrument_region_bbox_center",
            "label": "center of the bounding box enclosing segmented instruments",
            "x_px": round(bbox_x, 1),
            "y_px": round(bbox_y, 1),
            "x_norm": round(bbox_x / max(1, width), 5),
            "y_norm": round(bbox_y / max(1, height), 5),
            "basis_labels": sorted({item["label"] for item in tools}),
        }
    )
    for index, item in enumerate(
        sorted(tools, key=lambda row: row["confidence"], reverse=True)[:6]
    ):
        candidates.append(
            {
                "id": f"tool_center_{index + 1}",
                "label": f"center of {item['label']} mask",
                "x_px": item["center_px"][0],
                "y_px": item["center_px"][1],
                "x_norm": item["center_norm"][0],
                "y_norm": item["center_norm"][1],
                "basis_labels": [item["label"]],
            }
        )
    return candidates


# Keep the private names used by the original EGSI replay tests and API.
_polygon_centroid = polygon_centroid
_serialize_detections = serialize_detections
_target_candidates = target_candidates
