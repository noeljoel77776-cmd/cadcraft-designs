import bpy, math, random
random.seed(5)
lin = lambda h: tuple(((int(h[i:i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (0, 2, 4))
def link(o, col='Site'):
    for c in o.users_collection: c.objects.unlink(o)
    bpy.data.collections[col].objects.link(o)
def box(x1, y1, x2, y2, z0, z1, m, name):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x1 + x2) / 2, (y1 + y2) / 2, (z0 + z1) / 2))
    o = bpy.context.active_object; o.name = name; o.scale = (x2 - x1, y2 - y1, z1 - z0)
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(bpy.data.materials[m])
    bv = o.modifiers.new('Bevel', 'BEVEL'); bv.width = 0.01; bv.segments = 2; bv.limit_method = 'ANGLE'
    link(o); return o
# carport back (floor, posts, roof)
box(12.3, -8.4, 18.3, -2.6, 0.0, 0.07, 'Pavers', 'Carport floor')
for x, y in [(12.5, -8.2), (18.1, -8.2), (12.5, -2.8), (18.1, -2.8)]: box(x - 0.06, y - 0.06, x + 0.06, y + 0.06, 0, 2.6, 'Steel', 'Carport post')
box(12.3, -8.4, 18.3, -2.6, 2.6, 2.75, 'Roof sheet', 'Carport roof')
box(12.25, -8.45, 18.35, -8.3, 2.5, 2.8, 'Steel', 'Carport fascia')
# smaller pavers
pm = bpy.data.materials['Pavers'].node_tree
next(n for n in pm.nodes if n.type == 'MAPPING').inputs['Scale'].default_value = (1 / 0.9,) * 3
# lawn: add large-scale dry/lush patches so it is not one flat green
lm = bpy.data.materials['Lawn']; nt = lm.node_tree
b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); src = b.inputs['Base Color'].links[0].from_socket
tc = next(n for n in nt.nodes if n.type == 'TEX_COORD')
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.25; nz.inputs['Detail'].default_value = 6
nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
rp = nt.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position = 0.4; rp.color_ramp.elements[0].color = (*lin('9a9a55'), 1)
rp.color_ramp.elements[1].position = 0.62; rp.color_ramp.elements[1].color = (*lin('ffffff'), 1)
nt.links.new(nz.outputs['Fac'], rp.inputs['Fac'])
mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 0.8
nt.links.new(src, mx.inputs[6]); nt.links.new(rp.outputs['Color'], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
b.inputs['Roughness'].default_value = 0.95
# leaves: colour variation per clump + finer foliage
leaf = bpy.data.materials['Leaf']; nt = leaf.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
for n in [n for n in nt.nodes if n.type not in ('OUTPUT_MATERIAL', 'BSDF_PRINCIPLED')]: nt.nodes.remove(n)
oi = nt.nodes.new('ShaderNodeObjectInfo'); tc = nt.nodes.new('ShaderNodeTexCoord')
vz = nt.nodes.new('ShaderNodeTexVoronoi'); vz.inputs['Scale'].default_value = 30; nt.links.new(tc.outputs['Object'], vz.inputs['Vector'])
rp = nt.nodes.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements
e[0].position, e[0].color = 0.0, (*lin('1f3d17'), 1); e[1].position, e[1].color = 1.0, (*lin('5f8a35'), 1)
add = nt.nodes.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; add.inputs[1].default_value = 0.5; add.inputs[2].default_value = 0.0
nt.links.new(vz.outputs['Distance'], add.inputs[0])
add2 = nt.nodes.new('ShaderNodeMath'); add2.operation = 'MULTIPLY_ADD'; add2.inputs[1].default_value = 0.5
nt.links.new(oi.outputs['Random'], add2.inputs[0]); nt.links.new(add.outputs[0], add2.inputs[2])
nt.links.new(add2.outputs[0], rp.inputs['Fac']); nt.links.new(rp.outputs['Color'], b.inputs['Base Color'])
bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0; bp.inputs['Distance'].default_value = 0.05
nt.links.new(vz.outputs['Distance'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
b.inputs['Roughness'].default_value = 0.7
try: b.inputs['Subsurface Weight'].default_value = 0.2; b.inputs['Subsurface Radius'].default_value = (0.2, 0.4, 0.1)
except Exception: pass
fine = bpy.data.textures.get('LeafFine') or bpy.data.textures.new('LeafFine', 'CLOUDS'); fine.noise_scale = 0.12; fine.noise_depth = 2
for o in bpy.data.objects:
    if o.name.startswith(('Tree crown', 'Bush')):
        if 'Fine' not in o.modifiers:
            d = o.modifiers.new('Fine', 'DISPLACE'); d.texture = fine; d.strength = 0.18 if o.name.startswith('Tree') else 0.08
# flowering bushes: smaller, softer pink, more of them along the boundary
for o in [o for o in bpy.data.objects if o.name.startswith('Bush') and o.data.materials[0].name == 'Bougainvillea']:
    bpy.data.objects.remove(o, do_unlink=True)
fl = bpy.data.materials['Bougainvillea']; fl.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*lin('b4286a'), 1)
fl.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.8
cloud = bpy.data.textures['LeafClouds']
def bush(x, y, r, m):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=(x, y, r * 0.6))
    o = bpy.context.active_object; o.name = 'Bush'; o.scale.z = 0.8
    for tex, s in ((cloud, 0.5), (fine, 0.15)):
        d = o.modifiers.new('D', 'DISPLACE'); d.texture = tex; d.strength = r * s
    o.data.materials.append(m); o.data.shade_smooth(); link(o)
for i in range(18):   # along the inside of the side and back walls
    side = i % 3
    if side == 0: x, y = -3.0, random.uniform(-9, 22)
    elif side == 1: x, y = 21.0, random.uniform(0, 14)
    else: x, y = random.uniform(-2, 10), 23.3
    bush(x, y, random.uniform(0.45, 0.7), fl if random.random() < 0.45 else bpy.data.materials['Leaf'])
# cameras: eye-level front, street view with the fence and gate
cf = bpy.data.objects['Cam Front']; cf.location = (5.5, -10.4, 1.7); bpy.data.objects['Cam Front target'].location = (9.2, 2, 2.5); cf.data.lens = 20
cs = bpy.data.objects.get('Cam Street')
if not cs:
    cd = bpy.data.cameras.new('Cam Street'); cs = bpy.data.objects.new('Cam Street', cd); bpy.data.collections['Cameras'].objects.link(cs)
    t = bpy.data.objects.new('Cam Street target', None); bpy.data.collections['Cameras'].objects.link(t)
    c = cs.constraints.new('TRACK_TO'); c.target = t; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
cs.location = (-6, -24, 2.0); bpy.data.objects['Cam Street target'].location = (8, -4, 2.2); cs.data.lens = 26
bpy.ops.wm.save_mainfile()
print('fix2 saved')
