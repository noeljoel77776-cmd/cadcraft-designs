# ---------------------------------------------------------------- REAR, SIDE ELEVATIONS + SECTION ------------
def elevation(ox, G, length, profile, openings, title, sub, stone=None, canopies=(), behind=()):
    """Generic facade: u runs left->right from ox. profile: [(u1, u2, top above FFL)], openings:
    [(u1, u2, sill, head, kind)], canopies: [(u1, u2)] porch slabs + columns, behind: [(u1, u2, h0, h1)] masses seen beyond."""
    F = G + 450
    layer('A-ELEV')
    pl([(ox - 3000, G), (ox + length + 3000, G)], width=60)
    rect(ox, G, ox + length, F); ex('hatch', points=[[ox + 150, G + 200]], pattern='ANSI31', scale=100)
    for u1, u2, h0, h1 in behind:
        rect(ox + u1, F + h0, ox + u2, F + h1)
    for u1, u2, top in profile:
        rect(ox + u1, F, ox + u2, F + top); rect(ox + u1 - 50, F + top - 150, ox + u2 + 50, F + top)
    line((ox, F + 3000), (ox + length, F + 3000))
    if stone:
        rect(ox + stone[0], F, ox + stone[1], F + 3750); ex('hatch', points=[[ox + (stone[0] + stone[1]) / 2, F + 1500]], pattern='ANSI32', scale=60)
    for u1, u2 in canopies:
        rect(ox + u1 - 200, F + 3000, ox + u2 + 200, F + 3350)
        for cu in (u1 + 150, u2 - 150): rect(ox + cu - 150, F, ox + cu + 150, F + 3000)
    for u1, u2, s, h, k in openings:
        a, b = ox + u1, ox + u2
        rect(a, F + s, b, F + h)
        if k == 'win':
            rect(a + 50, F + s + 50, b - 50, F + h - 50)
            n = max(1, round((u2 - u1) / 600))
            for i in range(1, n): line((a + (b - a) * i / n, F + s + 50), (a + (b - a) * i / n, F + h - 50))
            if s > 100: rect(a - 80, F + s - 60, b + 80, F + s)
        elif k == 'slide':
            for i in range(1, 4): line((a + (b - a) * i / 4, F + s), (a + (b - a) * i / 4, F + h))
            text((a + b) / 2, F + h + 200, 'SLIDING GLASS DOOR', 140)
        elif k == 'door':
            rect(a + 60, F + 60, b - 60, F + h - 60); line(((a + b) / 2, F), ((a + b) / 2, F + h))
    layer('A-TITLE')
    text(ox + length / 2, G - 1700, title, 400); text(ox + length / 2, G - 2250, sub, 200)
    layer('A-DIMS')
    dim((ox + length, G), (ox + length, F), (ox + length + 1000, G + 225))
    dim((ox + length, F), (ox + length, F + 3000), (ox + length + 1000, F + 1500))
    top = max(t for _, _, t in profile)
    dim((ox + length, F + 3000), (ox + length, F + top), (ox + length + 1000, F + 3000 + (top - 3000) / 2))

def mirror_ops(ops, L): return [(L - b, L - a, s, h, k) for a, b, s, h, k in ops]

# rear (north) elevation: looking south, so plan x = 18 m is on the left
REAR = [(900, 1700, 1500, 2400, 'win'), (3600, 5600, 900, 2400, 'win'), (8600, 11600, 0, 2400, 'slide'),
        (13800, 14600, 1200, 2400, 'win'), (15400, 16300, 0, 2100, 'door'), (7800, 12400, 3600, 4350, 'win')]
elevation(0, -36000, 18000, [(0, 5000, 3900), (5000, 10800, 4650), (10800, 18000, 3900)], mirror_ops(REAR, 18000),
          'REAR (NORTH) ELEVATION   1:100', 'Back veranda with 3.0 m sliding door to the dining room', canopies=[(5000, 10800)])
# west elevation: looking east, plan y = 12 m on the left
WEST = [(1600, 2800, 900, 2400, 'win'), (7000, 7800, 1500, 2400, 'win'), (10200, 11000, 1500, 2400, 'win')]
elevation(28000, -44000, 12000, [(0, 12000, 3900)], mirror_ops(WEST, 12000),
          'WEST SIDE ELEVATION   1:100', 'Bedroom 2, bathroom and en-suite windows', stone=(7200, 12000),
          canopies=[(-2400, 0), (12000, 14400)], behind=[(0, 12000, 3900, 4650)])
# east elevation: looking west, plan y = 0 on the left
EAST = [(1400, 3000, 900, 2400, 'win'), (5000, 5800, 1500, 2400, 'win'), (7400, 9400, 1100, 2400, 'win')]
elevation(46000, -44000, 12000, [(0, 12000, 3900)], EAST,
          'EAST SIDE ELEVATION   1:100', 'Guest bedroom, guest shower and kitchen windows',
          canopies=[(-2400, 0), (12000, 14400)], behind=[(0, 12000, 3900, 4650)])

# ---- SECTION A-A through living + dining (cut at plan x = 10.0 m, looking west); u = plan y + 2400 offset
SG = -50000; SF = SG + 450; ox = 2400   # u = 0 at the front of the porch
layer('A-ELEV')
pl([(-1500, SG), (19500, SG)], width=60)
for y1, y2 in ((-2400, 0), (12000, 14400)):              # porch + veranda slabs
    rect(ox + y1, SG, ox + y2, SF)
rect(ox, SF - 150, ox + 12000, SF); ex('hatch', points=[[ox + 6000, SF - 75]], pattern='SOLID')   # 150 slab
rect(ox, SG - 300, ox + 12000, SF - 150); ex('hatch', points=[[ox + 6000, SG - 100]], pattern='ANSI37', scale=300)  # hardcore fill
for y in (0, 12000):                                     # cut external walls + strip footings
    rect(ox + y - 300, SG - 1150, ox + y + 300, SG - 900); ex('hatch', points=[[ox + y, SG - 1025]], pattern='SOLID')
    rect(ox + y - 100, SG - 900, ox + y + 100, SF)
    ex('hatch', points=[[ox + y, SG - 500]], pattern='ANSI31', scale=60)
# front wall cut: door 0..2700, wall 2700..3000, ring beam 3000..3250, clerestory 3600..4350, parapet to 4650
for y in (0, 12000):
    head = 2700 if y == 0 else 2400
    rect(ox + y - 100, SF + head, ox + y + 100, SF + 3600); ex('hatch', points=[[ox + y, SF + 3300]], pattern='SOLID')
    rect(ox + y - 100, SF + 3600, ox + y + 100, SF + 4350)                     # clerestory glass (cut)
    line((ox + y, SF + 3600), (ox + y, SF + 4350))
    rect(ox + y - 100, SF + 4350, ox + y + 100, SF + 4650); ex('hatch', points=[[ox + y, SF + 4500]], pattern='SOLID')
    rect(ox + y - 130, SF + 4650, ox + y + 130, SF + 4710)
    rect(ox + y - 100, SF, ox + y + 100, SF + head)                              # door / slider opening (glass)
    line((ox + y, SF), (ox + y, SF + head))
# canopies at 3000
rect(ox - 2600, SF + 3000, ox, SF + 3350); ex('hatch', points=[[ox - 1300, SF + 3175]], pattern='SOLID')
rect(ox + 12000, SF + 3000, ox + 14600, SF + 3350); ex('hatch', points=[[ox + 13300, SF + 3175]], pattern='SOLID')
for u in (ox - 2250, ox + 14250): rect(u - 150, SF, u + 150, SF + 3000)
# raised gypsum ceiling + roof sheets on purlins
line((ox + 100, SF + 4400), (ox + 11900, SF + 4400)); line((ox + 100, SF + 4450), (ox + 11900, SF + 4450))
pl([(ox + 150, SF + 4520), (ox + 11850, SF + 4600)], width=40)
for u in range(ox + 900, ox + 11900, 1500): rect(u - 50, SF + 4450, u + 50, SF + 4540)
# wall beyond (plan x = 7.2 m, seen from the cut): corridor opening + lower ceiling of the bedroom wing
layer('A-PORCH')
rect(ox + 4800, SF, ox + 6000, SF + 2400)
line((ox, SF + 3000), (ox + 12000, SF + 3000))
# furniture silhouettes: sofa, dining table
layer('A-FURN')
rect(ox + 1600, SF, ox + 2450, SF + 800); rect(ox + 7800, SF + 720, ox + 8900, SF + 760); rect(ox + 7950, SF, ox + 8750, SF + 720)
layer('A-TEXT')
for u, z, s in [(6000, 4800, 'ALU-ZINC IT5 ROOF SHEETS ON PURLINS, FALL TO BOX GUTTER'),
                (6000, 4150, 'GYPSUM CEILING  +4.400 (living room raised)'), (3000, 3800, 'CLERESTORY'),
                (3000, 1700, 'LIVING ROOM'), (9500, 1700, 'DINING'), (-1200, 1500, 'PORCH'), (13200, 1500, 'VERANDA'),
                (6000, -2000, '150 mm CONCRETE SLAB ON DPM + HARDCORE'), (6000, -2400, 'STRIP FOOTINGS 600 x 250 at -0.900 below ground'),
                (5400, 2650, 'CORRIDOR (beyond)')]:
    text(ox + u, SF + z if z > -1000 else SG + z + 450, s, 150)
layer('A-DIMS')
for z0, z1 in ((0, 3000), (3000, 4400), (4400, 4650)):
    dim((ox + 12000, SF + z0), (ox + 12000, SF + z1), (ox + 16000, SF + (z0 + z1) / 2))
dim((ox + 12000, SG), (ox + 12000, SF), (ox + 16000, SG + 225))
dim((ox, SG - 1150), (ox + 12000, SG - 1150), (ox + 6000, SG - 2900))
layer('A-TITLE')
text(ox + 6000, SG - 4000, 'SECTION A-A  (through living + dining)   1:100', 400)

# section marker on the plan at x = 10.0 m
layer('A-TITLE')
for y, j in ((-3600, 'TC'), (15600, 'BC')):
    pl([(10000, y), (10000, y + (600 if y < 0 else -600))], width=40); text(10000 + 400, y, 'A', 300, j='ML')
