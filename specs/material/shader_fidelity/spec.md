# Shader fidelity: unit dirt, unit 2UV, terrain tile, fx falloff, gloss roughness

Scope: model-side inputs only (textures and material parameters) for the rest-state view. No environment lighting, fog or shadows.
Source of truth: authored HLSL in worldbuilder/shaders/authored (unit_pixel.hlsl, object_pixel.hlsl, fxmesh_pixel.hlsl).
Inventory: working/shader_inventory/00_family_table.md.

## Requirements

R1. A `dow2_unit` or `dow2_unit_alpha` material that declares `dirtTex` and a `dirtVisibility` above 0 composites the dirt texture over the diffuse colour, with the dirt alpha times `dirtVisibility` as blend factor (same as wargear).

R2. A `dow2_unit` or `dow2_unit_alpha` material with `dirtVisibility` of 0, or without `dirtTex`, gets no dirt layer.

R3. A `dow2_unit_2uv` material reads `diffuseTex`, `specularTex` and `normalMap` from the second UV map (`UVMap2`), and `teamTex`, `occlusionTex` and `emissiveTex` from the first (`UVMap`).

R4. A `dow2_unit_2uv` material never gets a dirt layer, even when `dirtTex` and `dirtVisibility` are declared. Its profile is `unit_2uv`.

R5. A `dow2_terrain_tile_object` material declares no textures. It shows the first `*_dif.dds` (sorted by name, ignoring names that start with `default`) found under `<data>/art/terrain_textures/tiles`.

R6. When no such file exists, a `dow2_terrain_tile_object` material shows a procedural noise colour built from nodes (no image asset). Its profile is `terrain_tile`, and it is always linked to the surface output.

R7. A `dow2_fxmesh_additive_falloff` material builds the additive graph (transparent plus emission) and multiplies the output by the view-facing factor `saturate(dot(toEye, normal))`: the emission colour when `useLighting` is false, the alpha factor when it is true. Its profile is `fx_additive_falloff`. `dow2_fxmesh_additive` has no facing node.

R8. World-object and building materials (`dow2_dynamic_world_object`, `_two_uv`, `dow2_static_world_object`, `dow2_building_brick`, `_scar_dual`) that declare `glossValue` set the Principled roughness to `(2 / (p + 2)) ** 0.25` where `p = glossValue * 200 + 10`, and the roughness is not driven by the specular texture alpha.

R9. World-object and building materials without `glossValue` keep their current roughness behaviour.

## Out of scope

Highlight, fog of war, spherical-harmonic ambient, environment cube reflections, shadows, tone map, `uOffset`/`vOffset` on plain units (the unit HLSL does not read them).
