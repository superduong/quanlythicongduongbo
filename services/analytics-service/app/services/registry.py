from pathlib import Path
from typing import Any

import yaml

REGISTRY_PATH = Path(__file__).resolve().parents[2] / "metrics" / "registry.yaml"


class MetricDefinition:
    def __init__(self, metric_id: str, data: dict[str, Any]):
        self.id = metric_id
        self.label = data["label"]
        self.description = data.get("description", "")
        self.dimensions = data.get("dimensions", [])
        self.measures = data.get("measures", [])
        self.default_chart = data.get("default_chart", "bar")
        self.sql = data["sql"].strip()


_registry: dict[str, MetricDefinition] | None = None


def load_registry() -> dict[str, MetricDefinition]:
    global _registry
    if _registry is None:
        with open(REGISTRY_PATH, encoding="utf-8") as f:
            raw = yaml.safe_load(f)
        _registry = {
            k: MetricDefinition(k, v) for k, v in raw.get("metrics", {}).items()
        }
    return _registry


def get_metric(metric_id: str) -> MetricDefinition:
    reg = load_registry()
    if metric_id not in reg:
        raise KeyError(f"Unknown metric: {metric_id}")
    return reg[metric_id]


def list_metrics() -> list[MetricDefinition]:
    return list(load_registry().values())
