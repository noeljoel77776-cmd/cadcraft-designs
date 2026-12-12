import bpy, math, random
random.seed(11)
lin = lambda h: tuple(((int(h[i:i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (0, 2, 4))
lawn = bpy.data.objects['Lawn']
for md in [md for md in lawn.modifiers if md.type == 'PARTICLE_SYSTEM']: lawn.modifiers.remove(md)
for o in [o for o in bpy.data.objects if o.name.startswith(('Palm', 'Car', 'Wheel', 'Shrub'))]:
    bpy.data.objects.remove(o, do_unlink=True)
def mixnode(mname):
    nt = bpy.data.materials[mname].node_tree
    return next((n for n in nt.nodes if n.type == 'MIX'), None), nt
# bright painted plaster: mostly the paint colour with a little of the scanned texture
for mname, col, fac in (('Plaster white', 'f4f1eb', 0.8), ('Fence', 'efe8dc', 0.75), ('Coping', 'e3dfd8', 0.7), ('Charcoal accent', '45423f', 0.8)):
    mx, nt = mixnode(mname); mx.blend_type = 'MIX'; mx.inputs['Factor'].default_value = fac; mx.inputs[7].default_value = (*lin(col), 1)
def add_tint(mname, col, blend='MULTIPLY', fac=1.0):
    m = bpy.data.materials[mname]; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); src = b.inputs['Base Color'].links[0].from_socket
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = blend; mx.inputs['Factor'].default_value = fac
    nt.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*lin(col), 1); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
add_tint('Pavers', 'd08a66')
add_tint('Lawn', '6f9f3a', 'MULTIPLY', 1.0)
add_tint('Lawn', 'a9cf6a', 'SCREEN', 0.25)
# shrubs: displaced leaf clumps along the front flower beds
cloud = bpy.data.textures['LeafClouds']
def bush(x, y, r):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=(x, y, 0.25 + r * 0.7))
    o = bpy.context.active_object; o.name = 'Bush'; o.scale.z = 0.75
    d = o.modifiers.new('Leaves', 'DISPLACE'); d.texture = cloud; d.strength = r * 0.5
    o.data.materials.append(bpy.data.materials['Leaf']); o.data.shade_smooth()
    for c in o.users_collection: c.objects.unlink(o)
    bpy.data.collections['Site'].objects.link(o)
for x0, x1 in ((0.5, 6.8), (13.5, 17.8)):
    x = x0
    while x < x1:
        bush(x + random.uniform(-0.1, 0.1), -0.7 + random.uniform(-0.12, 0.12), random.uniform(0.3, 0.42)); x += 0.55
# bougainvillea-style flowering bushes at the gate and corners
fl = bpy.data.materials.get('Bougainvillea') or bpy.data.materials.new('Bougainvillea'); fl.use_nodes = True
fl.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*lin('c2306e'), 1)
for x, y in [(5.4, -10.2), (12.6, -10.2) , (-2.6, -10.2), (20.8, -10.2), (-2.6, 23.4)]:
    bush(x, y, 0.8); o = bpy.context.active_object; o.location.z = 0.6; o.data.materials[0] = fl
sc = bpy.context.scene; cy = sc.cycles
cy.samples = 64; cy.adaptive_threshold = 0.03; cy.caustics_reflective = False; cy.caustics_refractive = False
cy.blur_glossy = 1.0; cy.max_bounces = 6; cy.transmission_bounces = 4; cy.use_light_tree = True
bpy.ops.wm.save_as_mainfile(filepath='/Users/noel/Documents/CADCraft/house/Family_House_4BR.blend')
print('fixed + saved')
