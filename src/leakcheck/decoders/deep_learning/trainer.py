"""Leak-free PyTorch EEG trainer with strict train-only normalization and internal early stopping."""

from __future__ import annotations

import copy
from typing import Any

import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.model_selection import StratifiedShuffleSplit

from .models import build_dl_model, require_torch


class TorchEEGClassifier(BaseEstimator, ClassifierMixin):
    """Sklearn-compatible PyTorch EEG classifier with zero test-fold leakage."""

    def __init__(
        self,
        model_name: str = "eegnet",
        *,
        epochs: int = 20,
        batch_size: int = 16,
        lr: float = 1e-3,
        weight_decay: float = 1e-4,
        val_frac: float = 0.2,
        patience: int = 5,
        seed: int = 42,
        device: str = "cpu",
    ) -> None:
        self.model_name = model_name
        self.epochs = epochs
        self.batch_size = batch_size
        self.lr = lr
        self.weight_decay = weight_decay
        self.val_frac = val_frac
        self.patience = patience
        self.seed = seed
        self.device = device

    def fit(self, X: np.ndarray, y: np.ndarray) -> "TorchEEGClassifier":
        torch = require_torch()
        torch.manual_seed(self.seed)
        np.random.seed(self.seed)

        X_arr = np.asarray(X, dtype=np.float32)
        y_arr = np.asarray(y, dtype=np.int64)
        self.classes_ = np.unique(y_arr)
        y_mapped = np.searchsorted(self.classes_, y_arr)

        # Stratified internal train/val split INSIDE X_tr ONLY (test fold X_te never touched).
        splitter = StratifiedShuffleSplit(n_splits=1, test_size=self.val_frac, random_state=self.seed)
        tr_idx, val_idx = next(splitter.split(X_arr, y_mapped))

        # Fit channel normalization strictly on internal training split.
        x_tr_raw = X_arr[tr_idx]
        self.mean_ = x_tr_raw.mean(axis=(0, 2), keepdims=True)
        self.std_ = np.maximum(x_tr_raw.std(axis=(0, 2), keepdims=True), 1e-6)

        x_tr = (x_tr_raw - self.mean_) / self.std_
        x_val = (X_arr[val_idx] - self.mean_) / self.std_

        model = build_dl_model(
            self.model_name,
            n_channels=X_arr.shape[1],
            n_times=X_arr.shape[2],
            n_classes=len(self.classes_),
        ).to(self.device)

        optimizer = torch.optim.AdamW(model.parameters(), lr=self.lr, weight_decay=self.weight_decay)
        criterion = torch.nn.CrossEntropyLoss()

        ds_tr = torch.utils.data.TensorDataset(torch.from_numpy(x_tr), torch.from_numpy(y_mapped[tr_idx]))
        gen = torch.Generator().manual_seed(self.seed)
        loader_tr = torch.utils.data.DataLoader(ds_tr, batch_size=self.batch_size, shuffle=True, generator=gen)

        x_val_t = torch.from_numpy(x_val).to(self.device)
        y_val_t = torch.from_numpy(y_mapped[val_idx]).to(self.device)

        best_loss = float("inf")
        best_state = copy.deepcopy(model.state_dict())
        wait = 0
        self.history_: list[dict[str, float]] = []

        for epoch in range(1, self.epochs + 1):
            model.train()
            tr_loss_sum = 0.0
            n_seen = 0
            for xb, yb in loader_tr:
                xb, yb = xb.to(self.device), yb.to(self.device)
                optimizer.zero_grad()
                logits = model(xb)
                loss = criterion(logits, yb)
                loss.backward()
                optimizer.step()
                tr_loss_sum += float(loss.item()) * len(xb)
                n_seen += len(xb)

            model.eval()
            with torch.no_grad():
                val_logits = model(x_val_t)
                val_loss = float(criterion(val_logits, y_val_t).item())
                val_acc = float((val_logits.argmax(dim=1) == y_val_t).float().mean().item())

            self.history_.append({
                "epoch": float(epoch),
                "train_loss": tr_loss_sum / max(1, n_seen),
                "val_loss": val_loss,
                "val_acc": val_acc,
            })

            if val_loss < best_loss - 1e-6:
                best_loss = val_loss
                best_state = copy.deepcopy(model.state_dict())
                wait = 0
            else:
                wait += 1
                if wait >= self.patience:
                    break

        model.load_state_dict(best_state)
        self.model_ = model
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        torch = require_torch()
        X_norm = (np.asarray(X, dtype=np.float32) - self.mean_) / self.std_
        self.model_.eval()
        with torch.no_grad():
            logits = self.model_(torch.from_numpy(X_norm).to(self.device))
            probs = torch.softmax(logits, dim=1).cpu().numpy()
        return probs

    def predict(self, X: np.ndarray) -> np.ndarray:
        probs = self.predict_proba(X)
        return self.classes_[probs.argmax(axis=1)]
