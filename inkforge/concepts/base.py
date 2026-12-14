"""Base classes & auto-discovery registry for plug-and-play /concepts/ cartridges."""

from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional

from ..core.art_director import LightVector
from ..core.color import Palette
from ..core.scene import SceneDocument


@dataclass
class GenerationContext:
    """Immutable-ish context passed to every concept generator."""
    doc: SceneDocument
    palette: Palette
    rng: random.Random
    seed: int
    ratio: str = "16:9"
    presentation_mode: bool = False
    slide_role: str = "Content"        # Cover | Content | Section_Divider | Closing
    text_mode: str = "blank"           # blank | outlined
    drop_layout: str = "Full-Drop"     # Full-Drop | Half-Drop | Half-Brick | Hexagonal/Diamond | Mirror/Kaleidoscope
    light: LightVector = field(default_factory=lambda: LightVector(135.0, 0.65))
    extra_params: Dict[str, object] = field(default_factory=dict)

    def record_structure(self, concept_id: str, structural_tokens: Dict[str, object]) -> str:
        """Compute canonical color-blind structure_key (ignores palette/colors completely)."""
        parts = [f"c={concept_id}", f"r={self.ratio}"]
        for k in sorted(structural_tokens.keys()):
            v = structural_tokens[k]
            if isinstance(v, float):
                parts.append(f"{k}={v:.2f}")
            else:
                parts.append(f"{k}={v}")
        raw = "|".join(parts)
        key = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:24]
        self.doc.metadata["structure_key"] = key
        self.doc.metadata["structure_raw"] = raw
        return key


@dataclass(frozen=True)
class ConceptSpec:
    id: str
    name: str
    pillar: str          # "Pilar 1: Visual & Presentasi" | "Pilar 2: Template" | "Pilar 3: Pattern Seamless"
    category: str
    slug: str
    is_seamless: bool
    supports_presentation: bool
    supports_text_mode: bool
    generator: Callable[[GenerationContext], None]
    description: str = ""


class ConceptRegistry:
    """Global plug-and-play registry populated automatically from inkforge/concepts/*.py."""

    def __init__(self) -> None:
        self._concepts: Dict[str, ConceptSpec] = {}

    def register(
        self,
        id: str,
        name: str,
        pillar: str,
        category: str,
        slug: str,
        is_seamless: bool = False,
        supports_presentation: bool = True,
        supports_text_mode: bool = False,
        description: str = "",
    ) -> Callable[[Callable[[GenerationContext], None]], Callable[[GenerationContext], None]]:
        def decorator(fn: Callable[[GenerationContext], None]) -> Callable[[GenerationContext], None]:
            spec = ConceptSpec(
                id=id,
                name=name,
                pillar=pillar,
                category=category,
                slug=slug,
                is_seamless=is_seamless,
                supports_presentation=supports_presentation,
                supports_text_mode=supports_text_mode,
                generator=fn,
                description=description or name,
            )
            self._concepts[id] = spec
            return fn
        return decorator

    def get(self, concept_id: str) -> Optional[ConceptSpec]:
        return self._concepts.get(concept_id)

    def all(self) -> List[ConceptSpec]:
        return list(self._concepts.values())

    def by_pillar(self, pillar: str) -> List[ConceptSpec]:
        return [c for c in self._concepts.values() if c.pillar == pillar]

    def by_category(self, category: str) -> List[ConceptSpec]:
        return [c for c in self._concepts.values() if c.category == category]

    def categories_tree(self) -> Dict[str, Dict[str, List[Dict[str, object]]]]:
        tree: Dict[str, Dict[str, List[Dict[str, object]]]] = {}
        for c in self._concepts.values():
            tree.setdefault(c.pillar, {}).setdefault(c.category, []).append({
                "id": c.id,
                "name": c.name,
                "slug": c.slug,
                "is_seamless": c.is_seamless,
                "supports_presentation": c.supports_presentation,
                "supports_text_mode": c.supports_text_mode,
                "description": c.description,
            })
        return tree

    def count(self) -> int:
        return len(self._concepts)


REGISTRY = ConceptRegistry()
