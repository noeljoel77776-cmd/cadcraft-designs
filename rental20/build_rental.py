"""20 self-contained master rooms for rent, each with a small kitchen (Tanzania), drawn in CADCraft.
Units: millimetres. Single-storey block 36 x 15 m: 2 rows of 10 units off a 1.8 m central corridor.
Row A (south, y 0..6600) and row B (north, y 8400..15000) are mirror images about the corridor."""
import math
from mcp import MCP

m = MCP()
def ex(cmd, **p):
    return m.text('execute', command=cmd, params=p)

m.text('new_drawing', metric=True)
LAYERS = {
    'A-WALL': 'white', 'A-DOOR': 'yellow', 'A-GLAZ': 'cyan', 'A-FURN': '8', 'A-FIXT': '9',
    'A-TEXT': 'white', 'A-DIMS': 'green', 'A-ELEV': 'white', 'A-ROOF': '33',
    'A-SITE': 'white', 'A-LAND': '94', 'A-TITLE': 'white', 'A-CORR': '252',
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
def hatch(pt, pat='SOLID', scale=None):
    p = dict(points=[list(pt)], pattern=pat)
    if scale: p['scale'] = scale
    return ex('hatch', **p)

# ---------------------------------------------------------------- grid
N = 10                    # units per row
UW, UD = 3600, 6600       # unit width (party-wall centres) and depth
CW = 1800                 # corridor width
L = N * UW                # 36 000
YA, YB = UD, UD + CW      # corridor walls (6600, 8400)
D = 2 * UD + CW           # 15 000
EXT, INT = 200, 150
KX, BV = 2100, 2400       # kitchen/bath split (u) and front-zone depth (v)

# unit-local (u along the row, v from corridor wall outwards) -> world
def T(row, k, u, v):
    x = k * UW + u
    return (x, YA - v) if row == 'A' else (x, YB + v)
def V(row, d):            # unit-local direction -> world
    return (d[0], -d[1]) if row == 'A' else (d[0], d[1])

# ---------------------------------------------------------------- walls (orientation, fixed coord, start, end, thickness, openings)
WIN_U = (1000, 2600)                        # bedroom window in the outer wall
ENT_U, KWIN_U, BVENT_U = (300, 1100), (1250, 1850), (2650, 3250)
def per_unit(span): return [(k * UW + span[0], k * UW + span[1]) for k in range(N)]
WALLS = [
    ('H', 0, 0, L, EXT, per_unit(WIN_U)),
    ('H', D, 0, L, EXT, per_unit(WIN_U)),
    ('H', YA, 0, L, EXT, per_unit(ENT_U) + per_unit(KWIN_U) + per_unit(BVENT_U)),
    ('H', YB, 0, L, EXT, per_unit(ENT_U) + per_unit(KWIN_U) + per_unit(BVENT_U)),
    ('V', 0, 0, D, EXT, [(1500, 2700), (YA, YB), (D - 2700, D - 1500)]),
    ('V', L, 0, D, EXT, [(1500, 2700), (YA, YB), (D - 2700, D - 1500)]),
]
for k in range(1, N):                                    # party walls
    WALLS += [('V', k * UW, 0, YA, INT, []), ('V', k * UW, YB, D, INT, [])]
for k in range(N):                                       # kitchen/bedroom partition + bath wall
    x0 = k * UW
    WALLS += [('H', YA - BV, x0, x0 + UW, INT, [(x0 + 1200, x0 + 2000)]),
              ('H', YB + BV, x0, x0 + UW, INT, [(x0 + 1200, x0 + 2000)]),
              ('V', x0 + KX, YA - BV, YA, INT, [(YA - 1000, YA - 300)]),
              ('V', x0 + KX, YB, YB + BV, INT, [(YB + 300, YB + 1000)])]
layer('A-WALL')
for o, c, s, e, t, ops in WALLS:
    cuts = [(s - EXT / 2, None)] + [x for op in sorted(ops) for x in ((op[0], 'o'), (op[1], 'o'))] + [(e + EXT / 2, None)]
    for i in range(0, len(cuts), 2):
        a, b = cuts[i][0], cuts[i + 1][0]
        if b - a < 1: continue
        pl([(a, c), (b, c)] if o == 'H' else [(c, a), (c, b)], width=t)

# ---------------------------------------------------------------- doors
def door(hinge, w, along, swing):
    hx, hy = hinge
    line(hinge, (hx + swing[0] * w, hy + swing[1] * w))
    a0 = math.degrees(math.atan2(along[1], along[0])); a1 = math.degrees(math.atan2(swing[1], swing[0]))
    if (a1 - a0) % 360 > 180: a0, a1 = a1, a0
    arc(hinge, w, a0 % 360, a1 % 360)
X, Y, nX, nY = (1, 0), (0, 1), (-1, 0), (0, -1)
layer('A-DOOR')
for row in 'AB':
    for k in range(N):
        door(T(row, k, ENT_U[1], 0), 800, V(row, nX), V(row, Y))        # entrance (steel security door)
        door(T(row, k, 2000, BV), 800, V(row, nX), V(row, Y))           # kitchen -> bedroom
        door(T(row, k, KX, 1000), 700, V(row, nY), V(row, X))          # bathroom
# corridor gates (double steel grille gates, open outwards)
for x, s in ((0, nX), (L, X)):
    door((x, YA), 900, Y, s); door((x, YB), 900, nY, s)

# ---------------------------------------------------------------- windows
layer('A-GLAZ')
for o, c, s, e, t, ops in WALLS:
    if t != EXT: continue
    for a, b in ops:
        if o == 'V' and (a, b) == (YA, YB): continue
        if o == 'H' and c in (YA, YB) and (a - ENT_U[0]) % UW == 0: continue    # entrance door
        for d in (-t / 2, 0, t / 2):
            line((a, c + d), (b, c + d)) if o == 'H' else line((c + d, a), (c + d, b))
        if o == 'H': line((a, c - t / 2), (a, c + t / 2)); line((b, c - t / 2), (b, c + t / 2))
        else: line((c - t / 2, a), (c + t / 2, a)); line((c - t / 2, b), (c + t / 2, b))

# ---------------------------------------------------------------- furniture & fixtures (per unit)
def R(row, k, u1, v1, u2, v2):
    (x1, y1), (x2, y2) = T(row, k, u1, v1), T(row, k, u2, v2)
    return rect(min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))
for row in 'AB':
    for k in range(N):
        layer('A-FURN')
        R(row, k, 1600, 3850, 3500, 5350)                   # 5' x 6' bed, headboard on party wall
        R(row, k, 3050, 3950, 3450, 4550); R(row, k, 3050, 4650, 3450, 5250)   # pillows
        R(row, k, 3050, 3300, 3500, 3750)                   # bedside table
        R(row, k, 100, 3200, 700, 5000)                     # wardrobe
        line(T(row, k, 100, 3200), T(row, k, 700, 5000))
        R(row, k, 1100, 6000, 2500, 6500)                   # desk under the window
        R(row, k, 1550, 5450, 2050, 5900)                   # chair
        layer('A-FIXT')
        R(row, k, 100, 1000, 700, 2300)                     # worktop along the party wall
        circle(T(row, k, 400, 1950), 180)                   # sink
        R(row, k, 150, 1100, 650, 1600)                     # 2-burner gas cooker
        R(row, k, 1250, 100, 2000, 750)                     # small fridge
        R(row, k, 2700, 1500, 3500, 2300)                   # shower tray 800x800
        line(T(row, k, 2700, 1500), T(row, k, 3500, 2300)); line(T(row, k, 2700, 2300), T(row, k, 3500, 1500))
        R(row, k, 3300, 350, 3500, 850)                     # WC cistern
        circle(T(row, k, 3050, 600), 200)                   # WC bowl
        circle(T(row, k, 2450, 1500), 170)                  # wash basin
        layer('A-TEXT')
        cx, cy = T(row, k, 1800, 4500)
        text(cx - 450, cy + 250, f'{row}{k + 1}', 320)
        text(cx - 450, cy - 250, 'BEDROOM', 160)
        text(cx - 450, cy - 500, '3.6 x 4.2', 130)
        x, y = T(row, k, 1050, 750); text(x, y, 'KITCHEN', 120)
        x, y = T(row, k, 2850, 1050); text(x, y, 'SH/WC', 110)

# ---------------------------------------------------------------- corridor
layer('A-CORR')
for x in range(1800, L, 3600):                              # roof-light / bulb positions
    circle((x, (YA + YB) / 2), 150)
layer('A-TEXT')
text(L / 2, (YA + YB) / 2, 'CORRIDOR  1.8 m  (tiled, roof-lights, lockable gates both ends)', 220)
text(-1500, (YA + YB) / 2, 'GATE', 200, j='MR'); text(L + 1500, (YA + YB) / 2, 'GATE', 200, j='ML')

# ---------------------------------------------------------------- dimensions
layer('A-DIMS')
dim((0, 0), (L, 0), (L / 2, -1600))
dim((0, 0), (UW, 0), (UW / 2, -900)); dim((UW, 0), (2 * UW, 0), (1.5 * UW, -900))
dim((L, 0), (L, D), (L + 4600, D / 2))
dim((L, 0), (L, YA), (L + 3600, YA / 2)); dim((L, YA), (L, YB), (L + 3600, (YA + YB) / 2)); dim((L, YB), (L, D), (L + 3600, (YB + D) / 2))
dim((0, YA), (0, YA - BV), (-3200, YA - BV / 2)); dim((0, YA - BV), (0, 0), (-3200, (YA - BV) / 2))

# ---------------------------------------------------------------- site: plot, parking, water, septic, fence
layer('A-SITE')
PX0, PY0, PX1, PY1 = -7000, -10000, 43000, 24000           # plot 50 x 34 m
rect(PX0, PY0, PX1, PY1)
for x in range(PX0, PX1, 3000):                            # fence posts
    rect(x - 100, PY0 - 100, x + 100, PY0 + 100); rect(x - 100, PY1 - 100, x + 100, PY1 + 100)
rect(14000, PY0 - 150, 22000, PY0 + 150); text(18000, PY0 - 600, 'MAIN GATE  8 m', 220)
rect(-5800, PY0 + 1000, -3200, PY0 + 3600); text(-4500, PY0 + 2300, 'GUARD', 180)
for i in range(6):                                          # parking bays 2.5 x 5
    rect(2000 + i * 2500, PY0 + 1200, 4500 + i * 2500, PY0 + 6200)
text(9500, PY0 + 3700, 'PARKING  6 bays', 260)
pl([(-7000, YA), (-2400, YA)]); pl([(-7000, YB), (-2400, YB)])   # path to west gate
pl([(L + 2400, YA), (43000, YA)]); pl([(L + 2400, YB), (43000, YB)])
rect(-2400, YA - 300, 0, YB + 300); rect(L, YA - 300, L + 2400, YB + 300)   # entrance landings
for x in (-2400, L + 2400):
    for i in range(1, 3): line((x + (-300 if x < 0 else 300) * i, YA - 300), (x + (-300 if x < 0 else 300) * i, YB + 300))
circle((-4200, 19500), 1300); circle((-4200, 19500), 1100); text(-4200, 19500, 'TANK', 200)
text(-4200, 17800, '10 000 L on 4 m stand', 170)
rect(14000, 18000, 22000, 21000); text(18000, 19500, 'SEPTIC TANK  (2-chamber)', 220)
circle((26500, 19500), 1500); text(26500, 19500, 'SOAK PIT', 200)
rect(36500, 18000, 41500, 22500); text(39000, 20250, 'DRYING YARD', 220)
layer('A-LAND')
for (x, y) in [(-4500, -1500), (40500, -1500), (40500, 13000), (-4500, 13000), (31000, -6500), (34500, -6500)]:
    circle((x, y), 1200)
layer('A-TITLE')
nx, ny = PX1 - 2500, PY0 + 4000
circle((nx, ny), 1000); pl([(nx, ny + 900), (nx - 450, ny - 650), (nx, ny - 330), (nx + 450, ny - 650)], closed=True)
hatch((nx - 100, ny - 200)); text(nx, ny + 1300, 'N', 450, j='BC')
text(18000, PY1 + 2000, 'GROUND FLOOR & SITE PLAN   1:100   -   20 MASTER ROOMS WITH KITCHENETTE', 650)
text(18000, PY1 + 1100, 'Block 36.2 x 15.2 m (550 m2)  |  Plot 50 x 34 m (1 700 m2)  |  Row A = A1-A10 (south), Row B = B1-B10 (north)', 300)

# ---------------------------------------------------------------- ELEVATIONS (modern: parapet, box frames, cladding)
F_H, WALL_H, PAR = 450, 3000, 1000            # plinth, floor-to-ring-beam, parapet above ring beam
ROOF_PITCH = math.radians(5)                  # concealed low-pitch roof behind the parapet
for n, c in (('A-CLAD', '8'), ('A-TIMB', '33'), ('A-FRAME', '254')):
    ex('layer.new', name=n, color=c)

def win(x1, x2, F, sill, head, panes=2):
    """Aluminium window (grey frame, tinted glass) set in a projecting concrete box frame."""
    layer('A-FRAME'); rect(x1 - 150, F + sill - 150, x2 + 150, F + head + 150)
    layer('A-GLAZ')
    rect(x1, F + sill, x2, F + head); rect(x1 + 50, F + sill + 50, x2 - 50, F + head - 50)
    for k in range(1, panes): line((x1 + (x2 - x1) * k / panes, F + sill + 50), (x1 + (x2 - x1) * k / panes, F + head - 50))
    line((x1 + 50, F + sill + 450), (x2 - 50, F + sill + 450))     # fixed bottom light / transom

def body(x0, G, length):
    F = G + F_H; E = F + WALL_H; P = E + PAR
    layer('A-ELEV')
    pl([(x0 - 3500, G), (x0 + length + 3500, G)], width=60)
    rect(x0, G, x0 + length, F)                                      # dark plinth band
    layer('A-CLAD'); hatch((x0 + 300, G + 200), 'SOLID')
    layer('A-ELEV')
    rect(x0, F, x0 + length, P)                                      # rendered wall + parapet
    rect(x0 - 60, P - 150, x0 + length + 60, P)                      # flat coping
    line((x0, E), (x0 + length, E))                                  # shadow-gap groove at ring beam
    line((x0, E + 60), (x0 + length, E + 60))
    return F, E, P

def clad_panel(x1, x2, F, P, kind):
    if kind == 'stone':
        layer('A-CLAD'); rect(x1, F, x2, P - 150); hatch(((x1 + x2) / 2, F + 1500), 'ANSI32', 60)
    else:                                                            # vertical timber-look slats
        layer('A-TIMB'); rect(x1, F, x2, P - 150)
        for x in range(int(x1) + 100, int(x2), 100): line((x, F + 50), (x, P - 200))

def long_elev(x0, G, title, mirror):
    F, E, P = body(x0, G, L)
    for k in range(N):
        a, b = k * UW + WIN_U[0], k * UW + WIN_U[1]
        if mirror: a, b = L - b, L - a
        win(x0 + a, x0 + b, F, 750, 2250, 2)
    for k in range(0, N + 1, 2):                                     # stone fins on every 2nd party wall
        xc = k * UW
        x1, x2 = max(0, xc - 300), min(L, xc + 300)
        clad_panel(x0 + x1, x0 + x2, F, P, 'stone')
    if mirror: clad_panel(x0 + L / 2 - 300, x0 + L / 2 + 300, F, P, 'timber')
    else:                                                            # building name on the front parapet
        layer('A-TEXT'); text(x0 + L / 2, P - 550, 'M A S T E R   R O O M S', 380)
    for x in (-3500, L + 1500):
        layer('A-LAND'); circle((x0 + x + 1000, G + 1800), 1100); line((x0 + x + 1000, G), (x0 + x + 1000, G + 700))
    layer('A-DIMS')
    dim((x0 + L, G), (x0 + L, F), (x0 + L + 1200, G + 200)); dim((x0 + L, F), (x0 + L, E), (x0 + L + 1200, F + 1500))
    dim((x0 + L, E), (x0 + L, P), (x0 + L + 1200, E + PAR / 2))
    layer('A-TITLE'); text(x0 + L / 2, G - 1500, title, 500)

def short_elev(x0, G, title, flip):
    F, E, P = body(x0, G, D)
    def y(v): return D - v if flip else v
    for a, b in [(1500, 2700), (D - 2700, D - 1500)]:
        a, b = sorted((y(a), y(b))); win(x0 + a, x0 + b, F, 750, 2250, 1)
    g0, g1 = sorted((y(YA), y(YB)))
    # projecting entrance portal: box frame rising above the parapet with the building name
    layer('A-FRAME')
    rect(x0 + g0 - 900, F, x0 + g1 + 900, P + 1000); rect(x0 + g0 - 600, F, x0 + g1 + 600, P + 700)
    layer('A-ELEV')
    rect(x0 + g0, F, x0 + g1, F + 2700)                              # full-height steel gate
    line((x0 + (g0 + g1) / 2, F), (x0 + (g0 + g1) / 2, F + 2700))
    for gx in range(int(g0) + 120, int(g1), 120): line((x0 + gx, F + 100), (x0 + gx, F + 2600))
    clad_panel(x0 + g0 - 600, x0 + g0, F, F + 2850, 'timber'); clad_panel(x0 + g1, x0 + g1 + 600, F, F + 2850, 'timber')
    for i in range(3): line((x0 + g0 - 900 - i * 250, F - (i + 1) * 150), (x0 + g1 + 900 + i * 250, F - (i + 1) * 150))
    layer('A-TEXT'); text(x0 + (g0 + g1) / 2, P + 350, 'MASTER ROOMS', 260)
    for xs in (0, D - 600): clad_panel(x0 + xs, x0 + xs + 600, F, P, 'stone')      # stone corners
    for x in (-3000, D + 1000):
        layer('A-LAND'); circle((x0 + x + 1000, G + 1800), 1100); line((x0 + x + 1000, G), (x0 + x + 1000, G + 700))
    layer('A-TITLE'); text(x0 + D / 2, G - 1500, title, 500)

GS, GN, GEW = -24000, -38000, -52000
long_elev(0, GS, 'SOUTH ELEVATION (front, row A)   1:100', False)
long_elev(0, GN, 'NORTH ELEVATION (back, row B)   1:100', True)
short_elev(0, GEW, 'WEST ELEVATION (entrance)   1:100', True)
short_elev(22000, GEW, 'EAST ELEVATION (entrance)   1:100', False)
layer('A-TEXT')
text(-3400, GS + F_H + WALL_H + PAR + 900, 'MODERN FLAT LOOK: concealed alu-zinc roof (5 deg) behind 1.0 m parapet, box gutters + downpipes inside the parapet', 220, j='ML')
text(-3400, GS - 2400, 'Finish: white/warm-grey render, charcoal plinth, stone-cladding fins, timber-look slats, grey aluminium windows 1.6 x 1.5 m in concrete box frames', 220, j='ML')

# ---------------------------------------------------------------- SECTION A-A (across the block through one unit)
SX, G = 44000, GEW
F = G + F_H; E = F + WALL_H; P = E + PAR
RISE = D / 2 * math.tan(ROOF_PITCH)
layer('A-ELEV')
pl([(SX - 3500, G), (SX + D + 3500, G)], width=60)
pl([(SX, F), (SX + D, F)], width=150)                       # floor slab
for yv, t, top in [(0, EXT, P), (YA - BV, INT, E), (YA, EXT, E), (YB, EXT, E), (YB + BV, INT, E), (D, EXT, P)]:
    rect(SX + yv - t / 2, G, SX + yv + t / 2, top); hatch((SX + yv, G + 1500), 'ANSI31', 60)
layer('A-ROOF')
pl([(SX + 300, E + 250), (SX + D / 2, E + 250 + RISE), (SX + D - 300, E + 250)])   # concealed sheets
pl([(SX, E), (SX + D, E)])                                  # ring beam / truss tie
for f in (0.2, 0.35, 0.5, 0.65, 0.8):
    x = SX + D * f; line((x, E), (x, E + 250 + RISE * (1 - abs(2 * f - 1))))
rect(SX + 100, E + 50, SX + 400, E + 250); rect(SX + D - 400, E + 50, SX + D - 100, E + 250)   # box gutters
layer('A-ELEV')
pl([(SX, F + 2700), (SX + D, F + 2700)])                    # gypsum ceiling
layer('A-TEXT')
for yv, s in [((YA - BV) / 2, 'BEDROOM A'), (YA - BV / 2, 'KITCH.'), ((YA + YB) / 2, 'CORR.'),
              (YB + BV / 2, 'KITCH.'), ((YB + BV + D) / 2, 'BEDROOM B')]:
    text(SX + yv, F + 1300, s, 180)
text(SX + D / 2, F + 2450, 'gypsum ceiling @ 2.7 m', 150)
text(SX + D / 2, P + 500, 'parapet hides 5 deg roof + box gutters', 170)
layer('A-DIMS')
dim((SX + D, G), (SX + D, F), (SX + D + 1300, G + 200)); dim((SX + D, F), (SX + D, F + 2700), (SX + D + 1300, F + 1300))
dim((SX + D, E), (SX + D, P), (SX + D + 1300, E + PAR / 2))
layer('A-TITLE'); text(SX + D / 2, G - 1500, 'SECTION A-A   1:100', 500)

# ---------------------------------------------------------------- schedule + budget
layer('A-TEXT')
mtext(48000, 22000, r"""\LUNIT TYPE  (x 20)  -  "MASTER ROOM" SELF-CONTAINED\l
\PBedroom 3.6 x 4.2 m (5' x 6' bed, wardrobe, desk)
\PKitchenette 2.0 x 2.3 m: worktop, sink, 2-burner cooker, fridge space
\PShower + WC + basin 1.4 x 2.3 m
\POwn lockable steel entrance door off the corridor
\PSeparate LUKU (prepaid) electricity meter per room
\PUnit area ~ 23 m2 net / 27 m2 gross
\P
\PSHARED: 1.8 m gated corridor, 6 parking bays, 10 000 L tank,
\Pseptic tank + soak pit, drying yard, guard house, perimeter fence
""", 300, w=17000)
mtext(48000, 8000, r"""\LBUDGET ESTIMATE  (Tanzania 2026, TSh, standard finish)\l
\P1. Foundations, slab & plinth ............ 62 M
\P2. Walls, columns, ring beam .............. 70 M
\P3. Concealed roof + parapet + box gutters 62 M
\P4. Steel doors, alu windows, box frames .. 55 M
\P5. Render, gypsum, paint, stone cladding .. 46 M
\P6. Floor & wall tiles (wet areas) .......... 30 M
\P7. Plumbing, 20 bathrooms, septic, tank ... 45 M
\P8. Electrical + 20 LUKU sub-meters ........ 28 M
\P9. Kitchen worktops & sinks (x20) ......... 12 M
\P10. Fence, gate, parking, guard house ..... 30 M
\P11. Labour supervision, permits, design .. 22 M
\P\LTOTAL  ~ 462 M TSh\l  (range 420 - 500 M; excludes land)
\P
\PRENT  150 000 - 250 000 TSh / room / month
\P20 rooms x 200 000 = 4.0 M / month = 48 M / year
\PSimple payback ~ 9 - 10 years at full occupancy
""", 300, w=17000)
m.text('execute', command='zoom', params={'mode': 'extents'})
print('done')
