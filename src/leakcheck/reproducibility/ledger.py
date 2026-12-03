"""End-to-end scientific evidence lineage tracking (REQ-NEW-3) and experiment reconstruction."""

from __future__ import annotations

import hashlib
import json
import platform
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import mne
import numpy as np
import scipy
import sklearn

import leakcheck._v1_core as emi
import leakcheck
from leakcheck.datasets.compatibility import get_compatibility_matrix_hash
from leakcheck.decoders.deep_learning import is_torch_available


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def collect_software_versions() -> dict[str, str | None]:
    torch_ver: str | None = None
    if is_torch_available():
        import torch  # type: ignore

        torch_ver = str(torch.__version__)
    return {
        "leakcheck": leakcheck.__version__,
        "emi": emi.__version__,
        "python": platform.python_version(),
        "numpy": np.__version__,
        "scipy": scipy.__version__,
        "scikit_learn": sklearn.__version__,
        "mne": mne.__version__,
        "torch": torch_ver,
    }


class EvidenceLedger:
    """Immutable provenance ledger linking experiment results to configs, splits, and checksums."""

    def __init__(
        self,
        *,
        experiment_id: str,
        dataset_id: str,
        config: dict[str, Any],
        dataset_sha256_manifest: str = "",
        split_manifest_sha256: str = "",
    ) -> None:
        self.experiment_id = experiment_id
        self.dataset_id = dataset_id
        self.config = config
        self.dataset_sha256_manifest = dataset_sha256_manifest
        self.split_manifest_sha256 = split_manifest_sha256
        self.created_utc = datetime.now(timezone.utc).isoformat()
        self.compatibility_matrix_hash = get_compatibility_matrix_hash()
        self.experiment_config_hash = sha256_bytes(
            json.dumps(config, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
        )
        self.software_versions = collect_software_versions()
        self.artifact_hashes: dict[str, str] = {}

    def register_artifact(self, rel_path: str, file_path: str | Path) -> str:
        digest = sha256_file(file_path)
        self.artifact_hashes[rel_path] = digest
        return digest

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": "1.0.0",
            "experiment_id": self.experiment_id,
            "created_utc": self.created_utc,
            "dataset_id": self.dataset_id,
            "dataset_sha256_manifest": self.dataset_sha256_manifest,
            "compatibility_matrix_hash": self.compatibility_matrix_hash,
            "experiment_config_hash": self.experiment_config_hash,
            "split_manifest_sha256": self.split_manifest_sha256,
            "software_versions": self.software_versions,
            "artifact_hashes": dict(sorted(self.artifact_hashes.items())),
        }

    def write(self, exp_dir: str | Path) -> Path:
        out_path = Path(exp_dir) / "evidence_manifest.json"
        out_path.write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")
        return out_path


def reconstruct(exp_dir: str | Path) -> dict[str, Any]:
    """Load an experiment directory and cryptographically verify every recorded artifact."""
    root = Path(exp_dir)
    manifest_path = root / "evidence_manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Missing evidence_manifest.json in {root}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    config_path = root / "config.json"
    config = json.loads(config_path.read_text(encoding="utf-8")) if config_path.exists() else {}

    mismatches: list[dict[str, str]] = []
    for rel_path, expected_sha in manifest.get("artifact_hashes", {}).items():
        target = root / rel_path
        if not target.exists():
            mismatches.append({"path": rel_path, "reason": "missing_file"})
            continue
        actual_sha = sha256_file(target)
        if actual_sha != expected_sha:
            mismatches.append({"path": rel_path, "reason": "sha256_mismatch", "expected": expected_sha, "actual": actual_sha})

    return {
        "valid": len(mismatches) == 0,
        "mismatches": mismatches,
        "manifest": manifest,
        "config": config,
    }
