"""LeakCheck V2: Modular EEG Leakage Auditing, Validation and Benchmarking Framework.

During the V1.1 -> V2 migration, `leakcheck` exposes the Blueprint v2 package
hierarchy while delegating to the verified V1.1 (`emi`) implementations until
each module is upgraded in Phases 1-5.
"""

__version__ = "2.0.0.dev0"

__all__ = ["__version__"]
