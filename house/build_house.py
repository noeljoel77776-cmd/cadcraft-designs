"""Modern 4-bedroom family house (Tanzania, 250-300M TSh) drawn in CADCraft.
Units: millimetres. Plan origin = south-west outside corner of the house (front faces south, y=0)."""
import math
from mcp import MCP

m = MCP()
def ex(cmd, **p):
    return m.text('execute', command=cmd, params=p)

m.text('new_drawing', metric=True)
LAYERS = {
    'A-WALL': 'white', 'A-DOOR': 'yellow', 'A-GLAZ': 'cyan', 'A-FURN': '8', 'A-FIXT': '9',
    'A-TEXT': 'white', 'A-DIMS': 'green', 'A-AREA': '252', 'A-ELEV': 'white', 'A-ELEV-FILL': '251',
    'A-SITE': 'white', 'A-LAND': '94', 'A-TITLE': 'white', 'A-PORCH': '8',
}
for n, c in LAYERS.items():
    ex('layer.new', name=n, color=c)
def layer(n): ex('layer.current', name=n)

ex('dimstyle', name='ARCH', current=True, DIMTXT=220, DIMASZ=120, DIMTSZ=120, DIMEXO=120,
   DIMEXE=120, DIMDEC=0, DIMGAP=60, DIMTAD=1)

def pl(pts, closed=False, width=None):
    p = {'vertices': [list(map(float, q)) for q in pts], 'closed': closed}
    if width: p['width'] = width
    return ex('pline', **p)
def rect(x1, y1, x2, y2): return pl([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], closed=True)
def line(a, b): return ex('line', points=[list(a), list(b)])
def text(x, y, s, h=200, j='MC', rot=0): return ex('text', at=[x, y], text=s, height=h, justify=j, rotation=rot)
def mtext(x, y, s, h=200, w=None):
    p = dict(at=[x, y], text=s, height=h, justify='TL')
    if w: p['width'] = w
    return ex('mtext', **p)
def circle(c, r): return ex('circle', center=list(c), radius=r)
def arc(c, r, a0, a1): return ex('arc', center=list(c), radius=r, start=a0, end=a1)
def dim(p1, p2, at): return ex('dimlinear', p1=list(p1), p2=list(p2), at=list(at))

# ---------------------------------------------------------------- walls
EXT, INT = 200, 150
# (orientation, fixed coord, start, end, thickness, openings[(a,b)])
WALLS = [
    ('H', 0,     0, 18000, EXT, [(1000, 2600), (4600, 6200), (7700, 8900), (9300, 10500), (10900, 12600), (14700, 16500)]),
    ('H', 12000, 0, 18000, EXT, [(900, 1700), (3600, 5600), (8600, 11600), (13800, 14600), (15400, 16300)]),
    ('V', 0,     0, 12000, EXT, [(1600, 2800), (7000, 7800), (10200, 11000)]),
    ('V', 18000, 0, 12000, EXT, [(1400, 3000), (5000, 5800), (7400, 9400)]),
    ('H', 4800,  0, 7200, INT, [(2400, 3300), (3900, 4800)]),
    ('H', 6000,  0, 7200, INT, [(1000, 1800), (6000, 6900)]),
    ('V', 3600,  0, 4800, INT, []),
    ('V', 7200,  0, 12000, INT, [(4800, 6000)]),
    ('V', 2600,  6000, 12000, INT, [(10000, 10800)]),
    ('H', 9000,  0, 2600, INT, []),
    ('V', 13000, 0, 12000, INT, [(2800, 3700), (5000, 5800), (7200, 9600)]),
    ('H', 4200,  13000, 18000, INT, [(16200, 17000)]),
    ('V', 15400, 4200, 6600, INT, []),
    ('H', 6600,  13000, 18000, INT, []),
    ('H', 10200, 13000, 18000, INT, [(13600, 14400), (16200, 17000)]),
    ('V', 15200, 10200, 12000, INT, []),
]
layer('A-WALL')
for o, c, s, e, t, ops in WALLS:
    # pieces between openings; wall ends (not opening jambs) extend half the outer wall so joints close
    cuts = [(s - EXT / 2, None)] + [x for op in sorted(ops) for x in ((op[0], 'o'), (op[1], 'o'))] + [(e + EXT / 2, None)]
    for i in range(0, len(cuts), 2):
        a, b = cuts[i][0], cuts[i + 1][0]
        if b - a < 1: continue
        pl([(a, c), (b, c)] if o == 'H' else [(c, a), (c, b)], width=t)

# ---------------------------------------------------------------- doors (hinge point, width, wall dir, swing dir)
def door(hinge, w, along, swing):
    """along: unit vector from hinge to the other jamb; swing: unit vector the leaf opens towards."""
    hx, hy = hinge
    tip = (hx + swing[0] * w, hy + swing[1] * w)
    line(hinge, tip)
    a0 = math.degrees(math.atan2(along[1], along[0])); a1 = math.degrees(math.atan2(swing[1], swing[0]))
    # arc goes CCW from start to end
    if (a1 - a0) % 360 > 180: a0, a1 = a1, a0
    arc(hinge, w, a0 % 360, a1 % 360)
layer('A-DOOR')
X, Y, nX, nY = (1, 0), (0, 1), (-1, 0), (0, -1)
# main entrance: double leaf 2 x 600 opening inwards
door((9300, 0), 600, X, Y); door((10500, 0), 600, nX, Y)
door((3300, 4800), 900, nX, nY)    # bedroom 2
door((3900, 4800), 900, X, nY)     # bedroom 3
door((6900, 6000), 900, nX, Y)     # master
door((1000, 6000), 800, X, Y)      # shared bath
door((2600, 10800), 800, nY, nX)   # en-suite
door((13000, 3700), 900, nY, X)    # guest bedroom
door((17000, 4200), 800, nX, nY)   # guest shower
door((13000, 5800), 800, nY, X)    # guest WC
door((13600, 10200), 800, X, Y)    # pantry
door((17000, 10200), 800, nX, Y)   # laundry
door((15400, 12000), 900, X, Y)    # back door (opens out, steel security door)

# ---------------------------------------------------------------- windows (3 lines in the opening) + sliders
layer('A-GLAZ')
for o, c, s, e, t, ops in WALLS:
    if t != EXT: continue
    for a, b in ops:
        if (o, c, a) in {('H', 0, 9300), ('H', 12000, 15400)}: continue  # doors
        for d in (-t / 2, 0, t / 2) if (o, c, a) != ('H', 12000, 8600) else (-t / 2, -30, 30, t / 2):
            line((a, c + d), (b, c + d)) if o == 'H' else line((c + d, a), (c + d, b))
        if o == 'H': line((a, c - t / 2), (a, c + t / 2)); line((b, c - t / 2), (b, c + t / 2))
        else: line((c - t / 2, a), (c + t / 2, a)); line((c - t / 2, b), (c + t / 2, b))

# ---------------------------------------------------------------- porch, veranda, steps
layer('A-PORCH')
rect(7200, -2400, 13000, 0); rect(7200, 12000, 13000, 14400)
for cx, cy in [(7350, -2250), (12850, -2250), (7350, 14250), (12850, 14250)]:
    rect(cx - 150, cy - 150, cx + 150, cy + 150)
    ex('hatch', points=[[cx, cy]], pattern='SOLID')
for i, y in enumerate((-2400, -2700, -3000)):   # three entrance steps
    rect(9000 - i * 150, y - 300, 10800 + i * 150, y)
ex('hatch', points=[[8000, -1200]], pattern='ANSI37', scale=600)
ex('hatch', points=[[8000, 13200]], pattern='ANSI37', scale=600)

# ---------------------------------------------------------------- furniture & fixtures
layer('A-FURN')
def bed(x, y, w, l, up=True):   # headboard against the wall at y (up=True: bed extends +y)
    s = 1 if up else -1
    rect(x, y, x + w, y + s * l)
    rect(x + 100, y + s * 80, x + w / 2 - 50, y + s * 500); rect(x + w / 2 + 50, y + s * 80, x + w - 100, y + s * 500)
    rect(x - 500, y, x - 50, y + s * 450); rect(x + w + 50, y, x + w + 500, y + s * 450)  # side tables
def wardrobe(x1, y1, x2, y2):
    rect(x1, y1, x2, y2); line((x1, y1), (x2, y2))
bed(1100, 4700, 1400, 2000, up=False); wardrobe(150, 100, 1700, 700)          # bedroom 2 (3' 6" x 6')
bed(4700, 4700, 1400, 2000, up=False); wardrobe(5700, 100, 7100, 700)         # bedroom 3
bed(4100, 11900, 1800, 2000, up=False); wardrobe(2700, 6100, 2700 + 600, 9500)  # master king bed + robe
rect(6450, 7400, 7050, 8800)   # dresser
bed(14500, 100, 1500, 2000);   wardrobe(17200, 1400 + 1700, 17900, 3300 + 700)   # guest bed + robe
# living room: L sofa, coffee table, TV unit
pl([(7400, 1600), (7400, 5200), (8250, 5200), (8250, 2450), (10600, 2450), (10600, 1600)], closed=True)
rect(8900, 3000, 10300, 4000)
rect(12500, 1800, 12900, 4800); text(12700, 3300, 'TV', 160, rot=90)
# dining table for 8 + chairs
rect(8800, 7800, 11400, 8900)
for x in (9000, 9650, 10300, 10950):
    rect(x, 7300, x + 450, 7700); rect(x, 9000, x + 450, 9400)
rect(8300, 8125, 8700, 8575); rect(11500, 8125, 11900, 8575)
# kitchen: L worktop + island, fridge
layer('A-FIXT')
pl([(17900, 6700), (17900, 10100), (15000, 10100), (15000, 9500), (17300, 9500), (17300, 6700)], closed=True)
rect(14100, 7600, 15700, 8500); text(14900, 8050, 'ISLAND', 140)
rect(13100, 9300, 13800, 10050); text(13450, 9675, 'FR', 140)
circle((17600, 8400), 220); rect(17400, 7300, 17850, 7800)  # sink, hob
rect(17400, 7300, 17850, 7800)
# sanitary: WC (rect + circle), basin, shower tray
def wc(p, d):   # p = point on the wall behind, d = direction the bowl points
    x, y = p; dx, dy = d
    if dx: rect(x, y - 250, x + dx * 200, y + 250)       # cistern
    else:  rect(x - 250, y, x + 250, y + dy * 200)
    circle((x + dx * 450, y + dy * 450), 220)           # bowl
def shower(x1, y1, x2, y2): rect(x1, y1, x2, y2); line((x1, y1), (x2, y2)); line((x1, y2), (x2, y1))
def basin(c, r=200): circle(c, r)
# shared bath (0..2600, 6000..9000)
wc((100, 8200), X); basin((1900, 8750)); shower(1600, 7000, 2500, 7950)
# en-suite (0..2600, 9000..12000)
shower(100, 11000, 1300, 11900); wc((2500, 9600), nX); basin((700, 9300)); basin((1300, 9300))
# guest shower (15400..18000, 4200..6600)
shower(16900, 5600, 17900, 6500); wc((15500, 6000), X); basin((17550, 4550))
# guest WC (13000..15400, 4200..6600)
wc((15300, 5400), nX); basin((14000, 6300))
# laundry: washer + sink
rect(17200, 11200, 17900, 11900); text(17550, 11550, 'WM', 140); rect(17200, 10300, 17900, 11000); basin((17550, 10650), 180)
# pantry shelves
rect(13100, 11500, 15100, 11900); rect(14700, 10300, 15100, 11500)

# ---------------------------------------------------------------- room labels
layer('A-TEXT')
ROOMS = [
    (1800, 2600, 'BEDROOM 2', '3.4 x 4.6 m'), (5400, 2600, 'BEDROOM 3', '3.4 x 4.6 m'),
    (4900, 8900, 'MASTER BEDROOM', '4.5 x 5.9 m'), (1050, 7700, 'BATH', '2.4 x 2.9'),
    (1300, 10500, 'EN-SUITE', '2.4 x 2.9'), (3600, 5400, 'CORRIDOR', '1.2 m wide'),
    (10100, 5100, 'LIVING ROOM', '5.6 x 6.0 m'), (10100, 10600, 'DINING', '5.6 x 5.8 m'),
    (16100, 2900, 'GUEST BEDROOM 4', '4.8 x 4.1 m'), (14200, 4800, 'GUEST WC', ''),
    (16700, 5000, 'SHOWER', ''), (15400, 7200, 'KITCHEN', '4.8 x 3.5 m'),
    (14100, 11250, 'PANTRY', ''), (16000, 11450, 'LAUNDRY', ''),
    (10100, -1300, 'ENTRANCE PORCH', '5.8 x 2.4 m'), (10100, 13300, 'BACK VERANDA', '5.8 x 2.4 m'),
]
for x, y, n, s in ROOMS:
    text(x, y, n, 220); s and text(x, y - 300, s, 160)
text(10100, 9950, '(open plan to living & kitchen)', 140)
text(9900, -450, 'MAIN ENTRANCE', 150)
text(10100, 11750, 'GLASS SLIDING DOOR 3.0 m', 130)
text(15850, 13150, 'BACK DOOR', 130)

# ---------------------------------------------------------------- dimensions
layer('A-DIMS')
for a, b in [(0, 3600), (3600, 7200), (7200, 13000), (13000, 18000)]:
    dim((a, 0), (b, 0), ((a + b) / 2, -3700))
dim((0, 0), (18000, 0), (9000, -4500))
for a, b in [(0, 4800), (4800, 6000), (6000, 12000)]:
    dim((0, a), (0, b), (-1300, (a + b) / 2))
dim((0, 0), (0, 12000), (-2100, 6000))
for a, b in [(0, 4200), (4200, 6600), (6600, 10200), (10200, 12000)]:
    dim((18000, a), (18000, b), (19300, (a + b) / 2))
for a, b in [(0, 2600), (2600, 7200), (7200, 13000), (13000, 15200), (15200, 18000)]:
    dim((a, 12000), (b, 12000), ((a + b) / 2, 15200))

layer('A-TITLE')
text(9000, -6000, 'GROUND FLOOR PLAN   1:100', 450)
text(9000, -6600, 'Built-up area 216 m2  +  porch & veranda 28 m2   |   Floor level +450 above ground', 220)

# ---------------------------------------------------------------- SITE PLAN (to the right) -----------------
SX, SY = 28000, -14000          # plot SW corner; plot 25 x 35 m
PW, PD = 25000, 35000
HX, HY = SX + 3500, SY + 11000  # house SW corner on the plot (house 18 x 12)
layer('A-SITE')
pl([(SX, SY), (SX + 9500, SY)], width=230); pl([(SX + 15500, SY), (SX + PW, SY)], width=230)   # front wall, 4.5m gate + 1m ped gate
pl([(SX + PW, SY), (SX + PW, SY + PD), (SX, SY + PD), (SX, SY)], width=230)
layer('A-DOOR')
line((SX + 9500, SY - 300), (SX + 14000, SY - 300)); text(SX + 11750, SY - 700, 'SLIDING GATE 4.5 m', 200)
door((SX + 14500, SY), 1000, X, Y)
layer('A-SITE')
rect(SX + 14000, SY + 300, SX + 14400, SY + 400)
rect(HX, HY, HX + 18000, HY + 12000)
ex('hatch', points=[[HX + 9000, HY + 6000]], pattern='ANSI31', scale=1500)
rect(HX + 7200, HY - 2400, HX + 13000, HY); rect(HX + 7200, HY + 12000, HX + 13000, HY + 14400)
text(HX + 9000, HY + 6600, 'HOUSE', 500); text(HX + 9000, HY + 5800, '18.0 x 12.0 m  (216 m2)', 280)
# driveway / parking + carport for 2 cars
layer('A-LAND')
rect(SX + 9500, SY + 230, SX + 15800, SY + 8400)
ex('hatch', points=[[SX + 13000, SY + 4000]], pattern='AR-BRSTD', scale=40) if False else ex('hatch', points=[[SX + 13000, SY + 4000]], pattern='ANSI37', scale=1200)
layer('A-SITE')
rect(SX + 15800, SY + 2600, SX + 21800, SY + 8400); text(SX + 18800, SY + 7700, 'CARPORT 6.0 x 5.8 m', 220)
for cx in (SX + 17300, SX + 20300):
    ex('rectang', p1=[cx - 900, SY + 2800], p2=[cx + 900, SY + 7200], fillet=400)
text(SX + 13000, SY + 6000, 'PAVED DRIVEWAY', 260); text(SX + 13000, SY + 5500, '(interlocking pavers)', 180)
rect(SX + 16000, SY + 300, SX + 18000, SY + 2300); text(SX + 17000, SY + 1300, 'GUARD', 200)
# services at the back
rect(SX + 1500, SY + 28500, SX + 4500, SY + 30000); text(SX + 3000, SY + 29250, 'SEPTIC TANK', 180)
circle((SX + 3000, SY + 32500), 1250); text(SX + 3000, SY + 32500, 'SOAK PIT', 180)
rect(SX + 21000, SY + 27000, SX + 23000, SY + 29000); line((SX + 21000, SY + 27000), (SX + 23000, SY + 29000))
line((SX + 21000, SY + 29000), (SX + 23000, SY + 27000)); text(SX + 22000, SY + 26600, 'WATER TANK TOWER 2 x 5000 L', 170)
rect(SX + 15500, SY + 28500, SX + 20000, SY + 32000); text(SX + 17750, SY + 30500, 'OUTSIDE KITCHEN', 200)
text(SX + 17750, SY + 30000, '/ DRYING YARD', 200)
layer('A-LAND')
for (x, y, r) in [(SX + 2000, SY + 3000, 1500), (SX + 5500, SY + 6500, 1200), (SX + 2000, SY + 9000, 1000),
                  (SX + 23500, SY + 12000, 1100), (SX + 23500, SY + 18000, 1100), (SX + 9000, SY + 31000, 1500)]:
    circle((x, y), r); circle((x, y), r * 0.35)
text(SX + 4000, SY + 1200, 'GARDEN / LAWN', 260); text(SX + 9000, SY + 28000, 'BACK YARD', 260)
layer('A-DIMS')
dim((SX, SY), (SX + PW, SY), (SX + PW / 2, SY - 2000)); dim((SX + PW, SY), (SX + PW, SY + PD), (SX + PW + 1800, SY + PD / 2))
dim((SX, HY), (HX, HY), (SX + 1750, HY + 6000)); dim((HX + 18000, HY), (SX + PW, HY), (HX + 18000 + 1750, HY + 6000))
dim((HX, SY), (HX, HY - 2400), (HX - 600, SY + 4000)) if False else dim((SX + 3000, SY), (SX + 3000, HY - 2400), (SX + 1100, SY + 4400))
# north arrow
layer('A-TITLE')
nx, ny = SX + PW - 1500, SY + PD - 2500
circle((nx, ny), 900); pl([(nx, ny + 800), (nx - 400, ny - 600), (nx, ny - 300), (nx + 400, ny - 600)], closed=True)
ex('hatch', points=[[nx - 100, ny - 200]], pattern='SOLID'); text(nx, ny + 1200, 'N', 400, j='BC')
text(SX + PW / 2, SY - 3600, 'SITE PLAN   1:200   (plot 25 x 35 m = 875 m2)', 450)

# ---------------------------------------------------------------- FRONT ELEVATION (below the plan) -----------
G = -24000    # ground line
F = G + 450   # finished floor
layer('A-ELEV')
pl([(-3000, G), (21500, G)], width=60)
rect(0, G, 18000, F); ex('hatch', points=[[300, G + 200]], pattern='ANSI31', scale=100)   # stone plinth
TOP_W, TOP_C = F + 3000 + 900, F + 3000 + 1650           # wings / centre feature parapet
rect(0, F, 7200, TOP_W); rect(13000, F, 18000, TOP_W); rect(7200, F, 13000, TOP_C)
for x1, x2, top in [(0, 7200, TOP_W), (13000, 18000, TOP_W), (7200, 13000, TOP_C)]:
    rect(x1 - 50, top - 150, x2 + 50, top)             # coping
line((0, F + 3000), (7200, F + 3000)); line((13000, F + 3000), (18000, F + 3000))   # ring beam line
# feature stone-clad panel on the left wing + timber slats beside the door
rect(0, F, 700, TOP_W - 150); ex('hatch', points=[[350, F + 1500]], pattern='AR-B816', scale=1) if False else ex('hatch', points=[[350, F + 1500]], pattern='ANSI32', scale=60)
# porch canopy + columns
rect(7000, F + 3000, 13200, F + 3350)
for cx in (7350, 12850): rect(cx - 150, F, cx + 150, F + 3000)
for i in range(3): line((9000 - i * 150, F - (i + 1) * 150), (10800 + i * 150, F - (i + 1) * 150))
# windows (x1, x2, sill above floor, head above floor)
def win(x1, x2, sill, head=2400, panes=2):
    rect(x1, F + sill, x2, F + head); rect(x1 + 50, F + sill + 50, x2 - 50, F + head - 50)
    for k in range(1, panes): line((x1 + (x2 - x1) * k / panes, F + sill + 50), (x1 + (x2 - x1) * k / panes, F + head - 50))
    line((x1, F + sill + 400 if sill < 500 else F + sill), (x2, F + sill + 400 if sill < 500 else F + sill))
    rect(x1 - 80, F + sill - 60, x2 + 80, F + sill)    # sill
for x1, x2, s, h, n in [(1000, 2600, 900, 2400, 2), (4600, 6200, 900, 2400, 2), (7700, 8900, 900, 2400, 2),
                        (10900, 12600, 300, 2400, 3), (14700, 16500, 900, 2400, 3)]:
    if n: win(x1, x2, s, h, n)
win(9300 + 0, 10500, 0, 2700, 2)     # main door: glazed double timber door 1.2 x 2.7 m
text(9900, F + 2850, '', 100)
# clerestory strip on centre block
rect(7800, F + 3600, 12400, F + 4350)
for x in range(8720, 12400, 920): line((x, F + 3600), (x, F + 4350))
layer('A-LAND')
for (x, r) in [(-1800, 900), (20600, 900)]:
    circle((x, G + 1800), r); line((x, G), (x, G + 900))
layer('A-TEXT')
NOTES = [
    (-2500, TOP_W + 1100, 'CONCEALED ROOF: alu-zinc IT5 sheets (28g) behind parapet, box gutters'),
    (10100, TOP_C + 450, 'FEATURE PARAPET  (painted white)'),
    (3600, F + 3300, ''),
    (15000, G - 900, 'ALUMINIUM WINDOWS, grey frame, tinted glass + burglar-proof'),
    (10100, F - 750, 'PORCH STEPS'),
    (350, G - 500, 'STONE CLADDING'),
]
for x, y, s in NOTES:
    s and text(x, y, s, 170, j='ML' if x < 0 else 'MC')
layer('A-DIMS')
dim((18000, G), (18000, F), (19000, G + 225)); dim((18000, F), (18000, F + 3000), (19000, F + 1500))
dim((18000, F + 3000), (18000, TOP_W), (19000, F + 3450)); dim((7200, F), (7200, TOP_C), (6400, F + 2300)) if False else dim((13000, F + 3000), (13000, TOP_C), (13600, TOP_W + 300))
layer('A-TITLE')
text(9000, G - 1700, 'FRONT (SOUTH) ELEVATION   1:100', 450)
text(9000, G - 2300, 'Walls: 200 mm sand-cement blocks, plastered & painted (white / warm grey); levels in mm', 220)

exec(open('/Users/noel/Documents/CADCraft/house/elevations_extra.py').read())

# ---------------------------------------------------------------- schedule + cost estimate ----------------
layer('A-TEXT')
mtext(28000, -24000, r"""\LACCOMMODATION SCHEDULE\l
\P4 bedrooms (master en-suite + walk-in robe, guest bedroom en-suite)
\P3 toilets/bathrooms + guest WC
\PLiving room, dining (8 seats), kitchen with island, pantry, laundry
\PEntrance porch, back veranda, carport for 2 cars, guard house
\PFloor area: 216 m2 built-up + 28 m2 covered outdoor
""", 260, w=12000)
mtext(41000, -24000, r"""\LBUDGET ESTIMATE (Tanzania, 2026, TSh)\l
\P1. Foundations, slab & plinth ........ 38 M
\P2. Walls, columns, ring beam ......... 42 M
\P3. Roof (timber/steel + alu-zinc, parapet) .. 35 M
\P4. Windows, doors, burglar-proof ...... 30 M
\P5. Plaster, ceiling (gypsum), paint .. 25 M
\P6. Floor & wall tiles ................ 22 M
\P7. Plumbing, sanitary, septic & tanks  24 M
\P8. Electrical, lights, solar backup .. 18 M
\P9. Kitchen & wardrobes (joinery) ..... 16 M
\P10. Fence, gate, paving, carport ..... 20 M
\P11. Labour/fundi supervision, permits . 10 M
\P\LTOTAL  ~ 280 M TSh\l  (range 250 - 300 M; excludes land)
""", 260, w=13000)
m.text('execute', command='zoom', params={'mode': 'extents'})
print('done')
