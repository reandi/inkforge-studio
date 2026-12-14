"""Plug-and-play auto-discovery loader for all concept modules in inkforge/concepts/."""

from __future__ import annotations

import importlib
import pkgutil
from pathlib import Path
from typing import List

from .base import ConceptSpec, GenerationContext, REGISTRY

_LOADED = False


def discover_concepts(force_reload: bool = False) -> List[ConceptSpec]:
    """Automatically import every *.py cartridge in inkforge/concepts/ (except base/__init__)."""
    global _LOADED
    if _LOADED and not force_reload:
        return REGISTRY.all()

    pkg_dir = Path(__file__).resolve().parent
    for modinfo in sorted(pkgutil.iter_modules([str(pkg_dir)]), key=lambda m: m.name):
        if modinfo.name.startswith("_") or modinfo.name == "base":
            continue
        full_name = f"{__name__}.{modinfo.name}"
        if force_reload and full_name in importlib.sys.modules:
            importlib.reload(importlib.sys.modules[full_name])
        else:
            importlib.import_module(full_name)

    _LOADED = True
    return REGISTRY.all()


__all__ = ["ConceptSpec", "GenerationContext", "REGISTRY", "discover_concepts"]
