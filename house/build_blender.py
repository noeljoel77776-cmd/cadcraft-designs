"""Builds the 4-bedroom family house (same plan as the CADCraft drawing) in Blender.
Plan coordinates: metres from the house's south-west outside corner; front faces south (-Y). Z is up."""
import bpy, math

FFL, EXT, INT = 0.45, 0.2, 0.15
CEIL, TOP_W, TOP_C = 3.0, 3.9, 4.65

# ---------------------------------------------------------------- reset scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
for m in list(bpy.data.materials):
    if m.users == 0: bpy.data.materials.remove(m)
for me in list(bpy.data.meshes):
    if me.users == 0: bpy.data.meshes.remove(me)
scene = bpy.context.scene
COLS = {}
for n in ('Structure', 'Openings', 'Roof', 'Interior', 'Site', 'Fence', 'Cameras'):
    c = bpy.data.collections.new(n); scene.collection.children.link(c); COLS[n] = c

def mat(name, rgb, rough=0.8, metal=0.0, alpha=1.0, transmission=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if transmission:
        b.inputs['Transmission Weight'].default_value = transmission
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
    return m
def srgb(h):
    h = h.lstrip('#'); v = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92 for c in v)
M = {k: mat(k, srgb(v[0]), *v[1:]) for k, v in {
    'Plaster white': ('f3f1ec', 0.85), 'Charcoal accent': ('4b4845', 0.8), 'Coping': ('d8d5cf', 0.7),
    'Stone cladding': ('8c7f70', 0.95), 'Plinth stone': ('8e8a83', 0.9), 'Concrete': ('b9b4ac', 0.9),
    'Alu frame': ('33373b', 0.45, 0.6), 'Glass': ('9fb7c6', 0.03, 0.0, 0.35, 0.9),
    'Timber': ('7b4b2c', 0.55), 'Steel': ('2b2d30', 0.45, 0.7), 'Roof sheet': ('9aa0a6', 0.4, 0.8),
    'Pavers': ('9e7860', 0.9), 'Lawn': ('5f8a3c', 1.0), 'Floor tile': ('e4e0d8', 0.35),
    'Wood floor': ('b08259', 0.5), 'Wet floor': ('c9d1d3', 0.3), 'Fence': ('e9e4da', 0.9), 'Soil': ('7a5236', 1.0),
    'Sofa': ('3f5d63', 0.9), 'Bedding': ('f2efe8', 0.9), 'Throw': ('b98f63', 0.9), 'Furniture': ('9c7a58', 0.6),
    'Worktop': ('2f3236', 0.3), 'Sanitary': ('ffffff', 0.15), 'Leaf': ('3e6b34', 0.9), 'Trunk': ('5b4330', 0.9),
    'Tank': ('2a2a2a', 0.6), 'Car silver': ('b8bcc2', 0.3, 0.8), 'Car red': ('7d1f1f', 0.3, 0.6), 'Earth': ('a48a63', 1.0),
}.items()}

def _link(o, col):
    for c in o.users_collection: c.objects.unlink(o)
    COLS[col].objects.link(o)
def box(x1, y1, x2, y2, z0, z1, m, col='Structure', name='Box'):
    if abs(x2 - x1) < 1e-4 or abs(y2 - y1) < 1e-4 or z1 - z0 < 1e-4: return None
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x1 + x2) / 2, (y1 + y2) / 2, (z0 + z1) / 2))
    o = bpy.context.active_object; o.name = name
    o.scale = (abs(x2 - x1), abs(y2 - y1), z1 - z0)
    o.data.materials.append(M[m]); _link(o, col); return o
def cyl(x, y, r, z0, z1, m, col='Site', verts=24, name='Cylinder'):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=z1 - z0, location=(x, y, (z0 + z1) / 2))
    o = bpy.context.active_object; o.name = name; o.data.materials.append(M[m]); _link(o, col); return o

# ---------------------------------------------------------------- ground, plot, paving
PX0, PY0, PW, PD = -3.5, -11, 25, 35
bpy.ops.mesh.primitive_plane_add(size=300, location=(9, 6, -0.02)); g = bpy.context.active_object
g.name = 'Ground'; g.data.materials.append(M['Earth']); _link(g, 'Site')
box(PX0, PY0, PX0 + PW, PY0 + PD, -0.02, 0.0, 'Lawn', 'Site', 'Lawn')
box(6, PY0 + 0.23, 12.3, -3.3, 0, 0.03, 'Pavers', 'Site', 'Driveway')
box(12.3, -8.4, 18.3, -2.6, 0, 0.03, 'Pavers', 'Site', 'Carport floor')
box(8.6, 14.4, 11.6, 16.5, 0, 0.03, 'Pavers', 'Site', 'Back path')

# ---------------------------------------------------------------- slab, porch, floors
box(0, 0, 18, 12, 0, FFL, 'Plinth stone', name='Floor slab')
box(7.2, -2.4, 13, 0, 0, FFL, 'Plinth stone', name='Porch slab'); box(7.2, 12, 13, 14.4, 0, FFL, 'Plinth stone', name='Veranda slab')
for i, (a, b) in enumerate([(9.0, 10.8), (8.85, 10.95), (8.7, 11.1)]):
    box(a, -2.4 - (i + 1) * 0.3, b, -2.4 - i * 0.3, 0, FFL - (i + 1) * 0.15, 'Concrete', name=f'Step {i + 1}')
box(7.2, -2.4, 13, 0, FFL, FFL + 0.01, 'Floor tile', 'Interior', 'Porch tiles')
box(7.2, 12, 13, 14.4, FFL, FFL + 0.01, 'Wood floor', 'Interior', 'Veranda deck')
for a, b, c, d, k, n in [
    (0, 0, 3.6, 4.8, 'Wood floor', 'Bedroom 2'), (3.6, 0, 7.2, 4.8, 'Wood floor', 'Bedroom 3'),
    (2.6, 6, 7.2, 12, 'Wood floor', 'Master bedroom'), (13, 0, 18, 4.2, 'Wood floor', 'Guest bedroom'),
    (0, 6, 2.6, 12, 'Wet floor', 'Bath + en-suite'), (13, 4.2, 18, 6.6, 'Wet floor', 'Guest WC + shower'),
    (15.2, 10.2, 18, 12, 'Wet floor', 'Laundry'), (0, 4.8, 7.2, 6, 'Floor tile', 'Corridor'),
    (7.2, 0, 13, 12, 'Floor tile', 'Living + dining'), (13, 6.6, 18, 10.2, 'Floor tile', 'Kitchen'),
    (13, 10.2, 15.2, 12, 'Floor tile', 'Pantry')]:
    box(a, b, c, d, FFL, FFL + 0.012, k, 'Interior', 'Floor ' + n)

# ---------------------------------------------------------------- walls with openings
def W(a, b, s, h, k): return dict(a=a, b=b, s=s, h=h, k=k)
def WIN(a, b, s=0.9): return W(a, b, s, 2.4, 'win')
def ID(a, b): return W(a, b, 0, 2.1, 'open')
ext_top = lambda x: TOP_C if 7.2 < x < 13 else TOP_W
WALLS = [
    ('H', 0, 0, 18, EXT, [WIN(1, 2.6), WIN(4.6, 6.2), WIN(7.7, 8.9), W(9.3, 10.5, 0, 2.7, 'door'), WIN(10.9, 12.6, 0.3),
                          WIN(14.7, 16.5), W(7.8, 12.4, 3.6, 4.35, 'win')], ext_top, [7.2, 13], False),
    ('H', 12, 0, 18, EXT, [WIN(0.9, 1.7, 1.5), WIN(3.6, 5.6), W(8.6, 11.6, 0, 2.4, 'slide'), WIN(13.8, 14.6, 1.2),
                           W(15.4, 16.3, 0, 2.1, 'back'), W(7.8, 12.4, 3.6, 4.35, 'win')], ext_top, [7.2, 13], False),
    ('V', 0, 0, 12, EXT, [WIN(1.6, 2.8), WIN(7, 7.8, 1.5), WIN(10.2, 11, 1.5)], lambda x: TOP_W, [], False),
    ('V', 18, 0, 12, EXT, [WIN(1.4, 3), WIN(5, 5.8, 1.5), WIN(7.4, 9.4, 1.1)], lambda x: TOP_W, [], False),
    ('H', 4.8, 0, 7.2, INT, [ID(2.4, 3.3), ID(3.9, 4.8)], None, [], False),
    ('H', 6, 0, 7.2, INT, [ID(1, 1.8), ID(6, 6.9)], None, [], False),
    ('V', 3.6, 0, 4.8, INT, [], None, [], False),
    ('V', 7.2, 0, 12, INT, [W(4.8, 6, 0, 2.4, 'open')], lambda x: TOP_C, [], True),
    ('V', 2.6, 6, 12, INT, [ID(10, 10.8)], None, [], False),
    ('H', 9, 0, 2.6, INT, [], None, [], False),
    ('V', 13, 0, 12, INT, [ID(2.8, 3.7), ID(5, 5.8), W(7.2, 9.6, 0, 2.4, 'open')], lambda x: TOP_C, [], True),
    ('H', 4.2, 13, 18, INT, [ID(16.2, 17)], None, [], False),
    ('V', 15.4, 4.2, 6.6, INT, [], None, [], False),
    ('H', 6.6, 13, 18, INT, [], None, [], False),
    ('H', 10.2, 13, 18, INT, [ID(13.6, 14.4), ID(16.2, 17)], None, [], False),
    ('V', 15.2, 10.2, 12, INT, [], None, [], False),
]
def wall_box(o, c, t, u, v, z0, z1, m, col, name):
    if o == 'H': return box(u, c - t / 2, v, c + t / 2, z0, z1, m, col, name)
    return box(c - t / 2, u, c + t / 2, v, z0, z1, m, col, name)
openings = []
for o, c, s, e, t, ops, top_fn, breaks, raised in WALLS:
    top_fn = top_fn or (lambda x: CEIL)
    bps = {s - (EXT / 2 if t == EXT else 0), e + (EXT / 2 if t == EXT else 0), *breaks}
    for op in ops: bps |= {op['a'], op['b']}; openings.append(dict(o=o, c=c, t=t, **op))
    xs = sorted(bps)
    for u, v in zip(xs, xs[1:]):
        mid, top = (u + v) / 2, top_fn((u + v) / 2)
        cur, spans = 0.0, []
        for g in sorted([op for op in ops if op['a'] <= mid <= op['b']], key=lambda q: q['s']):
            if g['s'] > cur: spans.append((cur, g['s']))
            cur = max(cur, g['h'])
        if cur < top: spans.append((cur, top))
        for h0, h1 in spans:
            for p0, p1 in ([(h0, CEIL), (CEIL, h1)] if h0 < CEIL < h1 else [(h0, h1)]):
                above = p0 >= CEIL - 1e-6
                m = 'Charcoal accent' if above and ((o == 'H' and 7.2 < mid < 13) or raised) else 'Plaster white'
                wall_box(o, c, t, u, v, FFL + p0, FFL + p1, m, 'Roof' if above and raised else 'Structure',
                         'Parapet' if above else 'Wall')
        if t == EXT or raised:
            wall_box(o, c, t + 0.08, u - 0.03, v + 0.03, FFL + top, FFL + top + 0.06, 'Coping',
                     'Roof' if raised else 'Structure', 'Coping')

for op in openings:
    o, c, a, b = op['o'], op['c'], op['a'], op['b']
    z0, z1, ln = FFL + op['s'], FFL + op['h'], op['b'] - op['a']
    if op['k'] in ('win', 'slide'):
        wall_box(o, c, 0.03, a, b, z0, z1, 'Glass', 'Openings', 'Glass')
        panes = max(1, round(ln / 0.6))
        for i in range(panes + 1):
            p = a + ln * i / panes
            wall_box(o, c, 0.1, p - 0.03, p + 0.03, z0, z1, 'Alu frame', 'Openings', 'Mullion')
        for zz in (z0, z1 - 0.06):
            wall_box(o, c, 0.1, a, b, zz, zz + 0.06, 'Alu frame', 'Openings', 'Frame')
        if op['t'] == EXT and op['s'] > 0.1:
            out = -1 if (o == 'H' and c < 6) or (o == 'V' and c < 9) else 1
            sc = c + out * 0.13
            wall_box(o, sc, 0.18, a - 0.08, b + 0.08, z0 - 0.05, z0, 'Coping', 'Openings', 'Sill')
    elif op['k'] == 'door':
        mid = (a + b) / 2
        for p, q in ((a, mid), (mid, b)):
            wall_box(o, c, 0.06, p + 0.01, q - 0.01, z0, z1, 'Timber', 'Openings', 'Entrance door')
            wall_box(o, c, 0.08, p + 0.12, p + 0.2, z0 + 0.3, z1 - 0.3, 'Glass', 'Openings', 'Door glass')
    elif op['k'] == 'back':
        wall_box(o, c, 0.06, a, b, z0, z1, 'Steel', 'Openings', 'Back door')

box(0, -0.13, 0.75, -0.1, FFL, FFL + TOP_W - 0.1, 'Stone cladding', name='Stone feature front')
box(-0.13, 0, -0.1, 4.8, FFL, FFL + TOP_W - 0.1, 'Stone cladding', name='Stone feature side')

# porch + veranda columns and canopies
for i, (y1, y2) in enumerate([(-2.4, 0), (12, 14.4)]):
    yc = y1 + 0.15 if i == 0 else y2 - 0.15
    for x in (7.35, 12.85): box(x - 0.15, yc - 0.15, x + 0.15, yc + 0.15, FFL, FFL + CEIL, 'Charcoal accent', name='Column')
    box(7.0, y1 - 0.2 if i == 0 else y1, 13.2, y2 if i == 0 else y2 + 0.2, FFL + CEIL, FFL + CEIL + 0.35, 'Plaster white', name='Canopy')
    box(7.05, y1 - 0.15 if i == 0 else y1, 13.15, y2 if i == 0 else y2 + 0.15, FFL + CEIL - 0.02, FFL + CEIL, 'Timber', name='Canopy soffit')

# ---------------------------------------------------------------- concealed roof
box(0.1, 0.1, 7.15, 11.9, FFL + CEIL, FFL + CEIL + 0.12, 'Concrete', 'Roof', 'Ceiling west')
box(13.05, 0.1, 17.9, 11.9, FFL + CEIL, FFL + CEIL + 0.12, 'Concrete', 'Roof', 'Ceiling east')
box(7.3, 0.1, 12.95, 11.9, FFL + 4.4, FFL + 4.5, 'Concrete', 'Roof', 'Ceiling centre')
def sheet(x1, y1, x2, y2, z_low, z_high, name):
    o = box(x1, y1, x2, y2, 0, 0.03, 'Roof sheet', 'Roof', name)
    d, rise = y2 - y1, z_high - z_low
    o.scale.y = math.hypot(d, rise); o.location.z = (z_low + z_high) / 2
    o.rotation_euler.x = math.atan2(rise, d)
sheet(0.15, 0.15, 7.1, 11.85, FFL + CEIL + 0.2, FFL + CEIL + 0.75, 'Roof sheets west')
sheet(13.1, 0.15, 17.85, 11.85, FFL + CEIL + 0.2, FFL + CEIL + 0.75, 'Roof sheets east')
sheet(7.35, 0.15, 12.9, 11.85, FFL + 4.52, FFL + 4.6, 'Roof sheets centre')

# ---------------------------------------------------------------- furniture
def F(x1, y1, x2, y2, h0, h1, m, name='Furniture'): return box(x1, y1, x2, y2, FFL + h0, FFL + h1, m, 'Interior', name)
def bed(x, y_head, w, l, d):
    y2 = y_head + d * l; lo, hi = min(y_head, y2), max(y_head, y2)
    F(x, lo, x + w, hi, 0, 0.45, 'Furniture', 'Bed frame'); F(x + 0.03, lo + 0.03, x + w - 0.03, hi - 0.03, 0.45, 0.6, 'Bedding', 'Mattress')
    F(x, min(y_head + d * 0.6, y2), x + w, max(y_head + d * 0.6, y2), 0.6, 0.62, 'Throw', 'Throw')
    F(x - 0.02, min(y_head, y_head + d * 0.06), x + w + 0.02, max(y_head, y_head + d * 0.06), 0, 1.1, 'Timber', 'Headboard')
    for sx in (x - 0.5, x + w + 0.05):
        F(sx, min(y_head, y_head + d * 0.45), sx + 0.45, max(y_head, y_head + d * 0.45), 0, 0.5, 'Furniture', 'Side table')
bed(1.1, 4.7, 1.4, 2.0, -1); bed(4.7, 4.7, 1.4, 2.0, -1); bed(4.1, 11.9, 1.8, 2.0, -1); bed(14.5, 0.1, 1.5, 2.0, 1)
for a, b, c, d in [(0.15, 0.1, 1.7, 0.7), (5.7, 0.1, 7.1, 0.7), (2.7, 6.1, 3.3, 9.5), (17.2, 3.1, 17.9, 4.0)]:
    F(a, b, c, d, 0, 2.2, 'Wood floor', 'Wardrobe')
F(6.45, 7.4, 7.05, 8.8, 0, 0.8, 'Furniture', 'Dresser')
F(8.0, 2.2, 10.9, 3.4, 0, 0.012, 'Throw', 'Rug')
F(7.4, 1.6, 8.25, 5.2, 0, 0.42, 'Sofa', 'Sofa'); F(8.25, 1.6, 10.6, 2.45, 0, 0.42, 'Sofa', 'Sofa')
F(7.4, 1.6, 7.6, 5.2, 0.42, 0.8, 'Sofa', 'Sofa back'); F(8.25, 1.6, 10.6, 1.8, 0.42, 0.8, 'Sofa', 'Sofa back')
F(8.9, 3.0, 10.3, 4.0, 0, 0.4, 'Timber', 'Coffee table')
F(12.5, 1.8, 12.9, 4.8, 0, 0.5, 'Worktop', 'TV unit'); F(12.88, 2.5, 12.92, 4.1, 1.0, 1.9, 'Steel', 'TV')
F(8.8, 7.8, 11.4, 8.9, 0.72, 0.76, 'Timber', 'Dining top'); F(9.0, 7.95, 11.2, 8.75, 0, 0.72, 'Timber', 'Dining base')
for x, y in [(9.0, 7.3), (9.65, 7.3), (10.3, 7.3), (10.95, 7.3), (9.0, 9.0), (9.65, 9.0), (10.3, 9.0), (10.95, 9.0)]:
    F(x, y, x + 0.45, y + 0.4, 0, 0.45, 'Furniture', 'Chair')
F(17.3, 6.7, 17.9, 10.1, 0, 0.9, 'Worktop', 'Worktop'); F(15.0, 9.5, 17.3, 10.1, 0, 0.9, 'Worktop', 'Worktop')
F(17.55, 6.7, 17.9, 7.3, 1.5, 2.2, 'Sanitary', 'Wall unit'); F(15.0, 9.75, 17.9, 10.1, 1.5, 2.2, 'Sanitary', 'Wall unit')
F(14.1, 7.6, 15.7, 8.5, 0, 0.92, 'Sanitary', 'Island'); F(14.05, 7.55, 15.75, 8.55, 0.92, 0.96, 'Worktop', 'Island top')
F(13.1, 9.3, 13.8, 10.05, 0, 1.8, 'Steel', 'Fridge')
for x, y in [(0.45, 8.2), (2.15, 9.6), (15.85, 6.0), (14.95, 5.4)]: F(x - 0.2, y - 0.25, x + 0.2, y + 0.25, 0, 0.42, 'Sanitary', 'WC')
for a, b, c, d in [(1.6, 7.0, 2.5, 7.95), (0.1, 11.0, 1.3, 11.9), (16.9, 5.6, 17.9, 6.5)]:
    F(a, b, c, d, 0, 0.05, 'Sanitary', 'Shower tray'); F(a, b, c, b + 0.02, 0.05, 2.0, 'Glass', 'Shower screen')
for a, b, c, d in [(1.7, 8.55, 2.1, 8.95), (0.5, 9.1, 0.9, 9.5), (1.1, 9.1, 1.5, 9.5), (17.35, 4.35, 17.75, 4.75), (13.8, 6.1, 14.2, 6.5)]:
    F(a, b, c, d, 0, 0.85, 'Sanitary', 'Basin')
F(17.2, 11.2, 17.9, 11.9, 0, 0.85, 'Sanitary', 'Washing machine'); F(17.2, 10.3, 17.9, 11.0, 0, 0.85, 'Sanitary', 'Laundry sink')
F(13.1, 11.5, 15.1, 11.9, 0, 2.0, 'Wood floor', 'Pantry shelf'); F(14.7, 10.3, 15.1, 11.5, 0, 2.0, 'Wood floor', 'Pantry shelf')
for x, y in [(8.2, 13.0), (11.0, 13.0)]:
    F(x, y, x + 0.8, y + 0.8, 0, 0.4, 'Timber', 'Lounge chair'); F(x, y + 0.65, x + 0.8, y + 0.8, 0.4, 0.8, 'Timber', 'Lounge chair back')
F(9.5, 13.1, 10.5, 13.7, 0, 0.45, 'Timber', 'Veranda table')

# ---------------------------------------------------------------- site
FH, FT = 2.1, 0.23
fx0, fy0, fx1, fy1 = PX0, PY0, PX0 + PW, PY0 + PD
for a in [(fx0, fy0, 6, fy0 + FT), (12, fy0, fx1, fy0 + FT), (fx1 - FT, fy0, fx1, fy1), (fx0, fy1 - FT, fx1, fy1), (fx0, fy0, fx0 + FT, fy1)]:
    box(*a, 0, FH, 'Fence', 'Fence', 'Boundary wall')
x = fx0
while x <= fx1 + 1e-6:
    if not 6 < x < 12: box(x - 0.15, fy0 - 0.04, x + 0.15, fy0 + FT + 0.04, 0, FH + 0.15, 'Charcoal accent', 'Fence', 'Pier')
    x += 3.125
box(6, fy0 + 0.02, 10.5, fy0 + 0.1, 0.05, 1.9, 'Steel', 'Fence', 'Sliding gate')
box(10.5, fy0, 11, fy0 + FT, 0, FH + 0.15, 'Charcoal accent', 'Fence', 'Gate pier')
box(11.0, fy0 + 0.05, 12, fy0 + 0.1, 0.05, 1.9, 'Steel', 'Fence', 'Pedestrian gate')
for x, y in [(12.5, -8.2), (18.1, -8.2), (12.5, -2.8), (18.1, -2.8)]: box(x - 0.06, y - 0.06, x + 0.06, y + 0.06, 0, 2.6, 'Steel', 'Site', 'Carport post')
box(12.3, -8.4, 18.3, -2.6, 2.6, 2.75, 'Roof sheet', 'Site', 'Carport roof')
def car(x, y, m):
    box(x - 0.9, y - 2.2, x + 0.9, y + 2.2, 0.25, 0.9, m, 'Site', 'Car body')
    box(x - 0.8, y - 1.1, x + 0.8, y + 1.3, 0.9, 1.45, 'Glass', 'Site', 'Car glass')
    box(x - 0.78, y - 1.0, x + 0.78, y + 1.2, 1.42, 1.48, m, 'Site', 'Car roof')
    for dx, dy in [(-0.85, -1.4), (0.85, -1.4), (-0.85, 1.4), (0.85, 1.4)]:
        w = cyl(x + dx, y + dy, 0.33, -0.11, 0.11, 'Tank', 'Site', 16, 'Wheel')
        w.rotation_euler.y = math.pi / 2; w.location.z = 0.33
car(13.8, -5.5, 'Car silver'); car(16.8, -5.5, 'Car red')
box(12.5, -10.7, 14.5, -8.7, 0, 2.6, 'Plaster white', 'Site', 'Guard house')
box(12.4, -10.8, 14.6, -8.6, 2.6, 2.75, 'Charcoal accent', 'Site', 'Guard house roof')
for x, y in [(17.6, 16.1), (19.4, 16.1), (17.6, 17.9), (19.4, 17.9)]: box(x - 0.07, y - 0.07, x + 0.07, y + 0.07, 0, 3.0, 'Steel', 'Site', 'Tank tower leg')
box(17.5, 16.0, 19.5, 18.0, 3.0, 3.12, 'Steel', 'Site', 'Tank platform')
cyl(18.0, 17.0, 0.9, 3.12, 5.0, 'Tank', 'Site', 32, 'Water tank 5000L'); cyl(19.0, 17.0, 0.9, 3.12, 5.0, 'Tank', 'Site', 32, 'Water tank 5000L')
box(12, 17.5, 16.5, 21, 0, 0.1, 'Concrete', 'Site', 'Outside kitchen slab')
for x, y in [(12.1, 17.6), (16.4, 17.6), (12.1, 20.9), (16.4, 20.9)]: box(x - 0.1, y - 0.1, x + 0.1, y + 0.1, 0, 2.5, 'Timber', 'Site', 'Shed post')
box(11.9, 17.4, 16.6, 21.1, 2.5, 2.6, 'Roof sheet', 'Site', 'Shed roof'); box(14.8, 20.3, 16.4, 20.9, 0.1, 0.95, 'Concrete', 'Site', 'Outside cooker')
box(-2, 17.5, 1, 19, 0, 0.08, 'Concrete', 'Site', 'Septic tank lid'); cyl(-0.5, 21.5, 1.25, 0, 0.06, 'Concrete', 'Site', 32, 'Soak pit cover')
def tree(x, y, r):
    cyl(x, y, 0.14 * r, 0, 1.6 * r, 'Trunk', 'Site', 8, 'Tree trunk')
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.2 * r, location=(x, y, 2.3 * r))
    o = bpy.context.active_object; o.name = 'Tree crown'; o.data.materials.append(M['Leaf']); _link(o, 'Site')
for x, y, r in [(-1.5, -8, 1.5), (2, -4.5, 1.2), (-1.5, -2, 1.0), (20, 1, 1.1), (20, 7, 1.1), (5.5, 20, 1.5), (-2, 10, 1.0), (8, 21.5, 1.2)]:
    tree(x, y, r)
box(0.2, -1.1, 6.8, -0.3, 0, 0.25, 'Soil', 'Site', 'Flower bed'); box(13.2, -1.1, 17.8, -0.3, 0, 0.25, 'Soil', 'Site', 'Flower bed')
for x0, x1 in ((0.5, 6.8), (13.5, 17.8)):
    x = x0
    while x < x1: cyl(x, -0.7, 0.28, 0.25, 0.75, 'Leaf', 'Site', 7, 'Shrub'); x += 0.7

# ---------------------------------------------------------------- sun, sky, cameras
sun = bpy.data.lights.new('Sun', 'SUN'); sun.energy = 4.0; sun.angle = math.radians(1.5)
so = bpy.data.objects.new('Sun', sun); so.rotation_euler = (math.radians(45), math.radians(10), math.radians(-35)); COLS['Cameras'].objects.link(so)
world = scene.world or bpy.data.worlds.new('World'); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value = (*srgb('bcd6e6'), 1); bg.inputs['Strength'].default_value = 1.0

def camera(name, loc, target, lens=30):
    cd = bpy.data.cameras.new(name); cd.lens = lens
    co = bpy.data.objects.new(name, cd); co.location = loc; COLS['Cameras'].objects.link(co)
    t = bpy.data.objects.new(name + ' target', None); t.location = target; COLS['Cameras'].objects.link(t)
    c = co.constraints.new('TRACK_TO'); c.target = t; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
    return co
cam_front = camera('Cam Front', (-4, -26, 6.5), (9, 4, 2.2), 30)
camera('Cam Aerial', (-20, -24, 32), (9, 6, 0), 32)
camera('Cam Back', (26, 32, 8), (9, 8, 2), 30)
camera('Cam Inside', (4, -8, 20), (9, 6, 0), 26)
scene.camera = cam_front
scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
try: scene.render.engine = 'BLENDER_EEVEE_NEXT'
except Exception: scene.render.engine = 'BLENDER_EEVEE'
print('HOUSE BUILT', len(bpy.data.objects), 'objects')
