"""LeakCheck V2 dataset management, compatibility matrix, and caching."""

from .adapters import (
    BNCI2014_001Dataset,
    BNCI2014_004Dataset,
    Cho2017Dataset,
    DEFAULT_REGISTRY,
    HighGammaDataset,
    OpenBMIDataset,
    PhysioNetDataset,
    Yang2025Dataset,
)
from .base import BaseEEGDataset, DatasetMetadata, SubjectData
from .cache import CacheManager, compute_config_fingerprint, compute_dataset_fingerprint
from .compatibility import (
    CompatibilityError,
    QuarantinedDatasetError,
    assert_dataset_eligible,
    get_compatibility_matrix,
    get_compatibility_matrix_hash,
    is_leakage_supported,
    is_validation_supported,
    normalize_design_id,
    normalize_leakage_id,
)
from .loaders import load_bdf, load_brainvision, load_edf, load_fif, load_gdf, load_mat, load_raw_file
from .registry import DatasetRegistry

__all__ = [
    "BNCI2014_001Dataset",
    "BNCI2014_004Dataset",
    "BaseEEGDataset",
    "CacheManager",
    "Cho2017Dataset",
    "CompatibilityError",
    "DEFAULT_REGISTRY",
    "DatasetMetadata",
    "DatasetRegistry",
    "HighGammaDataset",
    "OpenBMIDataset",
    "PhysioNetDataset",
    "QuarantinedDatasetError",
    "SubjectData",
    "Yang2025Dataset",
    "assert_dataset_eligible",
    "compute_config_fingerprint",
    "compute_dataset_fingerprint",
    "get_compatibility_matrix",
    "get_compatibility_matrix_hash",
    "is_leakage_supported",
    "is_validation_supported",
    "load_bdf",
    "load_brainvision",
    "load_edf",
    "load_fif",
    "load_gdf",
    "load_mat",
    "load_raw_file",
    "normalize_design_id",
    "normalize_leakage_id",
]
