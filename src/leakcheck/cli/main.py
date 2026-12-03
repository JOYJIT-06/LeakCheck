"""LeakCheck V2 command-line interface (`leakcheck`)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from leakcheck.benchmark import ConfigValidationError, load_benchmark_config, validate_benchmark_config
from leakcheck.datasets import DEFAULT_REGISTRY, get_compatibility_matrix
from leakcheck.plugins import DEFAULT_PLUGIN_MANAGER
from leakcheck.reporting import build_html_report, compare_datasets
from leakcheck.reproducibility import reconstruct


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="leakcheck", description="LeakCheck V2 EEG Leakage Auditing CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    # datasets
    ds_p = sub.add_parser("datasets", help="Inspect registered datasets and compatibility matrix")
    ds_sub = ds_p.add_subparsers(dest="ds_cmd", required=True)
    ds_sub.add_parser("list", help="List eligible Motor Imagery datasets")
    ds_mat = ds_sub.add_parser("matrix", help="Show compatibility matrix for a dataset")
    ds_mat.add_argument("--dataset", required=True, help="Dataset ID")

    # benchmark
    bm_p = sub.add_parser("benchmark", help="Validate or run benchmark configurations")
    bm_sub = bm_p.add_subparsers(dest="bm_cmd", required=True)
    bm_val = bm_sub.add_parser("validate", help="Pre-flight validate a benchmark YAML config")
    bm_val.add_argument("--config", required=True, help="Path to YAML config")

    # report
    rp_p = sub.add_parser("report", help="Generate tables and HTML audit report from an experiment directory")
    rp_sub = rp_p.add_subparsers(dest="rp_cmd", required=True)
    rp_build = rp_sub.add_parser("build", help="Build report.html and summary tables")
    rp_build.add_argument("--exp-dir", required=True, help="Experiment directory path")
    rp_cmp = rp_sub.add_parser("compare", help="Compare multiple EXP* directories via HKSJ meta-analysis")
    rp_cmp.add_argument("--exp-dirs", nargs="+", required=True, help="List of experiment directories")
    rp_cmp.add_argument("--out", required=True, help="Output directory for multi-dataset comparison")

    # verify
    ver_p = sub.add_parser("verify", help="Cryptographically verify EvidenceLedger hashes for an experiment")
    ver_p.add_argument("--exp-dir", required=True, help="Experiment directory path")

    # plugins
    pl_p = sub.add_parser("plugins", help="Inspect LeakCheck V2 extension plugins")
    pl_sub = pl_p.add_subparsers(dest="pl_cmd", required=True)
    pl_sub.add_parser("list", help="List plugins by category")

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "datasets":
        if args.ds_cmd == "list":
            print(json.dumps({"datasets": DEFAULT_REGISTRY.list_datasets()}, indent=2))
            return 0
        if args.ds_cmd == "matrix":
            matrix = get_compatibility_matrix()["datasets"]
            if args.dataset not in matrix:
                print(f"Error: unknown dataset '{args.dataset}'", file=sys.stderr)
                return 2
            print(json.dumps(matrix[args.dataset], indent=2))
            return 0

    if args.command == "benchmark" and args.bm_cmd == "validate":
        try:
            cfg = load_benchmark_config(args.config)
            validate_benchmark_config(cfg)
        except (FileNotFoundError, ConfigValidationError) as exc:
            print(f"INVALID: {exc}", file=sys.stderr)
            return 1
        print(f"VALID: {cfg.get('experiment_id', 'config')} passed pre-flight checks")
        return 0

    if args.command == "report" and args.rp_cmd == "build":
        out = build_html_report(Path(args.exp_dir))
        print(f"Report written: {out}")
        return 0
    if args.command == "report" and args.rp_cmd == "compare":
        res = compare_datasets(args.exp_dirs, Path(args.out))
        print(json.dumps(res, indent=2))
        return 0

    if args.command == "verify":
        res = reconstruct(Path(args.exp_dir))
        print(json.dumps({"valid": res["valid"], "mismatches": res["mismatches"]}, indent=2))
        return 0 if res["valid"] else 1

    if args.command == "plugins" and args.pl_cmd == "list":
        print(json.dumps(DEFAULT_PLUGIN_MANAGER.list_plugins(), indent=2))
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
