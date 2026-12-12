"""Rebuilds the house (build_blender.py) and upgrades it to a photo-realistic Cycles scene:
procedural PBR materials, bevelled edges, physical sky, grass, natural trees, palms, downpipes and street context."""
import bpy, math, random
from mathutils import Vector

HERE = '/Users/noel/Documents/CADCraft/house/'
exec(compile(open(HERE + 'build_blender.py').read(), HERE + 'build_blender.py', 'exec'), globals())
random.seed(7)
scene = bpy.context.scene

# ---------------------------------------------------------------- real-world coordinates for textures
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.name != 'Ground']
bpy.ops.object.select_all(action='DESELECT')
for o in meshes: o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

# ---------------------------------------------------------------- node material helpers
def node_mat(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs[0], out.inputs['Surface'])
    tc = nt.nodes.new('ShaderNodeTexCoord')
    return m, nt, bsdf, tc
def rgb(h):
    h = h.lstrip('#'); v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*(((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92 for c in v), 1)
def ramp(nt, fac_socket, stops):
    r = nt.nodes.new('ShaderNodeValToRGB'); els = r.color_ramp.elements
    els[0].position, els[0].color = stops[0][0], rgb(stops[0][1])
    els[1].position, els[1].color = stops[-1][0], rgb(stops[-1][1])
    for p, c in stops[1:-1]:
        e = els.new(p); e.color = rgb(c)
    nt.links.new(fac_socket, r.inputs['Fac']); return r
def noise(nt, tc, scale, detail=6, rough=0.55, coord='Object'):
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
    nt.links.new(tc.outputs[coord], n.inputs['Vector']); return n
def bump(nt, bsdf, height_socket, strength, dist=0.01):
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist
    nt.links.new(height_socket, b.inputs['Height']); nt.links.new(b.outputs['Normal'], bsdf.inputs['Normal']); return b
def brick(nt, tc, scale, c1, c2, mortar, mortar_size, width, height, coord='Object'):
    b = nt.nodes.new('ShaderNodeTexBrick')
    b.inputs['Color1'].default_value = rgb(c1); b.inputs['Color2'].default_value = rgb(c2); b.inputs['Mortar'].default_value = rgb(mortar)
    b.inputs['Scale'].default_value = scale; b.inputs['Mortar Size'].default_value = mortar_size
    b.inputs['Brick Width'].default_value = width; b.inputs['Row Height'].default_value = height
    nt.links.new(tc.outputs[coord], b.inputs['Vector']); return b
def mix(nt, a, b, fac, blend='MULTIPLY'):
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = blend
    mx.inputs['Factor'].default_value = fac
    nt.links.new(a, mx.inputs[6]); nt.links.new(b, mx.inputs[7]); return mx.outputs[2]

def plaster(name, base, var, rough=0.88, bump_s=0.12):
    m, nt, bsdf, tc = node_mat(name)
    n = noise(nt, tc, 18, 10, 0.6); big = noise(nt, tc, 0.6, 3, 0.5)
    r = ramp(nt, big.outputs['Fac'], [(0.35, var), (0.65, base)])
    nt.links.new(r.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = rough
    bump(nt, bsdf, n.outputs['Fac'], bump_s, 0.004); return m
plaster('Plaster white', 'f1eee8', 'e2ddd3')
plaster('Charcoal accent', '4a4744', '3d3a37', 0.8)
plaster('Coping', 'd9d6cf', 'c9c4bb', 0.7)
plaster('Fence', 'ece6db', 'd8cfc0', 0.9, 0.2)
plaster('Concrete', 'b9b4ac', '9f9a92', 0.9, 0.25)

# stone cladding: random ashlar
m, nt, bsdf, tc = node_mat('Stone cladding')
b = brick(nt, tc, 4.0, '8f7d68', '6f6152', '4a443d', 0.012, 0.55, 0.18)
n = noise(nt, tc, 9, 8, 0.65)
nt.links.new(mix(nt, b.outputs['Color'], n.outputs['Color'], 0.35, 'OVERLAY'), bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.95
h = nt.nodes.new('ShaderNodeMath'); h.operation = 'ADD'; nt.links.new(b.outputs['Fac'], h.inputs[0]); nt.links.new(n.outputs['Fac'], h.inputs[1])
bump(nt, bsdf, h.outputs[0], 0.6, 0.02)

# plinth: split-face stone
m, nt, bsdf, tc = node_mat('Plinth stone')
b = brick(nt, tc, 2.5, '8b877f', '77736b', '5d5952', 0.01, 0.8, 0.2)
n = noise(nt, tc, 14, 8, 0.6)
nt.links.new(mix(nt, b.outputs['Color'], n.outputs['Color'], 0.3, 'OVERLAY'), bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.92; bump(nt, bsdf, n.outputs['Fac'], 0.4, 0.01)

# interlocking pavers (terracotta / charcoal mix)
m, nt, bsdf, tc = node_mat('Pavers')
b = brick(nt, tc, 5.0, 'a5674a', '7b4e3b', '8d8578', 0.02, 0.5, 0.25)
n = noise(nt, tc, 25, 6, 0.6)
nt.links.new(mix(nt, b.outputs['Color'], n.outputs['Color'], 0.25, 'OVERLAY'), bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.85; bump(nt, bsdf, b.outputs['Fac'], 0.5, 0.01)

# porcelain floor tiles 600 x 600
m, nt, bsdf, tc = node_mat('Floor tile')
b = brick(nt, tc, 1.6, 'e7e3dc', 'dedad2', 'b8b2a7', 0.006, 1.0, 1.0)
b.inputs['Bias'].default_value = 0; b.offset = 0.0
nt.links.new(b.outputs['Color'], bsdf.inputs['Base Color']); bsdf.inputs['Roughness'].default_value = 0.18
bump(nt, bsdf, b.outputs['Fac'], 0.2, 0.003)

# timber plank floors
m, nt, bsdf, tc = node_mat('Wood floor')
b = brick(nt, tc, 0.9, 'a8774f', '8d613e', '5a3e28', 0.003, 1.6, 0.16)
w = nt.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 6; w.inputs['Distortion'].default_value = 8
nt.links.new(tc.outputs['Object'], w.inputs['Vector'])
nt.links.new(mix(nt, b.outputs['Color'], w.outputs['Color'], 0.25, 'OVERLAY'), bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.35
m, nt, bsdf, tc = node_mat('Timber')
w = nt.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 3; w.inputs['Distortion'].default_value = 10
w.wave_type = 'BANDS'; nt.links.new(tc.outputs['Object'], w.inputs['Vector'])
r = ramp(nt, w.outputs['Fac'], [(0.0, '5e3820'), (1.0, '8a5634')])
nt.links.new(r.outputs['Color'], bsdf.inputs['Base Color']); bsdf.inputs['Roughness'].default_value = 0.45

# corrugated alu-zinc roof sheets
m, nt, bsdf, tc = node_mat('Roof sheet')
w = nt.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 3.0; w.wave_profile = 'SIN'
w.bands_direction = 'X'; nt.links.new(tc.outputs['Object'], w.inputs['Vector'])
n = noise(nt, tc, 3, 4, 0.5); r = ramp(nt, n.outputs['Fac'], [(0.3, '8f969c'), (0.7, 'a9afb4')])
nt.links.new(r.outputs['Color'], bsdf.inputs['Base Color'])
bsdf.inputs['Metallic'].default_value = 0.85; bsdf.inputs['Roughness'].default_value = 0.38
bump(nt, bsdf, w.outputs['Fac'], 0.8, 0.02)

# laterite soil ground + flower-bed soil
for name, a, c in (('Earth', 'a86e45', '8a5a39'), ('Soil', '5b3a26', '4a2e1f')):
    m, nt, bsdf, tc = node_mat(name)
    n = noise(nt, tc, 0.8 if name == 'Earth' else 3, 8, 0.6, 'Generated' if name == 'Earth' else 'Object')
    r = ramp(nt, n.outputs['Fac'], [(0.35, c), (0.65, a)])
    nt.links.new(r.outputs['Color'], bsdf.inputs['Base Color']); bsdf.inputs['Roughness'].default_value = 1
    fine = noise(nt, tc, 40, 8, 0.7); bump(nt, bsdf, fine.outputs['Fac'], 0.4, 0.01)

# lawn base under the grass
m, nt, bsdf, tc = node_mat('Lawn')
n = noise(nt, tc, 0.4, 6, 0.6); r = ramp(nt, n.outputs['Fac'], [(0.3, '4f7a2e'), (0.7, '6e8f3a')])
nt.links.new(r.outputs['Color'], bsdf.inputs['Base Color']); bsdf.inputs['Roughness'].default_value = 0.95

# grass blades + leaves (with translucency)
for name, a, c in (('Grass', '5d8a2f', '86a043'), ('Leaf', '2f5a25', '4f7d33')):
    m, nt, bsdf, tc = node_mat(name)
    n = noise(nt, tc, 0.7, 4, 0.5, 'Object'); r = ramp(nt, n.outputs['Fac'], [(0.3, a), (0.7, c)])
    nt.links.new(r.outputs['Color'], bsdf.inputs['Base Color']); nt.links.new(r.outputs['Color'], bsdf.inputs['Subsurface Radius'] if False else bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.6
    try:
        bsdf.inputs['Transmission Weight'].default_value = 0.0
        bsdf.inputs['Subsurface Weight'].default_value = 0.15
    except KeyError: pass

# glass, frames, steel, tank, sanitary
m, nt, bsdf, tc = node_mat('Glass')
bsdf.inputs['Base Color'].default_value = rgb('c9d8df'); bsdf.inputs['Roughness'].default_value = 0.0
bsdf.inputs['Transmission Weight'].default_value = 1.0; bsdf.inputs['IOR'].default_value = 1.5
for name, c, met, ro in (('Alu frame', '30343a', 0.9, 0.35), ('Steel', '24272b', 0.8, 0.45), ('Tank', '1d1f21', 0.0, 0.55),
                         ('Sanitary', 'f7f7f5', 0.0, 0.08), ('Worktop', '25272b', 0.0, 0.2), ('Car silver', 'b9bec4', 0.9, 0.22),
                         ('Car red', '7a1414', 0.6, 0.2), ('Sofa', '3d5a60', 0.0, 0.95), ('Bedding', 'f3f0ea', 0.0, 0.95),
                         ('Throw', 'b98f63', 0.0, 0.95), ('Furniture', '8f6c4c', 0.0, 0.5), ('Trunk', '5a4634', 0.0, 0.95),
                         ('Wet floor', 'cfd5d6', 0.0, 0.15)):
    m, nt, bsdf, tc = node_mat(name)
    bsdf.inputs['Base Color'].default_value = rgb(c); bsdf.inputs['Metallic'].default_value = met; bsdf.inputs['Roughness'].default_value = ro
    if name in ('Car silver', 'Car red'):
        bsdf.inputs['Coat Weight'].default_value = 1.0
    if name == 'Trunk':
        n = noise(nt, tc, 12, 8, 0.7); bump(nt, bsdf, n.outputs['Fac'], 0.8, 0.02)
m, nt, bsdf, tc = node_mat('Asphalt')
n = noise(nt, tc, 60, 8, 0.7); r = ramp(nt, n.outputs['Fac'], [(0.3, '2b2b2c'), (0.7, '414143')])
nt.links.new(r.outputs['Color'], bsdf.inputs['Base Color']); bsdf.inputs['Roughness'].default_value = 0.9
bump(nt, bsdf, n.outputs['Fac'], 0.3, 0.01)
m, nt, bsdf, tc = node_mat('Road line')
bsdf.inputs['Base Color'].default_value = rgb('e8e2c8'); bsdf.inputs['Roughness'].default_value = 0.7

# ---------------------------------------------------------------- bevel every box edge
for o in meshes:
    if o.name.startswith(('Ground', 'Tree crown', 'Lawn')): continue
    dims = sorted(o.dimensions)
    bv = o.modifiers.new('Bevel', 'BEVEL'); bv.width = min(0.012 if dims[0] > 0.05 else 0.004, dims[0] * 0.3)
    bv.segments = 2; bv.limit_method = 'ANGLE'; bv.harden_normals = False
    if o.name.startswith(('Car body', 'Car roof')): bv.width, bv.segments = 0.18, 4
    if o.name in ('Mattress', 'Sofa', 'Sofa back'): bv.width, bv.segments = 0.05, 3
    o.data.shade_smooth() if o.name.startswith(('Car', 'Mattress', 'Sofa')) else None

# ---------------------------------------------------------------- street context + downpipes
def add_box(x1, y1, x2, y2, z0, z1, mname, name, col='Site'):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x1 + x2) / 2, (y1 + y2) / 2, (z0 + z1) / 2))
    o = bpy.context.active_object; o.name = name; o.scale = (x2 - x1, y2 - y1, z1 - z0)
    bpy.ops.object.transform_apply(scale=True); o.data.materials.append(bpy.data.materials[mname])
    for c in o.users_collection: c.objects.unlink(o)
    bpy.data.collections[col].objects.link(o); return o
add_box(-60, -20, 80, -13.5, -0.02, 0.005, 'Asphalt', 'Road')
for x in range(-58, 80, 6): add_box(x, -16.8, x + 3, -16.7, 0.005, 0.007, 'Road line', 'Road marking')
for x, y in [(0.15, 0.15), (17.85, 0.15), (0.15, 11.85), (17.85, 11.85), (7.25, 11.85), (12.95, 11.85)]:
    ox = -0.17 if x < 9 else 0.17; oy = -0.17 if y < 6 else 0.17
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.045, depth=4.2, location=(x + ox, y + oy, 2.1))
    o = bpy.context.active_object; o.name = 'Downpipe'; o.data.materials.append(bpy.data.materials['Alu frame'])
    for c in o.users_collection: c.objects.unlink(o)
    bpy.data.collections['Structure'].objects.link(o)

# ---------------------------------------------------------------- natural trees (displaced leaf clumps) + palms
for o in [o for o in bpy.data.objects if o.name.startswith(('Tree crown', 'Tree trunk'))]:
    bpy.data.objects.remove(o, do_unlink=True)
cloud = bpy.data.textures.get('LeafClouds') or bpy.data.textures.new('LeafClouds', 'CLOUDS')
cloud.noise_scale = 0.35; cloud.noise_depth = 3
def link_site(o):
    for c in o.users_collection: c.objects.unlink(o)
    bpy.data.collections['Site'].objects.link(o)
def tree(x, y, r):
    h = 2.2 * r
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.17 * r, radius2=0.08 * r, depth=h, location=(x, y, h / 2))
    t = bpy.context.active_object; t.name = 'Tree trunk'; t.data.materials.append(bpy.data.materials['Trunk']); link_site(t)
    for i in range(6):
        a = random.uniform(0, math.tau); d = random.uniform(0.2, 0.75) * r
        cr = random.uniform(0.55, 0.85) * r
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=cr,
            location=(x + math.cos(a) * d, y + math.sin(a) * d, h + random.uniform(-0.2, 0.6) * r))
        o = bpy.context.active_object; o.name = 'Tree crown'; o.scale.z = 0.8
        dm = o.modifiers.new('Leaves', 'DISPLACE'); dm.texture = cloud; dm.strength = 0.45 * r; dm.mid_level = 0.5
        o.data.materials.append(bpy.data.materials['Leaf']); o.data.shade_smooth(); link_site(o)
for x, y, r in [(-1.5, -8, 1.5), (2, -4.5, 1.2), (-1.5, -2, 1.0), (20, 1, 1.1), (20, 7, 1.1), (5.5, 20, 1.5), (-2, 10, 1.0), (8, 21.5, 1.2)]:
    tree(x, y, r)
# neighbourhood greenery outside the plot
for i in range(26):
    while True:
        x, y = random.uniform(-35, 55), random.uniform(-45, 55)
        if not (-6 < x < 24 and -22 < y < 26): break
    tree(x, y, random.uniform(1.4, 2.6))
def palm(x, y, h, lean=(0.4, 0.2)):
    pts = 7
    for i in range(pts):   # gently leaning trunk from stacked segments
        f0, f1 = i / pts, (i + 1) / pts
        p0 = Vector((x + lean[0] * f0 ** 2, y + lean[1] * f0 ** 2, h * f0)); p1 = Vector((x + lean[0] * f1 ** 2, y + lean[1] * f1 ** 2, h * f1))
        d = p1 - p0
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.16 - 0.04 * f0, depth=d.length * 1.02, location=(p0 + p1) / 2)
        o = bpy.context.active_object; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        o.name = 'Palm trunk'; o.data.materials.append(bpy.data.materials['Trunk']); link_site(o)
    top = Vector((x + lean[0], y + lean[1], h))
    for k in range(13):
        a = k / 13 * math.tau + random.uniform(-0.15, 0.15)
        bpy.ops.mesh.primitive_plane_add(size=1, location=top)
        o = bpy.context.active_object; o.name = 'Palm frond'
        o.scale = (0.55, 2.6, 1); bpy.ops.object.transform_apply(scale=True)
        for v in o.data.vertices:   # taper + droop along the frond
            t = v.co.y + 0.5 * 2.6 if False else (v.co.y / 2.6 + 0.5)
            v.co.x *= (1 - t) * 1.2 + 0.1; v.co.y += 1.3; v.co.z -= 0.9 * (v.co.y / 2.6) ** 2
        sub = o.modifiers.new('Sub', 'SUBSURF'); sub.levels = sub.render_levels = 2
        o.rotation_euler = (math.radians(random.uniform(-10, 15)), 0, a)
        o.data.materials.append(bpy.data.materials['Leaf']); link_site(o)
palm(-2.4, -9.6, 6.5); palm(20.3, -9.4, 7.2, (-0.5, 0.3)); palm(20.6, 22.5, 6.0, (-0.3, -0.4)); palm(-30, -25, 8, (0.6, 0.1))

# ---------------------------------------------------------------- grass (hair particles on the lawn)
lawn = bpy.data.objects['Lawn']
for o in bpy.data.objects:
    if o.name in ('Driveway', 'Carport floor', 'Back path'):
        o.location.z += 0.04   # pavers sit above the grass tips
ps_mod = lawn.modifiers.new('Grass', 'PARTICLE_SYSTEM'); psys = lawn.particle_systems[0]; st = psys.settings
st.type = 'HAIR'; st.count = 60000; st.hair_length = 0.055; st.use_advanced_hair = True
st.child_type = 'INTERPOLATED'; st.child_percent = 12; st.rendered_child_count = 22; st.child_radius = 0.15
st.root_radius = 0.004 if hasattr(st, 'root_radius') else None
st.roughness_2 = 0.03; st.roughness_endpoint = 0.02; st.length_random = 0.5 if hasattr(st, 'length_random') else None
st.emit_from = 'FACE'; st.use_emit_random = True; st.material_slot = 'Lawn'
lawn.data.materials.append(bpy.data.materials['Grass']); st.material = 2
st.display_percentage = 5
try: st.radius_scale = 0.008; st.root_radius = 1.0; st.tip_radius = 0.0
except Exception: pass

# ---------------------------------------------------------------- sky + sun + Cycles
sun_obj = bpy.data.objects['Sun']; sun_obj.data.energy = 4.2; sun_obj.data.angle = math.radians(0.6)
sun_obj.data.color = (1.0, 0.95, 0.88)
sun_obj.rotation_euler = (math.radians(42), 0, math.radians(-40))
world = scene.world; nt = world.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground'); sky = nt.nodes.new('ShaderNodeTexSky')
for t in ('MULTIPLE_SCATTERING', 'NISHITA', 'SINGLE_SCATTERING', 'HOSEK_WILKIE'):
    try: sky.sky_type = t; break
    except Exception: continue
d = sun_obj.matrix_world.to_quaternion() @ Vector((0, 0, -1))
try:
    sky.sun_disc = False; sky.sun_elevation = math.asin(-d.z); sky.sun_rotation = math.atan2(-d.x, -d.y) % math.tau
    sky.air_density = 1.2; sky.dust_density = 2.0 if hasattr(sky, 'dust_density') else 1
except Exception: pass
nt.links.new(sky.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], out.inputs[0]); bg.inputs[1].default_value = 0.6

scene.render.engine = 'CYCLES'
cy = scene.cycles
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'; prefs.get_devices()
    for dv in prefs.devices: dv.use = True
    cy.device = 'GPU'
except Exception as e: print('GPU setup', e)
cy.samples = 160; cy.use_denoising = True; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02
cy.max_bounces = 8; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6
scene.view_settings.view_transform = 'AgX'
try: scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
scene.view_settings.exposure = 0.0
print('REALISM READY', len(bpy.data.objects))
