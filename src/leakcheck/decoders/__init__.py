"""Decoder engine: classical spatial/Riemannian models and optional DL wrappers."""

from emi.decode import build_pipeline, csp_patterns_figure, evaluate, evaluate_loro
from emi.decoders import (
    DECODERS,
    N_KEEP_CHANNELS,
    ChannelScaler,
    ChannelSelector,
    CovarianceTransformer,
    DecoderSpec,
    TangentSpaceTransformer,
    add_noise_channels,
    default_csp_factory,
    get_csp_factory,
    mne_csp_factory,
)
from emi.simple_csp import SimpleCSP, numpy_csp_factory, rank_safe_csp_factory

__all__ = [
    "ChannelScaler",
    "ChannelSelector",
    "CovarianceTransformer",
    "DECODERS",
    "DecoderSpec",
    "N_KEEP_CHANNELS",
    "SimpleCSP",
    "TangentSpaceTransformer",
    "add_noise_channels",
    "build_pipeline",
    "csp_patterns_figure",
    "default_csp_factory",
    "evaluate",
    "evaluate_loro",
    "get_csp_factory",
    "mne_csp_factory",
    "numpy_csp_factory",
    "rank_safe_csp_factory",
]
