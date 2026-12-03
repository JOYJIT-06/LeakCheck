"""LeakCheck V2 classical and optional deep-learning EEG decoders."""

from .classical import (
    CLASSICAL_DECODERS,
    AIRMTangentSpaceTransformer,
    FilterBankCSPTransformer,
    LogBandPowerTransformer,
    OASCovarianceTransformer,
    build_classical_decoder,
)

__all__ = [
    "AIRMTangentSpaceTransformer",
    "CLASSICAL_DECODERS",
    "FilterBankCSPTransformer",
    "LogBandPowerTransformer",
    "OASCovarianceTransformer",
    "build_classical_decoder",
]
