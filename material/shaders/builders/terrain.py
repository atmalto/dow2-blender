from __future__ import annotations

import os
from typing import Any, Optional

from ..interfaces import MaterialBuildContext, MaterialBuildState
from ..node_passes import BaseColorNodePasses
from .base import DefaultShaderMaterialBuilder

TERRAIN_TILE_FOLDER = os.path.join("art", "terrain_textures", "tiles")


def find_terrain_tile_texture_path(game_data_path: str) -> Optional[str]:
    """First `*_dif.dds` (by name, ignoring `default*`) under the game's terrain tile folder, relative to the data root."""
    folder = os.path.join(game_data_path, TERRAIN_TILE_FOLDER)
    try:
        names = sorted(os.listdir(folder))
    except OSError:
        return None
    for name in names:
        lowered = name.lower()
        if lowered.endswith("_dif.dds") and not lowered.startswith("default"):
            return os.path.join(TERRAIN_TILE_FOLDER, name)
    return None


class TerrainShaderMaterialBuilder(DefaultShaderMaterialBuilder):
    """Terrain shader strategy with non-team material behavior."""

    def use_team_colors(self, mat_data: Any) -> bool:
        return False

    def use_metal_base_blend(self, mat_data: Any) -> bool:
        return False

    def use_damage_scarring(self, mat_data: Any) -> bool:
        return False

    def build_material(self, creator: Any, mat_data: Any) -> Any:
        material = super().build_material(creator, mat_data)
        material["dow2_shader_profile"] = "terrain"
        return material


class TerrainTileShaderMaterialBuilder(TerrainShaderMaterialBuilder):
    """dow2_terrain_tile_object: models carry no textures, so show a stand-in terrain colour."""

    @staticmethod
    def _add_default_noise_colour(mat: Any) -> Any:
        nodes = mat.node_tree.nodes
        noise = nodes.new('ShaderNodeTexNoise')
        noise.label = 'Terrain Default Noise'
        noise.inputs['Scale'].default_value = 6.0
        noise.inputs['Detail'].default_value = 8.0
        ramp = nodes.new('ShaderNodeValToRGB')
        ramp.label = 'Terrain Default Ramp'
        ramp.color_ramp.elements[0].color = (0.20, 0.16, 0.11, 1.0)
        ramp.color_ramp.elements[1].color = (0.45, 0.38, 0.28, 1.0)
        mat.node_tree.links.new(noise.outputs['Fac'], ramp.inputs['Fac'])
        return ramp.outputs['Color'], noise, ramp

    def build_material(self, creator: Any, mat_data: Any) -> Any:
        material = super().build_material(creator, mat_data)
        nodes = material.node_tree.nodes
        principled = next(node for node in nodes if node.bl_idname == 'ShaderNodeBsdfPrincipled')
        x, y = principled.location.x - 700, principled.location.y

        color_socket = None
        texture_path = find_terrain_tile_texture_path(getattr(creator, "game_data_path", ""))
        if texture_path:
            tex_node = creator.create_image_node(
                nodes, material.node_tree.links, texture_path, (x, y), 'Terrain Tile Diffuse'
            )
            if tex_node is not None:
                color_socket = tex_node.outputs['Color']
        if color_socket is None:
            color_socket, noise, ramp = self._add_default_noise_colour(material)
            noise.location = (x - 300, y)
            ramp.location = (x, y)

        material.node_tree.links.new(color_socket, principled.inputs['Base Color'])
        material["dow2_shader_profile"] = "terrain_tile"
        return material


class TerrainObjectShaderMaterialBuilder(TerrainShaderMaterialBuilder):
    """Terrain object shader that approximates cliff/grass blending from surface slope."""

    def post_process_final_surface(self, ctx: MaterialBuildContext, state: MaterialBuildState, mat_data: Any) -> None:
        base_source = BaseColorNodePasses.apply_terrain_slope_blend(
            ctx.nodes,
            ctx.links,
            ctx.principled,
            state.texture_nodes.get('clifftex1'),
            state.texture_nodes.get('grasstex1'),
            'Terrain Slope Blend',
        )
        if base_source is not None:
            BaseColorNodePasses.pop_base_color_source(ctx.links, ctx.principled)
            ctx.links.new(base_source, ctx.principled.inputs['Base Color'])

    def build_material(self, creator: Any, mat_data: Any) -> Any:
        material = super().build_material(creator, mat_data)
        material["dow2_shader_profile"] = "terrain_object"
        return material


__all__ = [
    "TerrainObjectShaderMaterialBuilder",
    "TerrainShaderMaterialBuilder",
    "TerrainTileShaderMaterialBuilder",
    "find_terrain_tile_texture_path",
]