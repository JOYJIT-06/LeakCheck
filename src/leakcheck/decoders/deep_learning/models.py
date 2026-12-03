"""Optional PyTorch EEG architectures (EEGNet, ShallowConvNet, DeepConvNet, FBCNet)."""

from __future__ import annotations

from typing import Any


def is_torch_available() -> bool:
    """Return True if PyTorch is importable in the current environment."""
    import importlib.util

    return importlib.util.find_spec("torch") is not None


def require_torch() -> Any:
    """Import and return torch, or raise an actionable optional-dependency error."""
    try:
        import torch  # type: ignore

        return torch
    except ImportError as exc:
        raise ImportError(
            "PyTorch is required for deep learning decoders. Install it with: pip install 'leakcheck[dl]'"
        ) from exc


DL_DECODERS = ("eegnet", "shallow", "deep", "fbcnet")


def _build_models_namespace():
    torch = require_torch()
    nn = torch.nn

    class _EEGNet(nn.Module):
        def __init__(
            self,
            n_channels: int,
            n_times: int,
            n_classes: int = 2,
            F1: int = 8,
            D: int = 2,
            F2: int = 16,
            kernel_length: int = 32,
            dropout: float = 0.25,
        ) -> None:
            super().__init__()
            pad = kernel_length // 2
            self.block1 = nn.Sequential(
                nn.Conv2d(1, F1, (1, kernel_length), padding=(0, pad), bias=False),
                nn.BatchNorm2d(F1),
                nn.Conv2d(F1, F1 * D, (n_channels, 1), groups=F1, bias=False),
                nn.BatchNorm2d(F1 * D),
                nn.ELU(),
                nn.AvgPool2d((1, 4)),
                nn.Dropout(dropout),
            )
            self.block2 = nn.Sequential(
                nn.Conv2d(F1 * D, F1 * D, (1, 16), padding=(0, 8), groups=F1 * D, bias=False),
                nn.Conv2d(F1 * D, F2, (1, 1), bias=False),
                nn.BatchNorm2d(F2),
                nn.ELU(),
                nn.AvgPool2d((1, 8)),
                nn.Dropout(dropout),
            )
            with torch.no_grad():
                dummy = torch.zeros(1, 1, n_channels, n_times)
                flat_dim = int(self.block2(self.block1(dummy)).flatten(1).shape[1])
            self.classifier = nn.Linear(flat_dim, n_classes)

        def forward(self, x):
            x = x.unsqueeze(1)
            x = self.block2(self.block1(x))
            return self.classifier(x.flatten(1))

    class _ShallowConvNet(nn.Module):
        def __init__(self, n_channels: int, n_times: int, n_classes: int = 2, n_filters: int = 20, dropout: float = 0.5) -> None:
            super().__init__()
            k_t = min(25, max(5, n_times // 4))
            p_t = min(35, max(5, n_times // 8))
            s_t = max(2, min(10, n_times // 16))
            self.features = nn.Sequential(
                nn.Conv2d(1, n_filters, (1, k_t), bias=False),
                nn.Conv2d(n_filters, n_filters, (n_channels, 1), bias=False),
                nn.BatchNorm2d(n_filters),
            )
            self.pool = nn.AvgPool2d((1, p_t), stride=(1, s_t))
            self.drop = nn.Dropout(dropout)
            with torch.no_grad():
                dummy = torch.zeros(1, 1, n_channels, n_times)
                z = self.pool(self.features(dummy) ** 2)
                flat_dim = int(z.flatten(1).shape[1])
            self.classifier = nn.Linear(flat_dim, n_classes)

        def forward(self, x):
            x = self.features(x.unsqueeze(1))
            x = torch.log(torch.clamp(self.pool(x * x), min=1e-6))
            return self.classifier(self.drop(x.flatten(1)))

    class _DeepConvNet(nn.Module):
        def __init__(self, n_channels: int, n_times: int, n_classes: int = 2, dropout: float = 0.5) -> None:
            super().__init__()
            self.block1 = nn.Sequential(
                nn.Conv2d(1, 25, (1, 5), bias=False),
                nn.Conv2d(25, 25, (n_channels, 1), bias=False),
                nn.BatchNorm2d(25),
                nn.ELU(),
                nn.MaxPool2d((1, 2), stride=(1, 2)),
                nn.Dropout(dropout),
            )
            self.block2 = nn.Sequential(
                nn.Conv2d(25, 50, (1, 5), bias=False),
                nn.BatchNorm2d(50),
                nn.ELU(),
                nn.MaxPool2d((1, 2), stride=(1, 2)),
                nn.Dropout(dropout),
            )
            with torch.no_grad():
                dummy = torch.zeros(1, 1, n_channels, n_times)
                flat_dim = int(self.block2(self.block1(dummy)).flatten(1).shape[1])
            self.classifier = nn.Linear(flat_dim, n_classes)

        def forward(self, x):
            x = self.block2(self.block1(x.unsqueeze(1)))
            return self.classifier(x.flatten(1))

    class _FBCNet(nn.Module):
        def __init__(
            self,
            n_channels: int,
            n_times: int,
            n_classes: int = 2,
            n_bands: int = 4,
            m_filters: int = 8,
            stride_factor: int = 4,
        ) -> None:
            super().__init__()
            self.n_bands = n_bands
            self.scb = nn.Sequential(
                nn.Conv2d(n_bands, m_filters * n_bands, (n_channels, 1), groups=n_bands, bias=False),
                nn.BatchNorm2d(m_filters * n_bands),
                nn.SiLU(),
            )
            self.stride_factor = max(1, min(stride_factor, n_times))
            self.classifier = nn.Linear(m_filters * n_bands * self.stride_factor, n_classes)

        def forward(self, x):
            # Support 3D (B, C, T) by replicating across n_bands or 4D (B, n_bands, C, T)
            if x.ndim == 3:
                x = x.unsqueeze(1).repeat(1, self.n_bands, 1, 1)
            x = self.scb(x).squeeze(2)  # (B, m*n_bands, T)
            seg_len = max(1, x.shape[-1] // self.stride_factor)
            x = x[:, :, : seg_len * self.stride_factor].reshape(x.shape[0], x.shape[1], self.stride_factor, seg_len)
            log_var = torch.log(torch.clamp(x.var(dim=-1, unbiased=False), min=1e-6))
            return self.classifier(log_var.flatten(1))

    return {
        "eegnet": _EEGNet,
        "shallow": _ShallowConvNet,
        "deep": _DeepConvNet,
        "fbcnet": _FBCNet,
    }


def build_dl_model(name: str, *, n_channels: int, n_times: int, n_classes: int = 2, **kwargs: Any) -> Any:
    """Instantiate a PyTorch EEG decoder by canonical name."""
    key = name.lower()
    registry = _build_models_namespace()
    if key not in registry:
        raise ValueError(f"Unknown DL decoder '{name}'. Available: {DL_DECODERS}")
    return registry[key](n_channels=n_channels, n_times=n_times, n_classes=n_classes, **kwargs)
