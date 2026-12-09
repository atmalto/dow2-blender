"""Shader fidelity tests: unit dirt, unit 2UV, terrain tile, fx falloff, gloss roughness.

Requirements live in specs/material/shader_fidelity/spec.md (R1..R9).
"""

from __future__ import annotations

CATEGORY = "material"


def _build(shader_name, variables):
    """Build a material through the real creator; variables are (name, type, value) triples."""
    import tempfile

    from dow2_tools.material.creator import RelicMaterialCreator
    from dow2_tools.material.data import MaterialVariable, RelicMaterialData

    data = RelicMaterialData(
        name=f"relic.material.__fidelity_{shader_name}",
        shader_name=shader_name,
        variables=[MaterialVariable(name, var_type, value) for name, var_type, value in variables],
    )
    return RelicMaterialCreator(tempfile.mkdtemp()).create_material(data)


def _labels(mat):
    return {str(node.label or "") for node in mat.node_tree.nodes}


def _principled(mat):
    return next(node for node in mat.node_tree.nodes if node.bl_idname == "ShaderNodeBsdfPrincipled")


def _unit_variables(dirt_visibility):
    from dow2_tools.material.definitions import VAR_TYPE_FLOAT, VAR_TYPE_TEXTURE

    return [
        ("diffuseTex", VAR_TYPE_TEXTURE, ""),
        ("dirtTex", VAR_TYPE_TEXTURE, ""),
        ("dirtVisibility", VAR_TYPE_FLOAT, dirt_visibility),
    ]


def test_r1_unit_dirt_layer_built_when_visible(ctx):
    from framework import blender_env

    blender_env.reset_scene()
    problems = []
    for shader in ("dow2_unit", "dow2_unit_alpha"):
        mat = _build(shader, _unit_variables(0.5))
        if "Dirt Layer" not in _labels(mat):
            problems.append(f"{shader}: no Dirt Layer node")
    if problems:
        ctx.fail(" | ".join(problems))


def test_r2_unit_without_visible_dirt_has_no_dirt_layer(ctx):
    from dow2_tools.material.definitions import VAR_TYPE_TEXTURE
    from framework import blender_env

    blender_env.reset_scene()
    problems = []
    if "Dirt Layer" in _labels(_build("dow2_unit", _unit_variables(0.0))):
        problems.append("dirtVisibility 0 still built a Dirt Layer")
    if "Dirt Layer" in _labels(_build("dow2_unit", [("diffuseTex", VAR_TYPE_TEXTURE, "")])):
        problems.append("no dirtTex still built a Dirt Layer")
    if problems:
        ctx.fail(" | ".join(problems))


def test_r3_unit_2uv_routes_surface_maps_to_second_uv(ctx):
    from dow2_tools.material.definitions import VAR_TYPE_TEXTURE
    from framework import blender_env

    blender_env.reset_scene()
    names = ("diffuseTex", "specularTex", "normalMap", "teamTex", "occlusionTex", "emissiveTex")
    mat = _build("dow2_unit_2uv", [(name, VAR_TYPE_TEXTURE, "") for name in names])
    labels = _labels(mat)
    expected = {
        "diffuseTex_UVMap2", "specularTex_UVMap2", "normalMap_UVMap2",
        "teamTex_UVMap", "occlusionTex_UVMap", "emissiveTex_UVMap",
    }
    missing = sorted(expected - labels)
    if missing:
        ctx.fail(f"missing UV routing nodes: {missing}")


def test_r4_unit_2uv_never_builds_dirt_layer(ctx):
    from framework import blender_env

    blender_env.reset_scene()
    mat = _build("dow2_unit_2uv", _unit_variables(0.8))
    problems = []
    if "Dirt Layer" in _labels(mat):
        problems.append("2uv unit built a Dirt Layer")
    if mat.get("dow2_shader_profile") != "unit_2uv":
        problems.append(f"profile={mat.get('dow2_shader_profile')!r}")
    if problems:
        ctx.fail(" | ".join(problems))


def test_r5_find_terrain_tile_texture_prefers_non_default_dif(ctx):
    import os
    import tempfile

    from dow2_tools.material.shaders.builders.terrain import find_terrain_tile_texture_path

    root = tempfile.mkdtemp()
    tiles = os.path.join(root, "art", "terrain_textures", "tiles")
    os.makedirs(tiles)
    for name in ("default_dif.dds", "zz_rock_nrm.dds", "b_rock_dif.dds", "a_rock_dif.dds"):
        open(os.path.join(tiles, name), "wb").close()
    found = find_terrain_tile_texture_path(root)
    if found is None or found.replace("\\", "/") != "art/terrain_textures/tiles/a_rock_dif.dds":
        ctx.fail(f"picked {found!r}")


def test_r6_terrain_tile_without_files_uses_procedural_default(ctx):
    from framework import blender_env

    blender_env.reset_scene()
    mat = _build("dow2_terrain_tile_object", [])
    problems = []
    if "Terrain Default Noise" not in _labels(mat):
        problems.append("no procedural default node")
    if mat.get("dow2_shader_profile") != "terrain_tile":
        problems.append(f"profile={mat.get('dow2_shader_profile')!r}")
    if not any(
        link.to_node.bl_idname == "ShaderNodeOutputMaterial" and link.to_socket.name == "Surface"
        for link in mat.node_tree.links
    ):
        problems.append("surface not linked")
    if not _principled(mat).inputs["Base Color"].is_linked:
        problems.append("base colour not linked")
    if problems:
        ctx.fail(" | ".join(problems))


def test_r7_additive_falloff_adds_facing_factor(ctx):
    from dow2_tools.material.definitions import VAR_TYPE_BOOL, VAR_TYPE_TEXTURE
    from framework import blender_env

    blender_env.reset_scene()
    variables = [("diffuseTex", VAR_TYPE_TEXTURE, ""), ("useLighting", VAR_TYPE_BOOL, False)]
    falloff = _build("dow2_fxmesh_additive_falloff", variables)
    plain = _build("dow2_fxmesh_additive", variables)
    problems = []
    if "Falloff Facing" not in _labels(falloff):
        problems.append("falloff material has no facing node")
    if falloff.get("dow2_shader_profile") != "fx_additive_falloff":
        problems.append(f"profile={falloff.get('dow2_shader_profile')!r}")
    if "Falloff Facing" in _labels(plain):
        problems.append("plain additive got a facing node")
    if problems:
        ctx.fail(" | ".join(problems))


def test_r8_world_and_building_roughness_follows_gloss_value(ctx):
    from dow2_tools.material.definitions import VAR_TYPE_FLOAT, VAR_TYPE_TEXTURE
    from dow2_tools.material.shaders.gloss import roughness_from_gloss_value
    from framework import blender_env

    blender_env.reset_scene()
    problems = []
    expected = (2.0 / (0.2 * 200.0 + 10.0 + 2.0)) ** 0.25
    if abs(roughness_from_gloss_value(0.2) - expected) > 1e-6:
        problems.append("roughness_from_gloss_value(0.2) is off")
    variables = [
        ("diffuseTex", VAR_TYPE_TEXTURE, ""),
        ("specularTex", VAR_TYPE_TEXTURE, ""),
        ("glossValue", VAR_TYPE_FLOAT, 0.2),
    ]
    for shader in (
        "dow2_dynamic_world_object", "dow2_dynamic_world_object_two_uv", "dow2_static_world_object",
        "dow2_building_brick", "dow2_building_brick_scar_dual",
    ):
        rough = _principled(_build(shader, variables)).inputs["Roughness"]
        if rough.is_linked or abs(rough.default_value - expected) > 1e-4:
            problems.append(f"{shader}: roughness linked={rough.is_linked} value={rough.default_value:.4f}")
    if problems:
        ctx.fail(" | ".join(problems))


def test_r9_world_object_without_gloss_value_keeps_spec_roughness(ctx):
    from dow2_tools.material.definitions import VAR_TYPE_TEXTURE
    from framework import blender_env

    blender_env.reset_scene()
    mat = _build(
        "dow2_dynamic_world_object",
        [("diffuseTex", VAR_TYPE_TEXTURE, ""), ("specularTex", VAR_TYPE_TEXTURE, "")],
    )
    if not _principled(mat).inputs["Roughness"].is_linked:
        ctx.fail("roughness lost its specular-alpha link without glossValue")
