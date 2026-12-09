from __future__ import annotations

from typing import Any

from .node_passes import BaseColorNodePasses

GLOSS_TO_SPECULAR_POWER = 200.0
MINIMUM_SPECULAR_POWER = 10.0


def roughness_from_gloss_value(gloss_value: float) -> float:
    """Convert the game's Blinn-Phong power (gloss * 200 + 10) to a GGX roughness for Principled BSDF."""
    power = gloss_value * GLOSS_TO_SPECULAR_POWER + MINIMUM_SPECULAR_POWER
    return (2.0 / (power + 2.0)) ** 0.25


def apply_gloss_value_roughness(links: Any, principled: Any, gloss_value: float) -> None:
    """Replace any specular-driven roughness with the constant derived from glossValue."""
    BaseColorNodePasses.pop_socket_source(links, principled, 'Roughness')
    principled.inputs['Roughness'].default_value = roughness_from_gloss_value(gloss_value)


__all__ = ["apply_gloss_value_roughness", "roughness_from_gloss_value"]
