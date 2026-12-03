"""Optional PyTorch deep-learning decoders for LeakCheck V2 ([dl] extra)."""

from .models import DL_DECODERS, build_dl_model, is_torch_available, require_torch
from .trainer import TorchEEGClassifier

__all__ = [
    "DL_DECODERS",
    "TorchEEGClassifier",
    "build_dl_model",
    "is_torch_available",
    "require_torch",
]
