"""Schema-v2 cache manager with dataset and preprocessing fingerprints."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from leakcheck._v1_core.cache import CACHE_SCHEMA_VERSION, load_cache, save_cache


def compute_config_fingerprint(config: dict[str, Any]) -> str:
    """Compute deterministic SHA-256 fingerprint for a preprocessing/dataset config."""
    canonical = json.dumps(config, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def compute_dataset_fingerprint(files: list[Path]) -> str:
    """Compute a deterministic fingerprint over sorted file paths and byte sizes."""
    records = []
    for p in sorted(files):
        if p.exists() and p.is_file():
            records.append({"name": p.name, "bytes": p.stat().st_size})
    return compute_config_fingerprint({"files": records})


class CacheManager:
    """Manage schema-v2 subject epoch caches with fingerprint invalidation."""

    def __init__(self, cache_dir: str | Path, dataset_id: str) -> None:
        self.cache_dir = Path(cache_dir)
        self.dataset_id = dataset_id
        self.dataset_cache_dir = self.cache_dir / dataset_id
        self.dataset_cache_dir.mkdir(parents=True, exist_ok=True)

    def path_for(self, subject_id: int) -> Path:
        return self.dataset_cache_dir / f"sub-{subject_id:03d}_epochs.npz"

    def save(
        self,
        subject_id: int,
        *,
        X: np.ndarray,
        y: np.ndarray,
        runs: np.ndarray,
        times: np.ndarray,
        sfreq: float,
        ch_names: list[str] | tuple[str, ...],
        sessions: np.ndarray | None = None,
        config_fingerprint: str = "",
        dataset_fingerprint: str = "",
        extra: dict[str, Any] | None = None,
    ) -> Path:
        extra_payload = dict(extra or {})
        extra_payload.update(
            {
                "cache_schema_version": CACHE_SCHEMA_VERSION,
                "config_fingerprint": config_fingerprint,
                "dataset_fingerprint": dataset_fingerprint,
            }
        )
        return save_cache(
            self.path_for(subject_id),
            X=X,
            y=y,
            runs=runs,
            times=times,
            subject=subject_id,
            dataset=self.dataset_id,
            sessions=sessions,
            sfreq=sfreq,
            ch_names=list(ch_names),
            extra=extra_payload,
        )

    def is_valid(self, subject_id: int, *, expected_config_fingerprint: str | None = None) -> bool:
        path = self.path_for(subject_id)
        if not path.exists():
            return False
        try:
            payload = load_cache(path)
        except Exception:
            return False
        if expected_config_fingerprint is not None:
            extra_meta = payload.get("extra") or {}
            if extra_meta.get("config_fingerprint") != expected_config_fingerprint:
                return False
        return True

    def load(self, subject_id: int, *, expected_config_fingerprint: str | None = None) -> dict[str, Any]:
        if expected_config_fingerprint is not None and not self.is_valid(
            subject_id, expected_config_fingerprint=expected_config_fingerprint
        ):
            raise ValueError(f"Cache invalid or fingerprint mismatch for {self.dataset_id} sub-{subject_id:03d}")
        return load_cache(self.path_for(subject_id))

    def invalidate(self, subject_id: int | None = None) -> int:
        """Delete one subject's cache or all caches for this dataset; return deleted count."""
        if subject_id is not None:
            p = self.path_for(subject_id)
            if p.exists():
                p.unlink()
                return 1
            return 0
        removed = 0
        for p in self.dataset_cache_dir.glob("sub-*_epochs.npz"):
            p.unlink()
            removed += 1
        return removed
