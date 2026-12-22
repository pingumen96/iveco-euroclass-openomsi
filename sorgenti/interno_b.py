# Driver's place of the EuroClass: run inside model.py after interno_a.py. Iveco dashboard of the period (same family as the MyWay), checked on the photo of Cotral 5729. The driver sits on the front platform (PL), one step below the saloon.
# ---------------------------------------------------------------- driver's seat
ds = M('sedile_aut'); DS = 'ec_sedile_aut.dds'; b = Mesh('b')
loft(b, [(-.02, 0, .225, .050, .0), (.05, .006, .250, .062, .020), (.20, .020, .262, .062, .040), (.38, .012, .256, .056, .040), (.52, .0, .228, .050, .024), (.62, -.002, .188, .046, .010), (.70, .006, .160, .046), (.82, .016, .150, .044), (.88, .016, .130, .034), (.905, .014, .085, .015), (.908, .014, .03, .004)], DS, 20, 3.0, lambda P: np.stack([P[..., 0] / .56 + .5, 1 - P[..., 2] / .95], -1))
loft(b, [(-.02, -.050, .215, .020), (.10, -.054, .242, .022), (.38, -.052, .246, .020), (.54, -.048, .214, .018), (.66, -.040, .165, .016), (.84, -.032, .138, .012), (.89, -.026, .09, .005)], NP, 14, 4)
ds.merge(b, mv(-.68, 4.275, 1.405) @ rot('x', 10)); P, Nn = rbox(-.68, 4.52, 1.335, .52, .50, .135, p=4.5, n=7, m=5); P[..., 2] += .020 * np.clip((P[..., 1] - 4.62) / .12, 0, 1) + .014 * (np.abs(P[..., 0] + .68) / .26) ** 4; ds.grid(P, DS, np.stack([(P[..., 0] + .68) / .56 + .5, (P[..., 1] - 4.27) / .95], -1), Nn)
ds.box((-.91, 4.30, 1.245), (-.45, 4.74, 1.275), NP)
for k in range(12): P, Nn = rbox(-.68, 4.52, 1.00 + .245 * (k + .5) / 12, .36 + (.05 if k % 2 else 0), .34 + (.05 if k % 2 else 0), .026, p=5, n=3, m=2); ds.grid(P, BLK, N=Nn)
ds.box((-.90, 4.28, PL), (-.46, 4.76, 1.00), NP, skip='-z'); ds.box((-.425, 4.36, 1.215), (-.405, 4.44, 1.36), NP); ds.box((-.428, 4.375, 1.36), (-.402, 4.425, 1.395), RO)
ds.tube([(-.93, 4.68, 1.235), (-.945, 4.76, 1.225)], [.009, .012], NP, 8); ds.tube([(-.43, 4.62, 1.225), (-.40, 4.70, 1.220)], [.009, .012], NP, 8)
ds.quad((-1.165, 4.22, 2.20), (-1.165, 4.27, 2.20), (-.935, 4.33, 1.30), (-.935, 4.28, 1.30), 'ec_cintura.dds', ((0, 0), (1, 0), (1, 8), (0, 8)), two=True); ds.box((-1.19, 4.20, 2.17), (-1.15, 4.29, 2.25), NP)
m = ctrl('bracciolo', 'Bracciolo', [('rot', 'bracciolo', 95)], (-.405, 4.31, 1.60), (1, 0, 0)); P, Nn = rbox(-.385, 4.455, 1.60, .055, .33, .055, p=4, n=5, m=3); m.grid(P, NP, N=Nn); ds.box((-.425, 4.27, 1.30), (-.408, 4.33, 1.62), NP)
# ---------------------------------------------------------------- dashboard: housing of the instruments
dash = M('cruscotto'); TOP = 'ec_plancia_top.dds'
def prism(m, prof, x0, x1, mat, caps=True, glass=0):
    """profile (y,z) swept x0->x1, from the driver's side over the top towards the windscreen; glass: pieces that stay behind the curved windscreen"""
    X_ = np.linspace(x0, x1, max(glass, 1) + 1); lim = (lambda x, y, z: min(y, float(S('F', x, z)[0][1]) - .055)) if glass else (lambda x, y, z: y); PP = [[(x, lim(x, y, z), z) for x in X_] for y, z in prof]; ll = np.r_[0, np.cumsum([hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(prof, prof[1:])])] * 2
    for k in range(len(prof) - 1):
        for i in range(len(X_) - 1): m.quad(PP[k][i], PP[k][i + 1], PP[k + 1][i + 1], PP[k + 1][i], mat, ((X_[i] * 2, ll[k]), (X_[i + 1] * 2, ll[k]), (X_[i + 1] * 2, ll[k + 1]), (X_[i] * 2, ll[k + 1])))
    for x in (x0, x1) if caps else ():
        pr = [(lim(x, y, z), z) for y, z in prof]; c = np.mean(pr, axis=0)
        for (ya, za), (yb, zb) in zip(pr, pr[1:] + pr[:1]): m.quad((x, *c), (x, yb, zb), (x, ya, za), (x, *c), mat, ((0, 0),) * 4, two=True)
IPW, IPH = .795, .2350; F_ip = Fr((-1.085, 5.290, 1.325), (1, 0, 0), (0, .110, .2075)); a_, b_ = F_ip.p(0, 0), F_ip.p(0, IPH)
prism(dash, [(5.47, PL), (5.45, 1.12), (5.36, 1.235), (5.275, 1.312), (a_[1], a_[2]), (b_[1], b_[2])], -1.14, -.285, DP)
prism(dash, [(b_[1], b_[2]), (b_[1] - .038, b_[2] + .038), (b_[1] - .016, b_[2] + .058), (5.50, 1.588), (5.68, 1.50), (5.82, 1.42), (5.90, 1.345)], -1.14, -.262, TOP, glass=10)
for x0, x1 in ((-1.14, -1.085), (-.290, -.262)): prism(dash, [(a_[1] - .012, a_[2] - .004), (b_[1] - .038, b_[2] + .038), (b_[1], b_[2]), (a_[1], a_[2])], x0, x1, DP)       # cheeks between panel and hood
M('strumenti').quad(*F_ip.q(0, 0, IPW, IPH, .004), 'ec_strumenti.dds')
# gauges in metres on the panel: centre u, v, radius of the dial
GAUGES = {'speed': (.2325, .092, .058), 'rpm': (.396, .090, .066), 'olio': (.529, .128, .031), 'aria': (.613, .128, .031), 'fuel': (.529, .046, .031), 'temp': (.613, .046, .031)}
for k, (u, v, r) in GAUGES.items():
    c = F_ip.p(u, v, .009); m = M('lancetta_' + k); L = r * .84; w = r * .035; U_, V_ = F_ip.U, F_ip.V; m.quad(c - U_ * w - V_ * r * .20, c + U_ * w - V_ * r * .20, c + U_ * w * .35 + V_ * L, c - U_ * w * .35 + V_ * L, 'ec_lancetta.dds'); m.pv = c; m.axis = F_ip.n
    F_ip.lathe(M('strumenti'), [(0, r * .15), (.004, r * .13), (.005, 0)], u, v, BLK, 12, .0095); dash.tube([c - F_ip.n * .005 + r * 1.03 * (U_ * cos(a) + V_ * max(sin(a), -.80)) for a in np.linspace(0, 2 * pi, 33)], .0022, NP, 5, caps=False)
M('km_txt').quad(*F_ip.q(.2325 - .0325, .0145 - .0056, .2325 + .0155, .0145 + .0056, .0055), 'ec_testo.dds')
# warning lamps: four smoked blocks under the hood
LAMPS = ['fr_sx', 'abbagl', 'anabb', 'freno', 'stop', 'aria', 'porta1', 'porta2', 'fermata', 'acqua', 'riserva', 'fr_dx', 'posiz', 'nebbia', 'preris', 'olio', 'batteria', 'emerg', 'botole', 'freno_f', 'rallent', 'abs', 'cambio', 'retro']
LU = [(.155 + (k % 12 // 3) * .12625 + .0255 + (k % 12 % 3) * .0375, .2190 if k < 12 else .1925) for k in range(24)]
for (u, v), nme in zip(LU, LAMPS): M('spia_' + nme).quad(*F_ip.q(u - .0165, v - .0115, u + .0165, v + .0115, .006), 'ec_spie.dds', tile(list(SPIE).index(nme), 8, 4))
# ---------------------------------------------------------------- switches
def rocker(nm, F, u, v):
    """rocker switch 21 x 42 mm; modelled in the off position, on = 14 degrees further"""
    w, h, t = .0098, .0205, .0022; k = RN.index(nm); m = M('b_' + nm); c = F.p(u, v, .0035); T = tile(k, 16, 4); tm = (T[0][1] + T[2][1]) / 2; hE, hM = .0095, .0055
    a, b = (rotabout([F.p(u + s * w, v + y, z) for y, z in ((-h, 0), (-h, hE), (0, hM), (h, hE), (h, 0))], c, F.U, 7) for s in (-1, 1))
    m.quad(a[1], b[1], b[2], a[2], 'ec_bilanciere.dds', (T[0], T[1], (T[1][0], tm), (T[0][0], tm))); m.quad(a[2], b[2], b[3], a[3], 'ec_bilanciere.dds', ((T[0][0], tm), (T[1][0], tm), T[2], T[3]))
    m.quad(a[0], b[0], b[1], a[1], NP); m.quad(a[3], b[3], b[4], a[4], NP)
    for q in (a, b):
        for i, j, l in ((0, 1, 2), (0, 2, 4), (2, 3, 4)): m.quad(q[i], q[j], q[l], q[l], NP, ((0, 0),) * 4, two=True)
    w += .0008; h += .0008
    for q in ((u - w - t, v - h - t, u + w + t, v - h), (u - w - t, v + h, u + w + t, v + h + t), (u - w - t, v - h, u - w, v + h), (u + w, v - h, u + w + t, v + h)): F.box(dash, q[0], q[1], 0, q[2], q[3], .0050, NP)
    ctrl('b_' + nm, ROCK[nm][1], [('rot', 'pb_' + nm, -14)], c, F.U, led='kl_' + nm, atlas='ec_bilanciere')
def tondo(nm, F, u, v, r, t, ev, h=.010, dep=.004, var=None, collar=True, led=None):
    """round push button"""
    m = M('t_' + nm); a = np.linspace(0, 2 * pi, 21); T = tile(TONDI.index(t), 8, 4); uc, vc = (T[0][0] + T[1][0]) / 2, (T[0][1] + T[2][1]) / 2; C_ = [F.p(u + r * cos(x), v + r * sin(x), 0) for x in a]; E = [F.p(u + r * .94 * cos(x), v + r * .94 * sin(x), h) for x in a]
    m.grid(np.array([C_, E]).transpose(1, 0, 2), NP if t != 'fungo' else RO, np.zeros((21, 2, 2)), closed_u=True); m.add([F.p(u, v, h + .001)] + E[:-1], [F.n] * 21, [(uc, 1 - vc)] + [(uc + .0595 * cos(x), 1 - (vc + .119 * sin(x))) for x in a[:-1]], [(0, 1 + i, 1 + (i + 1) % 20) for i in range(20)], 'ec_tondi.dds')
    if collar: F.lathe(dash, [(0, r * 1.32), (.004, r * 1.28), (.004, r * 1.04)], u, v, NP, 20)
    ctrl('t_' + nm, ev, [('tra', var or 'pt_' + nm, -dep)], F.p(u, v, 0), F.n, led=led, atlas='ec_tondi')
for k, nm in enumerate(('batteria', 'posizione', 'fari', 'nebbia')): rocker(nm, F_ip, .0165 + .0245 * k, .2010)
rocker('luce_aut', F_ip, .122, .120)
for k, nm in enumerate(('specchi', 'provaspie', 'display')): rocker(nm, F_ip, .030 + .030 * k, .040)
for nm, u, v in (('rallent', .7090, .158), ('hazard', .7400, .158), ('gradini', .7090, .106), ('freno_ferm', .7400, .106)): rocker(nm, F_ip, u, v)
tondo('fungo', F_ip, .130, .201, .0185, 'fungo', 'Arresto_emergenza', .026, .009, 'ec_emergenza'); F_ip.box(dash, .672, .020, 0, .785, .070, .014, DP)
F_pb = Fr(F_ip.p(0, 0, .014), F_ip.U, F_ip.V); tondo('porta1', F_pb, .702, .045, .0165, 'porta1', 'bus_doorfront0', led='tasto_p1'); tondo('porta2', F_pb, .755, .045, .0165, 'porta2', 'bus_dooraft', led='tasto_p2')
def bocchetta(F, u0, v0, u1, v1, n=5):
    """air vent with real slats"""
    for q in ((u0, v0, u1, v0 + .005), (u0, v1 - .005, u1, v1), (u0, v0, u0 + .005, v1), (u1 - .005, v0, u1, v1)): F.box(dash, q[0], q[1], 0, q[2], q[3], .006, NP)
    for k in range(n): v = v0 + .005 + (v1 - v0 - .010) * (k + .5) / n; dash.quad(F.p(u0 + .005, v - .0045, .0055), F.p(u1 - .005, v - .0045, .0055), F.p(u1 - .005, v + .0030, .0005), F.p(u0 + .005, v + .0030, .0005), NP, two=True)
    um = (u0 + u1) / 2; F.box(dash, um - .0015, v0 + .005, 0, um + .0015, v1 - .005, .0045, NP)
bocchetta(F_ip, .010, .090, .098, .152)
# dimmer of the instruments and trip reset: little knobs left of the speedometer (the reset sits higher than on the real bus: under the dial the steering column hid it from every seat position)
for nm, u, v, ev, an in (('reostato', .122, .158, 'Luminosita_strumenti', ('rot', 'ec_reostato', -250)), ('azzera', .104, .172, 'Azzera_parziale', ('tra', 'pt_azzera', -.004))):
    m = M('k_' + nm); F_ip.lathe(m, [(0, .0078 if nm == 'reostato' else .0055), (.014, .0070 if nm == 'reostato' else .0048), (.015, 0)], u, v, NP, 14, .003); m.quad(*F_ip.q(u - .0008, v, u + .0008, v + .0045, .0186), 'ec_bianco_op.dds'); ctrl('k_' + nm, ev, [an], F_ip.p(u, v, 0), F_ip.n)
# microphone on its gooseneck
c = F_ip.p(.765, .212, 0); m = ctrl('microfono', 'Microfono', [('rot', 'pt_microfono', 4)], c, F_ip.U); m.tube(crom([c, c + [0, -.015, .05], c + [-.004, -.045, .12], c + [-.012, -.095, .165]], 9), .0045, NP, 6); m.tube([c + [-.012, -.093, .163], c + [-.013, -.103, .170], c + [-.016, -.122, .180], c + [-.018, -.136, .187]], [.008, .0145, .0145, .006], BLK, 10); dash.tube([c, c + F_ip.n * .012], .012, NP, 10)
# ---------------------------------------------------------------- centre console, turned towards the driver
th_ = radians(20); Uc = np.array([cos(th_), -sin(th_), 0]); Hc = np.array([sin(th_), cos(th_), 0]); F_c = Fr((-.262, 5.395, 1.285), Uc, Hc * .47 + np.array([0, 0, .883])); CW, CH = .60, .272
ar = np.linspace(0, pi / 2, 7); rd = .050; BORDO = [(0, 0)] + [(CW - rd + rd * sin(a), rd - rd * cos(a)) for a in ar] + [(CW - rd + rd * cos(a), CH - rd + rd * sin(a)) for a in ar] + [(0, CH)]; n_ = len(BORDO)
P = [F_c.p(CW / 2, CH / 2, .004)] + [F_c.p(u, v, .004) for u, v in BORDO]; dash.add(P, [F_c.n] * len(P), [(.5, .5)] + [(u / CW, 1 - v / CH) for u, v in BORDO], [(0, 1 + i, 1 + (i + 1) % n_) for i in range(n_)], 'ec_plancia.dds')
dietro = lambda u, v: F_c.p(u, v) + Hc * max(.02, (5.69 - F_c.p(u, v)[1]) / cos(th_)); bk = [dietro(*q) for q in BORDO]
for i in range(n_): j = (i + 1) % n_; dash.quad(bk[i], bk[j], P[1 + j], P[1 + i], TOP if i >= n_ - 2 else DP, ((i * .1, .6), (i * .1 + .1, .6), (i * .1 + .1, 0), (i * .1, 0)))
G_ = np.zeros((9, 5, 3))
for i, u in enumerate(np.linspace(0, CW, 9)):
    a = dietro(u, CH); e = float(S('F', a[0], 1.36)[0][1]) - .05
    for j, t in enumerate(np.linspace(0, 1, 5)): G_[i, j] = (a[0], a[1] + (max(e, a[1] + .02) - a[1]) * t, a[2] + (1.345 - a[2]) * t ** .8)
dash.grid(G_, TOP, G_[..., :2] * 2)
prism(dash, [(5.56, 1.0), (5.56, 1.500), (5.90, 1.360)], -.262, -.04, DP, glass=3)          # wall behind the gap beside the instruments
for nm, u, v in (('clima', .333, .2375), ('riscald', .3605, .2375), ('botole', .388, .2375), ('avviso', .4155, .2375), ('salone', .118, .168), ('notte', .1455, .168), ('tendina', .2005, .168), ('finestrino', .246, .168)): rocker(nm, F_c, u, v)
bocchetta(F_c, .010, .138, .086, .198)
F_c.box(dash, .010, .208, 0, .150, .270, .006, NP); M('lcd').quad(*F_c.q(.022, .2165, .138, .2625, .0075), 'ec_lcd.dds'); M('lcd_txt').quad(*F_c.q(.026, .2385, .134, .2605, .0085), 'ec_testo.dds'); M('lcd_txt2').quad(*F_c.q(.026, .2190, .134, .2370, .0085), 'ec_testo.dds')
F_c.box(dash, .155, .208, 0, .308, .268, .004, NP); dash.quad(*F_c.q(.157, .210, .306, .266, .0045), 'ec_controllo.dds'); F_c.box(dash, .1615, .222, .004, .1685, .250, .009, GR)
F_c.box(dash, .015, .082, 0, .115, .124, .006, NP); M('orologio').quad(*F_c.q(.021, .096, .097, .120, .0065), 'ec_lcd_nero.dds'); ctrl('orologio', 'Orologio'); M('orologio_txt').quad(*F_c.q(.024, .098, .094, .118, .0072), 'ec_testo.dds')
tondo('orologio', F_c, .106, .108, .0050, 'orologio', 'Orologio', .0095, .002, collar=False); F_c.lathe(dash, [(0, .022), (.006, .021), (.006, .016), (-.002, .015), (-.002, 0)], .545, .222, NP, 18, .004)
# ---------------------------------------------------------------- grey unit with the tray under the console, heating sliders on its face
pt = lambda u, h, z: np.array([*(F_c.O + Uc * u + Hc * h)[:2], z]); u0, u1 = .045, .640; fb = [(-.150, PL), (-.165, 1.02), (-.105, 1.150), (-.098, 1.168), (.06, 1.200), (.30, 1.215)]
for k, ((ha, za), (hb, zb)) in enumerate(zip(fb, fb[1:])):
    if k == 3:                                                               # top with the recess of the tray
        zf = lambda h: za + (zb - za) * (h - ha) / (hb - ha); a0, a1, h0, h1 = u0 + .06, u1 - .13, -.080, .030; dd = .032
        for q in ([(u0, ha), (u1, ha), (u1, h0), (u0, h0)], [(u0, h1), (u1, h1), (u1, hb), (u0, hb)], [(u0, h0), (a0, h0), (a0, h1), (u0, h1)], [(a1, h0), (u1, h0), (u1, h1), (a1, h1)]): dash.quad(*[pt(u, h, zf(h)) for u, h in q], BLU, [(u * 2, h * 2) for u, h in q])
        dash.quad(*[pt(u, h, zf(h) - dd) for u, h in ((a0, h0), (a1, h0), (a1, h1), (a0, h1))], DP)
        for (ua, hh), (ub, hi) in (((a0, h0), (a1, h0)), ((a1, h0), (a1, h1)), ((a1, h1), (a0, h1)), ((a0, h1), (a0, h0))): dash.quad(pt(ub, hi, zf(hi) - dd), pt(ua, hh, zf(hh) - dd), pt(ua, hh, zf(hh)), pt(ub, hi, zf(hi)), DP)
        dash.quad(*[pt(u, h, zf(h)) for u, h in ((a0 + .16, h0), (a0 + .166, h0), (a0 + .166, h1), (a0 + .16, h1))], BLU)
    else: dash.quad(pt(u0, ha, za), pt(u1, ha, za), pt(u1, hb, zb), pt(u0, hb, zb), BLU, ((u0 * 2, za * 2), (u1 * 2, za * 2), (u1 * 2, zb * 2), (u0 * 2, zb * 2)))
for u in (u0, u1):
    c = np.mean(fb, axis=0)
    for (ha, za), (hb, zb) in zip(fb, fb[1:] + fb[:1]): dash.quad(pt(u, *c), pt(u, hb, zb), pt(u, ha, za), pt(u, *c), BLU, ((0, 0),) * 4, two=True)
F_s = Fr(pt(u1 + .001, 0, 0), Hc, (0, 0, 1)); F_s.lathe(dash, [(0, .050), (.005, .048), (.006, .040), (.003, .038), (.003, 0)], .045, 1.10, NP, 22)
F_r = Fr(pt(.075, -.165, 1.02), Uc, Hc * .060 + np.array([0, 0, .130])); dash.quad(*F_r.q(.02, .030, .38, .115, .002), 'ec_riscald.dds')
for nm, v, ev, var in (('temperatura', .089, 'Temperatura', 'ec_temp_sel'), ('ventola', .055, 'Ventola', 'ec_ventola')): m = M('cursore_' + nm); m.box((.075, v - .008, .002), (.097, v + .008, .015), 'ec_bianco_op.dds', M=F_r.M, skip='-z'); ctrl('cursore_' + nm, ev, [('tra', var, .22)], F_r.p(.086, v), F_r.U)
# ---------------------------------------------------------------- right-hand end of the dashboard, lockers beside the door
prism(dash, [(5.590, PL), (5.590, 1.185), (5.612, 1.215), (5.76, 1.262), (5.90, 1.335)], .10, .70, BLU, glass=6); prism(dash, [(5.735, PL), (5.735, 1.215), (5.78, 1.262), (5.90, 1.335)], .70, 1.13, BLU, glass=4)      # over the front steps the dashboard stops at the door
for nm, x0, x1, z0, z1, y, ev, mat in (('cassetto', .395, .690, .985, 1.150, 5.590, 'Cassetto', BLU), ('armadietto', .80, 1.08, .985, 1.190, 5.735, 'Armadietto', DP)):
    m = ctrl(nm, ev, [('rot', nm, 75)], (x0, y, z0), (1, 0, 0)) if nm == 'cassetto' else ctrl(nm, ev, [('rot', nm, 75)], (x0, y, z0), (1, 0, 0))
    m.box((x0, y - .012, z0), (x1, y - .001, z1), mat); m.tube([((x0 + x1) / 2, y - .022, z1 - .035), ((x0 + x1) / 2, y - .008, z1 - .035)], .011, GR, 12); dash.quad((x0 + .006, y - .0007, z0 + .006), (x1 - .006, y - .0007, z0 + .006), (x1 - .006, y - .0007, z1 - .006), (x0 + .006, y - .0007, z1 - .006), BLK)
dash.tube(crom([(x, yside(D1[1], z) - .03 + dy, z) for x, dy, z in ((1.135, .005, .62), (1.135, .003, 1.00), (1.130, 0, 1.30), (1.100, 0, 1.345), (.95, .005, 1.35), (.86, .02, 1.30))], 20), .014, NP, 8)      # grab handle at the front edge of the door, which the round corner of the front sets back
# ---------------------------------------------------------------- driver's side wall: sill with vents, panel, pocket, parking brake
it.box((-1.205, 4.30, PL), (-1.140, 5.56, 1.285), BLU, skip='-z -x'); it.box((-1.222, 4.30, 1.285), (-1.118, 5.56, 1.318), PLG)
for y in (4.55, 4.95): it.quad((-1.200, y, 1.3190), (-1.140, y, 1.3190), (-1.140, y + .26, 1.3190), (-1.200, y + .26, 1.3190), 'ec_griglia.dds')
it.box((-1.145, 4.80, .98), (-1.085, 5.06, 1.12), DP, skip='-x'); fb_ = np.array([-1.090, 4.965, 1.205]); it.box((-1.145, 4.915, 1.150), (-1.055, 5.020, 1.205), NP); m = ctrl('freno_mano', 'parking_brake_toggle', [('rot', 'freno_mano_pos', 42)], fb_, (1, 0, 0))
m.tube([fb_, fb_ + [0, .010, .055], fb_ + [0, .012, .075]], [.008, .007, .007], NP, 8); m.tube([fb_ + [0, .012, .070], fb_ + [0, .013, .080], fb_ + [0, .015, .100], fb_ + [0, .016, .112]], [.010, .018, .020, .010], RO, 12)
# sliding pane of the driver's window: frame and handle go with the glass
fi = M('finestrino_telaio'); ya, yb = WIND[0] + .005, 5.195; xw = lambda z: -(float(wz(z)) - .020); zs = (ZD[0] + .01, ZD[1] - .01)
for (y0, z0), (y1, z1) in (((ya, zs[0]), (ya, zs[1])), ((yb, zs[0]), (yb, zs[1])), ((ya, zs[0]), (yb, zs[0])), ((ya, zs[1]), (yb, zs[1]))): fi.tube([(xw(z0), y0, z0), (xw(z1), y1, z1)], .011, BLK, 4)
fi.box((xw(2.17) + .018, yb - .045, 2.10), (xw(2.17) + .044, yb - .02, 2.24), NP); ctrl('finestrino_telaio', 'Finestrino_autista', [('tra', 'finestrino', -.24)], (0, 5.07, 2.2), (0, 1, 0)); it.tube([(-(float(wz(ZD[0])) - .004), 5.205, ZD[0]), (-(float(wz(ZD[1])) - .004), 5.205, ZD[1])], .011, NP, 6)      # upright between the two panes, in the plane of the glass
# dark curtain, gathered behind the driver's window so that it leaves the mirror free
t = np.linspace(0, 1, 25); P = np.zeros((25, 2, 3)); P[:, :, 0] = (-1.150 - .014 * np.cos(t * 2 * pi * 4))[:, None]; P[:, 1, 0] += float(wz(1.40) - wz(2.44)); P[:, :, 1] = (4.34 + .12 * t)[:, None]; P[:, 0, 2] = 1.40; P[:, 1, 2] = 2.44; uv_ = np.stack([np.repeat(t[:, None], 2, 1), np.repeat([[1, 0]], 25, 0)], -1); it.grid(P, 'ec_tenda.dds', uv_); it.grid(P, 'ec_tenda.dds', uv_, flip=True)
# ---------------------------------------------------------------- steering wheel and column
SWC = np.array([-.67, 5.10, 1.53]); TILT = 34; MB = mv(*SWC) @ rot('x', TILT); axw = MB[:3, 2]; Yw = MB[:3, 1]; stw = Mesh('v'); a = np.linspace(0, 2 * pi, 49); R = .233; VO, VC = 'ec_volante.dds', 'ec_volante_c.dds'; b_ = np.linspace(0, 2 * pi, 13)
stw.grid(np.array([np.stack([(R + .0165 * np.cos(b_)) * cos(t), (R + .0165 * np.cos(b_)) * sin(t), .0165 * np.sin(b_)], 1) for t in a]), VO); f_ = lambda w, e: np.sign(w) * np.abs(w) ** e; an = np.linspace(0, 2 * pi, 17)
for s in (-1, 1):                                                          # broad flat spokes growing out of the pad
    G_ = np.array([np.stack([np.full(17, s * (.070 + (R - .070) * q)), -.012 - .016 * q + .010 * q ** 3 + np.interp(q, [0, .3, .65, .9, 1], [.066, .050, .037, .036, .044]) * f_(np.cos(an), .7), -.010 + .010 * q + np.interp(q, [0, 1], [.018, .0125]) * f_(np.sin(an), .7)], 1) for q in np.linspace(0, 1, 9)]).transpose(1, 0, 2); stw.grid(G_, VC, flip=s < 0)
P, Nn = rbox(0, -.026, -.010, .205, .150, .050, p=4.5, n=8, m=5); stw.grid(P, VC, N=Nn); F_w = Fr((0, 0, 0), (1, 0, 0), (0, 1, 0)); stw.quad(*F_w.q(-.052, -.092, .052, -.058, .0158), 'ec_stemma.dds')
hp = Mesh('h'); P, Nn = rbox(0, .006, .008, .176, .096, .034, p=3.6, n=8, m=5); hp.grid(P, VO, N=Nn); hp.quad(*F_w.q(-.012, -.006, .012, .018, .0253), 'ec_clacson.dds')
for nm, src in (('volante', stw), ('volante_clacson', hp)): m = M(nm); m.merge(src, MB); m.pv = SWC; m.axis = axw
dash.tube([SWC - axw * d for d in (.030, .060, .20, .34, .42)] + [np.array([-.67, 5.385, 1.08])], [.050, .060, .062, .058, .048, .040], VC, 12); dash.tube([(-.67, 5.385 + .02 * i / 12, z) for i, z in enumerate(np.linspace(1.10, PL, 13))], [.046 + (.010 if i % 2 else 0) + .02 * i / 12 for i in range(13)], BLK, 12)
def leva(nm, dirx, diry, d, L, w, mat, ev, an, riga, punta=None):
    """flat stalk on the column, pictograms on its blade"""
    c = SWC - axw * d; s = 1 if dirx > 0 else -1; D_ = np.array([dirx, 0., 0]) + Yw * diry; F_ = Fr(c, D_ * s, np.cross(axw, D_) * s); z = lambda l: .0085 + l * .10; m = M(nm); an_ = np.linspace(0, 2 * pi, 13)
    m.grid(np.array([[F_.p(s * l, h * f_(cos(t), .6), .0085 * f_(sin(t), .6) + l * .10) for l, h in ((.04, .010), (L * .55, .0095), (L * .62, w), (L, w * .92), (L + .004, w * .6))] for t in an_]), mat, flip=s < 0, closed_u=True); l0, l1 = (L * .64, L * .98) if s > 0 else (-L * .98, -L * .64)
    m.quad(F_.p(l0, -w * .8, z(abs(l0)) + .0006), F_.p(l1, -w * .8, z(abs(l1)) + .0006), F_.p(l1, w * .8, z(abs(l1)) + .0006), F_.p(l0, w * .8, z(abs(l0)) + .0006), 'ec_leve.dds', ((0, 1 - (riga + 1) / 4), (1, 1 - (riga + 1) / 4), (1, 1 - riga / 4), (0, 1 - riga / 4))); ctrl(nm, ev, an, c, axw)
    if punta: M(nm + '_punta').grid(np.array([[F_.p(s * l, h * f_(cos(t), .7), .0075 * f_(sin(t), .7) + L * .10) for l, h in ((L + .002, w * .62), (L + .014, w * .62), (L + .017, w * .50), (L + .017, .0005))] for t in an_]), BLK, flip=s < 0, closed_u=True); ctrl(nm + '_punta', punta, an, c, axw)
leva('leva_frecce', -1, .20, .075, .232, .0165, GR, 'Leva_frecce_e_abbaglianti', [('rot', 'leva_frecce', -11)], 0)
leva('leva_tergi', 1, .02, .075, .232, .0165, GR, 'Leva_tergicristalli', [('rot', 'leva_tergi', -6)], 1, 'Lavavetri')
leva('leva_rallent', 1, -.42, .100, .205, .0140, NP, 'Leva_rallentatore', [('rot', 'leva_rallent', -5)], 2)
# ignition key on the right of the column, with its blue tag
kc = SWC - axw * .165 - Yw * .085 + np.array([.118, 0, 0]); X4 = mv(*kc); dash.tube([kc - [.020, 0, 0], kc + [.016, 0, 0]], [.020, .016], GR, 14); dash.tube([SWC - axw * .20 + [.03, 0, 0], kc - [.018, 0, 0]], [.030, .024], VC, 10); m = ctrl('chiave', 'Chiave', [('rot', 'chiave_pos', -45)], kc, (1, 0, 0)); m.box((.016, -.0013, -.004), (.030, .0013, .004), GR, M=X4); m.box((.030, -.003, -.014), (.056, .003, .014), NP, M=X4); m.box((.040, -.0015, -.062), (.0425, .0115, -.016), 'ec_targhetta_blu.dds', M=X4)
# ---------------------------------------------------------------- pedals
for nm, x, w_, l_, y_, z_, var in (('pedale_gas', -.555, .034, .215, 5.265, .955, 'Throttle'), ('pedale_freno', -.650, .040, .185, 5.255, .960, 'Brake')): F_p = Fr((x, y_, z_), (1, 0, 0), (0, .80, .60)); m = ctrl(nm, None, [('rot', var, -13)], (x, y_, z_), (1, 0, 0)); F_p.box(m, -w_, 0, -.014, w_, l_, 0, BLK, skip=''); m.quad(*F_p.q(-w_ * .9, .006, w_ * .9, l_ - .006, .0015), 'ec_pedale.dds', ((0, 0), (1, 0), (1, 3), (0, 3)))
F_p = Fr((-.895, 5.250, 1.065), (1, 0, 0), (0, .55, .835)); m = ctrl('pedale_frizione', None, [('rot', 'Clutch', 16)], (-.895, 5.42, 1.23), (1, 0, 0)); F_p.box(m, -.035, -.032, -.012, .035, .040, 0, BLK, skip=''); m.quad(*F_p.q(-.031, -.028, .031, .036, .0015), 'ec_pedale.dds'); m.tube([F_p.p(0, 0, -.006), (-.895, 5.36, 1.11), (-.895, 5.42, 1.23)], .010, NP, 8)
# ---------------------------------------------------------------- AVS selector on its pedestal
xs_ = -.222; dash.box((xs_ - .075, 4.735, PL), (xs_ + .075, 4.975, 1.09), DP, skip='-z +z'); dash.box((xs_ - .092, 4.690, 1.09), (xs_ + .092, 5.030, 1.232), DP, skip=''); F_a = Fr((xs_ - .092, 4.690, 1.232), (1, 0, 0), (0, 1, 0)); [M(n_).quad(*F_a.q(.014, .030, .170, .320, .0015), t_) for n_, t_ in (('piastra_avs', 'ec_piastra.dds'), ('piastra_aut', 'ec_piastra_aut.dds'))]
c = np.array([xs_, 4.805, 1.234]); M('soffietto_avs').lathe([(0, .058), (.006, .050), (.012, .052), (.020, .040), (.026, .042), (.034, .031), (.040, .033), (.048, .022), (.054, .024), (.064, .012), (.070, 0)], (0, 0, 0), BLK, 16, axis='z').xform(mv(*c)); CT['soffietto_avs'] = dict(ev='Leva_AVS', an=[], vis='ec_avs_v')
m = ctrl('leva_cambio', 'Leva_AVS', [('rot', 'leva_cambio_pos', -15)], c, (1, 0, 0), vis='ec_avs_v'); m.tube([c + [0, 0, .050], c + [0, 0, .105]], .0065, NP, 8); m.tube([c + [0, 0, .100], c + [0, 0, .112], c + [0, 0, .135], c + [0, 0, .158], c + [0, 0, .168]], [.010, .019, .023, .019, .006], BLK, 14)
for k, nm in enumerate('DNR'): tondo('gear_' + nm, F_a, .048 + .044 * k, .268, .0145, nm, 'automatic_' + nm, .008, .003, led='tasto_' + nm)
# ---------------------------------------------------------------- on-board computer on top of the console
F_v = Fr(F_c.p(.365, CH, 0) + np.array([0, .030, .030]), Uc, Hc * .30 + np.array([0, 0, .954])); cm = Mesh('c'); P, Nn = rbox(.1025, .080, -.022, .215, .172, .050, p=9, n=6, m=4); cm.grid(P, NP, N=Nn); dash.merge(cm, F_v.M); dash.tube([F_v.p(.10, .02, -.03), F_v.p(.10, -.05, -.04)], .016, NP, 10); M('avm_schermo').quad(*F_v.q(.010, .100, .195, .156, .0040), 'ec_avm.dds')
for k in (0, 1): M(f'avm_txt{k}').quad(*F_v.q(.014, .129 - .025 * k, .191, .152 - .025 * k, .0050), 'ec_testo.dds')
keys = [('1', 'IBIS_1'), ('2', 'IBIS_2'), ('3', 'IBIS_3'), ('LINEA', 'IBIS_setmode_linie_kurs'), ('4', 'IBIS_4'), ('5', 'IBIS_5'), ('6', 'IBIS_6'), ('PERC.', 'IBIS_setmode_route'), ('7', 'IBIS_7'), ('8', 'IBIS_8'), ('9', 'IBIS_9'), ('DEST.', 'IBIS_setmode_ziel'), ('C', 'IBIS_loeschen'), ('0', 'IBIS_0'), ('OK', 'IBIS_eingabe'), ('FERM.', 'IBIS_vor')]
for k, (t, ev) in enumerate(keys):
    nm = 't_avm_' + t.strip('.').lower(); u, v, w = .032 + .0470 * (k % 4), .084 - .0225 * (k // 4), .0100; m = M(nm); m.box((u - w, v - w, 0), (u + w, v + w, .0080), NP, M=F_v.M, skip='-z +z'); m.quad(*F_v.q(u - w, v - w, u + w, v + w, .0080), 'ec_tondi.dds', tile(TONDI.index(t), 8, 4)); ctrl(nm, ev, led='elec_busbar_main', atlas='ec_tondi')
# ---------------------------------------------------------------- above the windscreen: destination display (leaning with the glass), side display behind the big pane, blind, mirror
fyx = lambda x, z: float(front_y(x, float(wz(z)), float(yfz(z)), dfz(z), pfz(z), tap=rient(z)))          # the windscreen in plan at height z
za_, zb_ = A(2.44), A(2.665); ya_, yb_ = fyx(.96, za_ - .04) - .02, fyx(.96, zb_ + .045) - .01      # leaning with the glass, its ends 1-2 cm behind it
yh_ = fyx(.97, A(2.755)) - .022; it.box((-.97, yh_ - .03, A(2.385)), (.97, yh_, A(2.755)), MT); it.quad((.96, ya_ + .002, za_ - .04), (-.96, ya_ + .002, za_ - .04), (-.96, yb_ - .006, zb_ + .045), (.96, yb_ - .006, zb_ + .045), BLK)
for x0, x1 in ((-.96, -.90), (.90, .96)): it.quad((x1, ya_ + .002, za_ - .04), (x0, ya_ + .002, za_ - .04), (x0, yb_ - .006, zb_ + .045), (x1, yb_ - .006, zb_ + .045), BLK)
for nm, d_, tx in (('display_ant', .003, 'ec_display.dds'), ('display_ant_txt', .006, 'ec_testo.dds')): M(nm).quad((.90, ya_ + d_, za_), (-.90, ya_ + d_, za_), (-.90, yb_ + d_, zb_), (.90, yb_ + d_, zb_), tx)
fascia(it, 1, 3.76, 4.74, 2.555, 2.765, .078, .050, BLK, out=True)
for nm, d_, tx in (('display_lat', .047, 'ec_display.dds'), ('display_lat_txt', .045, 'ec_testo.dds')): M(nm).quad((xmur(2.60, d_), 3.80, 2.60), (xmur(2.60, d_), 4.70, 2.60), (xmur(2.7125, d_), 4.70, 2.7125), (xmur(2.7125, d_), 3.80, 2.7125), tx)
it.box((-.42, YP - .034, 2.715), (.42, YP - .017, 2.85), BLK); it.tube([(-.30, YP - .025, 2.85), (-.30, YP - .025, 2.95)], .008, NP, 6); it.tube([(.30, YP - .025, 2.85), (.30, YP - .025, 2.95)], .008, NP, 6)
for nm, y_, tx in (('display_int', YP - .036, 'ec_display.dds'), ('display_int_txt', YP - .038, 'ec_testo.dds')): M(nm).quad((-.38, y_, 2.735), (.38, y_, 2.735), (.38, y_, 2.83), (-.38, y_, 2.83), tx)
yt_ = yh_ - .075; m = ctrl('tendina', 'Tendina_parasole', [('tra', 'tendina', -.31)], (0, yt_, 2.4), (0, 0, 1)); m.box((-1.04, yt_ - .002, 2.405), (-.22, yt_ + .002, 2.735), 'ec_tendina.dds'); m.tube([(-1.05, yt_, 2.405), (-.21, yt_, 2.405)], .009, GR, 8); m.box((-.66, yt_ - .006, 2.375), (-.60, yt_ + .006, 2.405), GR); it.box((-1.07, yt_ - .014, 2.425), (-.19, yt_ + .029, 2.745), PLG, skip='+y')
P, Nn = rbox(-.10, 5.38, 2.40, .30, .05, .13, p=5); it.grid(P, NP, N=Nn); it.tube([(-.10, 5.40, 2.46), (-.10, 5.42, 2.60), (-.10, 5.42, 2.76)], .008, NP, 8); M('specchio_int').quad((-.235, 5.352, 2.345), (.035, 5.352, 2.345), (.035, 5.352, 2.455), (-.235, 5.352, 2.455), 'reflexion2.bmp', ((1, 0), (0, 0), (0, 1), (1, 1)))
