"""Cross-Category Fusion Engine (/fusion/) with 32+ curated recipes."""

from .recipes import FUSION_RECIPES, FusionRecipe, execute_fusion, list_fusions

__all__ = ["FUSION_RECIPES", "FusionRecipe", "execute_fusion", "list_fusions"]
