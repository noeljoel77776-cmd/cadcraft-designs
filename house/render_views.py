import bpy, sys
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1600, 900
p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for d in p.devices: d.use = (d.type == 'METAL')
sc.cycles.device = 'GPU'
def lc(n): return bpy.context.view_layer.layer_collection.children[n]
views = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['front', 'street', 'aerial', 'back', 'inside']
CFG = {'front': ('Cam Front', False, True), 'aerial': ('Cam Aerial', True, True), 'back': ('Cam Back', False, True), 'inside': ('Cam Inside', False, False), 'street': ('Cam Street', True, True)}
for v in views:
    cam, fence, roof = CFG[v]
    bpy.data.collections['Fence'].hide_render = not fence; bpy.data.collections['Roof'].hide_render = not roof
    sc.camera = bpy.data.objects[cam]; sc.render.filepath = f'/Users/noel/Documents/CADCraft/house/renders/{v}.png'
    bpy.ops.render.render(write_still=True); print('RENDERED', v, flush=True)
