"""Developer & Extension 8-category Plugin SDK for LeakCheck V2."""

from __future__ import annotations

from dataclasses import dataclass
from importlib.metadata import entry_points
from typing import Any

PLUGIN_CATEGORIES: tuple[str, ...] = (
    "dataset",
    "preprocessor",
    "validator",
    "leakage",
    "decoder",
    "null_control",
    "statistic",
    "reporter",
)


@dataclass(frozen=True)
class PluginSpec:
    """Descriptor for a registered LeakCheck V2 extension plugin."""

    category: str
    name: str
    obj: Any
    version: str = "1.0.0"
    description: str = ""


class PluginManager:
    """Registry and discovery manager across all 8 LeakCheck V2 plugin categories."""

    def __init__(self) -> None:
        self._plugins: dict[str, dict[str, PluginSpec]] = {cat: {} for cat in PLUGIN_CATEGORIES}

    def register(
        self,
        category: str,
        name: str,
        obj: Any,
        *,
        version: str = "1.0.0",
        description: str = "",
    ) -> PluginSpec:
        if category not in self._plugins:
            raise ValueError(f"Unknown plugin category '{category}'. Valid: {PLUGIN_CATEGORIES}")
        if not name or not isinstance(name, str):
            raise ValueError("Plugin name must be a non-empty string")
        spec = PluginSpec(category=category, name=name, obj=obj, version=version, description=description)
        self._plugins[category][name] = spec
        return spec

    def get(self, category: str, name: str) -> PluginSpec:
        if category not in self._plugins:
            raise ValueError(f"Unknown plugin category '{category}'. Valid: {PLUGIN_CATEGORIES}")
        if name not in self._plugins[category]:
            raise KeyError(f"Plugin '{name}' not found in category '{category}'")
        return self._plugins[category][name]

    def list_plugins(self, category: str | None = None) -> dict[str, list[str]]:
        if category is not None:
            if category not in self._plugins:
                raise ValueError(f"Unknown plugin category '{category}'. Valid: {PLUGIN_CATEGORIES}")
            return {category: sorted(self._plugins[category])}
        return {cat: sorted(items) for cat, items in self._plugins.items()}

    def discover_entry_points(self, group: str = "leakcheck.plugins") -> int:
        """Discover installed Python entry points under `group`."""
        loaded = 0
        for ep in entry_points(group=group):
            target = ep.load()
            cat = getattr(target, "plugin_category", "decoder")
            if cat in self._plugins:
                self.register(cat, ep.name, target)
                loaded += 1
        return loaded


DEFAULT_PLUGIN_MANAGER = PluginManager()
