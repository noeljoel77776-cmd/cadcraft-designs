"""Swaps the procedural materials for Poly Haven photo-scanned PBR textures (CC0) and lights the scene with an HDRI sky.
Run after realism_blender.py. Textures are box-projected in object space, so every box gets real-world scale."""
import bpy, math, os

TEX = '/Users/noel/Documents/CADCraft/house/textures/'

def img(path, color=True):
    im = bpy.data.images.load(path, check_existing=True)
    if not color: im.colorspace_settings.name = 'Non-Color'
    return im
def pbr(mat_name, tex_id, size_m, tint=None, tint_mix=1.0, rough_mul=1.0, bump_s=0.35, metal=0.0, coord='Object'):
    """size_m: real-world size the texture covers (metres)."""
    if not os.path.exists(f'{TEX}{tex_id}_diff.jpg'): print('skip', tex_id); return
    m = bpy.data.materials.get(mat_name) or bpy.data.materials.new(mat_name)
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    out = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled'); L(b.outputs[0], out.inputs[0])
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / size_m,) * 3; L(tc.outputs[coord], mp.inputs['Vector'])
    def tex(suffix, color=True):
        p = f'{TEX}{tex_id}_{suffix}.jpg'
        if not os.path.exists(p): return None
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(p, color)
        t.projection = 'BOX'; t.projection_blend = 0.25; L(mp.outputs[0], t.inputs['Vector']); return t
    d = tex('diff'); col = d.outputs['Color']
    if tint:
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        mx.inputs['Factor'].default_value = tint_mix; L(col, mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1)
        col = mx.outputs[2]
    L(col, b.inputs['Base Color'])
    r = tex('rough', False)
    if r:
        mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = rough_mul; mm.use_clamp = True
        L(r.outputs['Color'], mm.inputs[0]); L(mm.outputs[0], b.inputs['Roughness'])
    n = tex('nor', False)
    nm = None
    if n:
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 1.0; L(n.outputs['Color'], nm.inputs['Color'])
    h = tex('disp', False)
    if h:
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump_s; bp.inputs['Distance'].default_value = 0.02
        L(h.outputs['Color'], bp.inputs['Height'])
        if nm: L(nm.outputs['Normal'], bp.inputs['Normal'])
        L(bp.outputs['Normal'], b.inputs['Normal'])
    elif nm: L(nm.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Metallic'].default_value = metal
    return m

lin = lambda h: tuple(((int(h[i:i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (0, 2, 4))
pbr('Plaster white', 'white_plaster_02', 2.0, lin('fbf8f2'), 0.6, bump_s=0.15)
pbr('Charcoal accent', 'white_plaster_02', 2.0, lin('4a4744'), 1.0, bump_s=0.15)
pbr('Coping', 'concrete_floor_02', 2.0, lin('e6e2da'), 0.5, bump_s=0.1)
pbr('Fence', 'white_plaster_02', 2.5, lin('efe7da'), 0.8, bump_s=0.25)
pbr('Concrete', 'concrete_floor_02', 3.0)
pbr('Stone cladding', 'rustic_stone_wall_02', 1.6, bump_s=0.8)
pbr('Plinth stone', 'stone_brick_wall_001', 1.8, bump_s=0.6)
pbr('Pavers', 'patterned_brick_floor', 1.6, bump_s=0.5)
pbr('Floor tile', 'large_floor_tiles_02', 2.4, rough_mul=0.5, bump_s=0.1)
pbr('Wood floor', 'wood_floor', 2.0, rough_mul=0.7, bump_s=0.1)
pbr('Timber', 'wood_cabinet_worn_long', 1.5, bump_s=0.1)
pbr('Roof sheet', 'box_profile_metal_sheet', 2.0, rough_mul=0.6, bump_s=0.4, metal=0.8)
pbr('Asphalt', 'asphalt_02', 4.0, bump_s=0.4)
pbr('Earth', 'red_laterite_soil_stones', 2.5, bump_s=0.6)
pbr('Lawn', 'leafy_grass', 2.0, bump_s=0.3)
pbr('Soil', 'red_laterite_soil_stones', 1.2, lin('8a7060'), 1.0, bump_s=0.6)
pbr('Trunk', 'bark_brown_02', 1.0, bump_s=0.8)

# ---------------------------------------------------------------- HDRI sky (Kloofendal, South Africa, partly cloudy)
scene = bpy.context.scene; world = scene.world; nt = world.node_tree; nt.nodes.clear(); L = nt.links.new
out = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground')
env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = img(TEX + 'kloofendal_48d_partly_cloudy_puresky.hdr')
tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
mp.inputs['Rotation'].default_value = (0, 0, math.radians(HDRI_ROT if 'HDRI_ROT' in globals() else 140))
L(tc.outputs['Generated'], mp.inputs['Vector']); L(mp.outputs[0], env.inputs['Vector'])
L(env.outputs['Color'], bg.inputs['Color']); L(bg.outputs[0], out.inputs[0]); bg.inputs['Strength'].default_value = 1.0
sun = bpy.data.objects['Sun']; sun.data.energy = 3.2
print('TEXTURES APPLIED')
