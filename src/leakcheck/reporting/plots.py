"""Publication-grade scientific visualizations with colorblind-safe Okabe-Ito palette."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import auc, confusion_matrix, precision_recall_curve, roc_curve

# Colorblind-safe Okabe-Ito palette (distinct in color and grayscale luminance)
OKABE_ITO = [
    "#0072B2",  # blue
    "#D55E00",  # vermilion
    "#009E73",  # bluish green
    "#CC79A7",  # reddish purple
    "#E69F00",  # orange
    "#56B4E9",  # sky blue
    "#000000",  # black
]


def apply_publication_style() -> None:
    """Apply clean journal-ready Matplotlib typography and spine defaults."""
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.size": 10,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "legend.fontsize": 9,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.linewidth": 0.9,
        "savefig.dpi": 300,
        "figure.dpi": 150,
    })


def _save_multi_format(fig: plt.Figure, out_base: Path) -> list[Path]:
    out_base.parent.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for ext in (".png", ".svg"):
        p = out_base.with_suffix(ext)
        fig.savefig(p, bbox_inches="tight", dpi=300)
        paths.append(p)
    plt.close(fig)
    return paths


def plot_forest(
    meta_result: dict[str, Any],
    out_base: str | Path,
    *,
    title: str = "Cross-Dataset Leakage Inflation (Random-Effects HKSJ)",
    xlabel: str = "Accuracy Inflation (percentage points)",
) -> list[Path]:
    """Render a clean forest plot with per-dataset 95% CIs and pooled HKSJ diamond."""
    apply_publication_style()
    studies = meta_result["studies"]
    k = len(studies)
    fig, ax = plt.subplots(figsize=(6.8, max(3.0, 0.75 * k + 1.8)), constrained_layout=True)

    y_positions = np.arange(k, 0, -1, dtype=float)
    for idx, (y_pos, st) in enumerate(zip(y_positions, studies)):
        mean = float(st["mean_pp"])
        ci_half = 1.96 * float(st["se_pp"])
        color = OKABE_ITO[idx % len(OKABE_ITO)]
        ax.errorbar(
            mean,
            y_pos,
            xerr=ci_half,
            fmt="o",
            color=color,
            ecolor=color,
            elinewidth=1.6,
            capsize=4,
            markersize=6,
            zorder=3,
        )
        ax.text(
            mean + ci_half + 0.4,
            y_pos,
            f"{mean:+.2f} [{mean - ci_half:+.2f}, {mean + ci_half:+.2f}]",
            va="center",
            ha="left",
            fontsize=8.5,
            color="#222222",
        )

    # Pooled HKSJ diamond at y = 0
    pooled = float(meta_result["pooled"])
    ci_lo = float(meta_result.get("ci_low_hksj", meta_result["ci_low"]))
    ci_hi = float(meta_result.get("ci_high_hksj", meta_result["ci_high"]))
    diamond_x = [ci_lo, pooled, ci_hi, pooled, ci_lo]
    diamond_y = [0.0, 0.25, 0.0, -0.25, 0.0]
    ax.fill(diamond_x, diamond_y, color="#000000", alpha=0.85, zorder=4)
    ax.text(
        ci_hi + 0.4,
        0.0,
        f"Pooled HKSJ: {pooled:+.2f} [{ci_lo:+.2f}, {ci_hi:+.2f}] (I²={meta_result['I2']*100:.1f}%)",
        va="center",
        ha="left",
        fontsize=8.5,
        fontweight="bold",
    )

    ax.axvline(0.0, color="#666666", linestyle="--", linewidth=1.0, zorder=1)
    ax.axhline(0.5, color="#CCCCCC", linestyle="-", linewidth=0.8, zorder=1)
    ax.set_yticks(list(y_positions) + [0.0])
    ax.set_yticklabels([s["dataset_id"] for s in studies] + ["Pooled (HKSJ)"])
    ax.set_ylim(-0.7, k + 0.7)

    # Expand x-limit on right so inline CI labels never collide with border
    all_hi = [float(s["mean_pp"]) + 1.96 * float(s["se_pp"]) for s in studies] + [ci_hi, 0.0]
    all_lo = [float(s["mean_pp"]) - 1.96 * float(s["se_pp"]) for s in studies] + [ci_lo, 0.0]
    span = max(1.0, max(all_hi) - min(all_lo))
    ax.set_xlim(min(all_lo) - 0.1 * span, max(all_hi) + 0.75 * span)

    ax.set_xlabel(xlabel)
    ax.set_title(title, pad=10)
    return _save_multi_format(fig, Path(out_base))


def plot_roc_pr_curves(
    y_true: np.ndarray,
    scores_by_model: dict[str, np.ndarray],
    out_base: str | Path,
    *,
    title: str = "Decoder Discrimination: ROC & Precision-Recall",
) -> list[Path]:
    """Render side-by-side ROC and Precision-Recall curves with non-overlapping legends."""
    apply_publication_style()
    fig, (ax_roc, ax_pr) = plt.subplots(1, 2, figsize=(9.2, 4.0), constrained_layout=True)

    linestyles = ["-", "--", "-.", ":"]
    for idx, (name, y_score) in enumerate(scores_by_model.items()):
        color = OKABE_ITO[idx % len(OKABE_ITO)]
        ls = linestyles[idx % len(linestyles)]
        fpr, tpr, _ = roc_curve(y_true, y_score)
        roc_auc = auc(fpr, tpr)
        prec, rec, _ = precision_recall_curve(y_true, y_score)
        pr_auc = auc(rec, prec)

        ax_roc.plot(fpr, tpr, color=color, linestyle=ls, linewidth=1.8, label=f"{name} (AUC={roc_auc:.3f})")
        ax_pr.plot(rec, prec, color=color, linestyle=ls, linewidth=1.8, label=f"{name} (AUC={pr_auc:.3f})")

    ax_roc.plot([0, 1], [0, 1], color="#888888", linestyle=":", linewidth=1.0, label="Chance")
    ax_roc.set_xlabel("False Positive Rate")
    ax_roc.set_ylabel("True Positive Rate")
    ax_roc.set_title("ROC Curve")
    ax_roc.legend(frameon=False, loc="lower right")

    pos_rate = float(np.mean(y_true))
    ax_pr.axhline(pos_rate, color="#888888", linestyle=":", linewidth=1.0, label=f"Baseline ({pos_rate:.2f})")
    ax_pr.set_xlabel("Recall")
    ax_pr.set_ylabel("Precision")
    ax_pr.set_title("Precision-Recall Curve")
    ax_pr.legend(frameon=False, loc="lower left")

    fig.suptitle(title, fontsize=12, fontweight="bold")
    return _save_multi_format(fig, Path(out_base))


def plot_confusion_matrix(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    out_base: str | Path,
    *,
    class_names: tuple[str, ...] = ("Left Hand", "Right Hand"),
    title: str = "Confusion Matrix",
) -> list[Path]:
    """Render a high-contrast perceptually uniform confusion matrix with automatic text contrast."""
    apply_publication_style()
    cm = confusion_matrix(y_true, y_pred)
    cm_norm = cm.astype(float) / np.maximum(cm.sum(axis=1, keepdims=True), 1.0)

    fig, ax = plt.subplots(figsize=(4.4, 3.8), constrained_layout=True)
    im = ax.imshow(cm_norm, interpolation="nearest", cmap="Blues", vmin=0.0, vmax=1.0)
    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("Proportion", rotation=270, labelpad=14)

    n_cls = cm.shape[0]
    ax.set_xticks(np.arange(n_cls))
    ax.set_yticks(np.arange(n_cls))
    ax.set_xticklabels(class_names[:n_cls])
    ax.set_yticklabels(class_names[:n_cls])
    ax.set_xlabel("Predicted Label")
    ax.set_ylabel("True Label")
    ax.set_title(title)

    for i in range(n_cls):
        for j in range(n_cls):
            val = cm_norm[i, j]
            txt_color = "white" if val > 0.55 else "#111111"
            ax.text(j, i, f"{cm[i, j]}\n({val*100:.1f}%)", ha="center", va="center", color=txt_color, fontsize=9)

    ax.spines["top"].set_visible(True)
    ax.spines["right"].set_visible(True)
    return _save_multi_format(fig, Path(out_base))


def plot_learning_curves(
    history: list[dict[str, float]],
    out_base: str | Path,
    *,
    title: str = "Deep Learning Training & Internal Validation Curves",
) -> list[Path]:
    """Render epoch-level train/val loss and validation accuracy without overlapping colors."""
    apply_publication_style()
    if not history:
        raise ValueError("Learning-curve history must be non-empty")

    epochs = [h["epoch"] for h in history]
    tr_loss = [h["train_loss"] for h in history]
    val_loss = [h["val_loss"] for h in history]
    val_acc = [h["val_acc"] * 100.0 for h in history]

    fig, (ax_l, ax_a) = plt.subplots(1, 2, figsize=(8.8, 3.6), constrained_layout=True)
    ax_l.plot(epochs, tr_loss, color=OKABE_ITO[0], marker="o", linewidth=1.8, label="Train Loss (inner)")
    ax_l.plot(epochs, val_loss, color=OKABE_ITO[1], marker="s", linestyle="--", linewidth=1.8, label="Val Loss (inner)")
    ax_l.set_xlabel("Epoch")
    ax_l.set_ylabel("Cross-Entropy Loss")
    ax_l.set_title("Loss Trajectory")
    ax_l.legend(frameon=False, loc="upper right")

    ax_a.plot(epochs, val_acc, color=OKABE_ITO[2], marker="^", linewidth=1.8, label="Internal Val Accuracy")
    ax_a.set_xlabel("Epoch")
    ax_a.set_ylabel("Accuracy (%)")
    ax_a.set_ylim(0.0, 105.0)
    ax_a.set_title("Validation Accuracy")
    ax_a.legend(frameon=False, loc="lower right")

    fig.suptitle(title, fontsize=11.5, fontweight="bold")
    return _save_multi_format(fig, Path(out_base))
