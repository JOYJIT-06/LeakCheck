"""Extensible dataset registry for LeakCheck V2."""

from __future__ import annotations

from pathlib import Path
from typing import Type

from .base import BaseEEGDataset
from .compatibility import assert_dataset_eligible


class DatasetRegistry:
    """Registry mapping dataset IDs to BaseEEGDataset classes."""

    def __init__(self) -> None:
        self._adapters: dict[str, Type[BaseEEGDataset]] = {}

    def register(self, dataset_id: str, adapter_cls: Type[BaseEEGDataset]) -> None:
        if not issubclass(adapter_cls, BaseEEGDataset):
            raise TypeError(f"{adapter_cls} must subclass BaseEEGDataset")
        self._adapters[dataset_id] = adapter_cls

    def get(self, dataset_id: str, data_root: str | Path | None = None, *, allow_ineligible: bool = False) -> BaseEEGDataset:
        if not allow_ineligible:
            assert_dataset_eligible(dataset_id, benchmark_type="mi")
        if dataset_id not in self._adapters:
            raise KeyError(f"Dataset '{dataset_id}' is not registered. Registered: {sorted(self._adapters)}")
        return self._adapters[dataset_id](data_root=data_root)

    def list_datasets(self, include_ineligible: bool = False) -> list[str]:
        if include_ineligible:
            return sorted(self._adapters)
        out = []
        for ds_id, cls in sorted(self._adapters.items()):
            if cls.metadata.eligible_for_mi and not cls.metadata.quarantined:
                out.append(ds_id)
        return out
