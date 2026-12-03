"""Classical EEG decoders, Filter-Bank CSP, and OAS+AIRM Riemannian geometry."""

from __future__ import annotations

from typing import Any

import numpy as np
from scipy.signal import butter, sosfiltfilt
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.calibration import CalibratedClassifierCV
from sklearn.covariance import OAS
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.feature_selection import SelectKBest, mutual_info_classif
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from leakcheck._v1_core.decoders import (
    DECODERS as V1_DECODERS,
    ChannelScaler,
    ChannelSelector,
    CovarianceTransformer,
    DecoderSpec,
    TangentSpaceTransformer,
    add_noise_channels,
    get_csp_factory,
)


def _spd_sqrt_and_inv_sqrt(mat: np.ndarray, floor: float = 1e-8) -> tuple[np.ndarray, np.ndarray]:
    evals, evecs = np.linalg.eigh(0.5 * (mat + mat.T))
    evals = np.maximum(evals, floor)
    sqrt_m = (evecs * np.sqrt(evals)) @ evecs.T
    inv_sqrt_m = (evecs * (1.0 / np.sqrt(evals))) @ evecs.T
    return sqrt_m, inv_sqrt_m


def _spd_log(mat: np.ndarray, floor: float = 1e-8) -> np.ndarray:
    evals, evecs = np.linalg.eigh(0.5 * (mat + mat.T))
    evals = np.maximum(evals, floor)
    return (evecs * np.log(evals)) @ evecs.T


def _spd_exp(mat: np.ndarray) -> np.ndarray:
    evals, evecs = np.linalg.eigh(0.5 * (mat + mat.T))
    return (evecs * np.exp(np.clip(evals, -30.0, 30.0))) @ evecs.T


class OASCovarianceTransformer(BaseEstimator, TransformerMixin):
    """Per-trial OAS-regularized normalized SPD covariance matrices."""

    def __init__(self, trace_norm: bool = True, floor: float = 1e-7) -> None:
        self.trace_norm = trace_norm
        self.floor = floor

    def fit(self, X: np.ndarray, y: np.ndarray | None = None) -> "OASCovarianceTransformer":
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        covs = []
        oas = OAS(assume_centered=False)
        for trial in X:
            t_centered = trial - trial.mean(axis=1, keepdims=True)
            oas.fit(t_centered.T)
            c = np.array(oas.covariance_, dtype=np.float64, copy=True)
            c = 0.5 * (c + c.T)
            if self.trace_norm:
                tr = float(np.trace(c))
                if tr > 0.0:
                    c = c / tr
            c += self.floor * np.eye(c.shape[0])
            covs.append(c)
        return np.stack(covs, axis=0)


class AIRMTangentSpaceTransformer(BaseEstimator, TransformerMixin):
    """Exact Affine-Invariant Riemannian Metric (AIRM) Frechet mean + tangent-space projection."""

    def __init__(self, max_iter: int = 25, tol: float = 1e-6) -> None:
        self.max_iter = max_iter
        self.tol = tol

    @staticmethod
    def _batched_spd_log(mats: np.ndarray, floor: float = 1e-8) -> np.ndarray:
        sym = 0.5 * (mats + mats.swapaxes(-1, -2))
        evals, evecs = np.linalg.eigh(sym)
        evals = np.maximum(evals, floor)
        return np.einsum("nij,nj,nkj->nik", evecs, np.log(evals), evecs)

    def fit(self, X: np.ndarray, y: np.ndarray | None = None) -> "AIRMTangentSpaceTransformer":
        X_arr = np.asarray(X, dtype=np.float64)
        ref = np.mean(X_arr, axis=0)
        ref = 0.5 * (ref + ref.T)
        for _ in range(self.max_iter):
            ref_sqrt, ref_inv_sqrt = _spd_sqrt_and_inv_sqrt(ref)
            whitened = ref_inv_sqrt @ X_arr @ ref_inv_sqrt
            tangent_mean = self._batched_spd_log(whitened).mean(axis=0)
            norm = float(np.linalg.norm(tangent_mean, ord="fro"))
            ref = ref_sqrt @ _spd_exp(tangent_mean) @ ref_sqrt
            ref = 0.5 * (ref + ref.T)
            if norm < self.tol:
                break
        self.ref_ = ref
        _, self.ref_inv_sqrt_ = _spd_sqrt_and_inv_sqrt(self.ref_)
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        X_arr = np.asarray(X, dtype=np.float64)
        _, n_ch, _ = X_arr.shape
        idx = np.triu_indices(n_ch)
        off_mask = ~np.eye(n_ch, dtype=bool)[idx]
        s = self.ref_inv_sqrt_ @ X_arr @ self.ref_inv_sqrt_
        log_s = self._batched_spd_log(s)
        vecs = log_s[:, idx[0], idx[1]].copy()
        vecs[:, off_mask] *= np.sqrt(2.0)
        return vecs


class FilterBankCSPTransformer(BaseEstimator, TransformerMixin):
    """Filter-Bank CSP + Mutual Information Best Individual Features (MIBIF), strictly fold-fitted."""

    DEFAULT_BANDS: tuple[tuple[float, float], ...] = (
        (4.0, 8.0),
        (8.0, 12.0),
        (12.0, 16.0),
        (16.0, 20.0),
        (20.0, 24.0),
        (24.0, 28.0),
        (28.0, 32.0),
        (32.0, 40.0),
    )

    def __init__(
        self,
        sfreq: float = 250.0,
        bands: tuple[tuple[float, float], ...] | None = None,
        n_csp: int = 4,
        n_select: int = 12,
        seed: int = 42,
    ) -> None:
        self.sfreq = sfreq
        self.bands = bands
        self.n_csp = n_csp
        self.n_select = n_select
        self.seed = seed

    def _active_bands(self) -> tuple[tuple[float, float], ...]:
        raw_bands = self.bands or self.DEFAULT_BANDS
        nyq = 0.5 * float(self.sfreq)
        return tuple((lo, hi) for lo, hi in raw_bands if hi < nyq - 1.0 and lo < hi)

    def _filter_bank(self, X: np.ndarray) -> list[np.ndarray]:
        bands = self._active_bands()
        if not bands:
            return [X]
        out: list[np.ndarray] = []
        for lo, hi in bands:
            sos = butter(4, [lo, hi], btype="bandpass", fs=self.sfreq, output="sos")
            out.append(sosfiltfilt(sos, X, axis=2))
        return out

    def fit(self, X: np.ndarray, y: np.ndarray) -> "FilterBankCSPTransformer":
        csp_factory = get_csp_factory("rank_safe")
        self.csps_ = []
        band_feats = []
        for x_b in self._filter_bank(X):
            csp = csp_factory(self.n_csp)
            z_b = csp.fit_transform(x_b, y)
            self.csps_.append(csp)
            band_feats.append(z_b)
        z_all = np.concatenate(band_feats, axis=1)
        k = min(self.n_select, z_all.shape[1])
        self.selector_ = SelectKBest(
            score_func=lambda feat, target: mutual_info_classif(feat, target, random_state=self.seed),
            k=k,
        )
        self.selector_.fit(z_all, y)
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        band_feats = [csp.transform(x_b) for csp, x_b in zip(self.csps_, self._filter_bank(X))]
        z_all = np.concatenate(band_feats, axis=1)
        return self.selector_.transform(z_all)


class LogBandPowerTransformer(BaseEstimator, TransformerMixin):
    """Per-channel log-variance feature extractor for linear baseline decoding."""

    def fit(self, X: np.ndarray, y: np.ndarray | None = None) -> "LogBandPowerTransformer":
        return self

    def transform(self, X: np.ndarray) -> np.ndarray:
        var = np.var(X, axis=2)
        return np.log(np.maximum(var, 1e-12))


CLASSICAL_DECODERS = ("csp_lda", "csp_lr", "csp_svm", "fbcsp", "ts_lr", "ts_lda", "logreg")


def build_classical_decoder(
    name: str,
    *,
    sfreq: float = 250.0,
    n_csp: int = 4,
    C: float = 1.0,
    seed: int = 42,
    n_select: int = 12,
    **kwargs: Any,
) -> Pipeline:
    """Build a fold-isolated scikit-learn Pipeline for any V2 classical decoder."""
    csp_factory = get_csp_factory("rank_safe")
    if name == "csp_lda":
        return Pipeline([("csp", csp_factory(n_csp)), ("clf", LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto"))])
    if name == "csp_lr":
        return Pipeline([("csp", csp_factory(n_csp)), ("clf", LogisticRegression(C=C, max_iter=1000, random_state=seed))])
    if name == "csp_svm":
        return Pipeline([
            ("csp", csp_factory(n_csp)),
            ("clf", CalibratedClassifierCV(SVC(kernel="linear", C=C, random_state=seed), cv=3, ensemble=False)),
        ])
    if name == "fbcsp":
        return Pipeline([
            ("fbcsp", FilterBankCSPTransformer(sfreq=sfreq, n_csp=n_csp, n_select=n_select, seed=seed)),
            ("clf", LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto")),
        ])
    if name == "ts_lr":
        return Pipeline([
            ("cov", OASCovarianceTransformer()),
            ("ts", AIRMTangentSpaceTransformer()),
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(C=C, max_iter=1000, random_state=seed)),
        ])
    if name == "ts_lda":
        return Pipeline([
            ("cov", OASCovarianceTransformer()),
            ("ts", AIRMTangentSpaceTransformer()),
            ("scaler", StandardScaler()),
            ("clf", LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto")),
        ])
    if name == "logreg":
        return Pipeline([
            ("bp", LogBandPowerTransformer()),
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(C=C, max_iter=1000, random_state=seed)),
        ])
    raise ValueError(f"Unknown classical decoder '{name}'. Available: {CLASSICAL_DECODERS}")


__all__ = [
    "AIRMTangentSpaceTransformer",
    "CLASSICAL_DECODERS",
    "ChannelScaler",
    "ChannelSelector",
    "CovarianceTransformer",
    "DecoderSpec",
    "FilterBankCSPTransformer",
    "LogBandPowerTransformer",
    "OASCovarianceTransformer",
    "TangentSpaceTransformer",
    "V1_DECODERS",
    "add_noise_channels",
    "build_classical_decoder",
    "get_csp_factory",
]
