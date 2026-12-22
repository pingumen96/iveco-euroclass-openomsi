import sys, os, json, struct
import numpy as np
from math import degrees
B = sys.argv[1]; I = json.load(open('info.json')); Z = I['Z0']; AX0, AX1, ZC = I['AX0'], I['AX1'], I['ZC']; FL = I['FLOOR'] + Z
def w(n, t): open(f'{B}/{n}', 'w', encoding='cp1252', newline='\r\n').write(t)
N = lambda *v: '\n'.join(f'{x:.4f}'.rstrip('0').rstrip('.') if isinstance(x, float) else str(x) for x in v)
# ------------------------------------------------------------------ model.cfg
out = []; A = out.append
def txt(var, font, ww, h, rgb): A(f'[texttexture]\n{var}\n{font}\n{ww}\n{h}\n0\n{N(*rgb)}\n')
A('Iveco 380 EuroClass 12 m - modello originale\n\n[CTC]\nColorscheme\nTexture\\Livree\n0\n\n[CTCTexture]\nlivrea\nec_livrea.dds\n\n[CTCTexture]\nloghi\nec_decal.dds\n')
AMB = (255, 120, 24)
for v, f, ww, rgb in (('display_ant_t', 'EuroClass_LED', 512, AMB), ('display_lat_t', 'EuroClass_LED', 512, AMB), ('display_int_t', 'EuroClass_LED', 512, AMB), ('avm_riga1', 'EuroClass_LCD', 512, (150, 255, 200)), ('avm_riga2', 'EuroClass_LCD', 512, (150, 255, 200)), ('lcd_testo', 'EuroClass_LCD', 256, (18, 26, 14)), ('ident', 'EuroClass_TargaA', 512, (14, 15, 18)), ('ident', 'EuroClass_TargaP', 512, (14, 15, 18)), *[('ec_num_t', 'EuroClass_Numero', 256, c) for c in ((246, 246, 246), (20, 20, 22), (244, 158, 40), (74, 44, 40))], ('lcd_testo2', 'EuroClass_LCD', 256, (18, 26, 14)), ('ec_ora', 'EuroClass_LCD', 256, (255, 150, 40)), ('ec_km', 'EuroClass_LCD', 256, (236, 236, 230)), ('ec_num_t', 'EuroClass_Numero', 128, (18, 22, 62))): txt(v, f, ww, 128 if v == 'ident' else 64, rgb)
ENV = '[matl_envmap]\nec_riflessi.bmp\n%s\n'
def mat(t, i, lod=0, inside=False, pioggia='Rain_Window_Norm_Wetness'):
    s = f'\n[matl]\n{t}\n{i}\n'
    if t == 'ec_livrea.dds': s += ENV % .9
    elif t in ('ec_cerchio.dds', 'ec_fari.dds', 'ec_fari_ant.dds', 'ec_targa.dds'): s += ENV % (.8 if t != 'ec_targa.dds' else .35)
    elif t in ('ec_vetro.dds', 'ec_vetro_ant.dds'): s += ENV % .55 + '[matl_alpha]\n2\n'
    elif t == 'ec_decal.dds': s += '[matl_alpha]\n2\n'
    elif t in ('ec_vetro_int.dds', 'ec_vetro_ant_int.dds'): s += '[matl_alpha]\n2\n'
    elif t == 'ec_pioggia.dds': s += f'[matl_alpha]\n2\n\n[alphascale]\n{pioggia}\n\n[matl_noZwrite]\n'
    if inside and not t.startswith('ec_vetro'): s += '[matl_lightmap]\nec_luce.dds\nlights_cabina_v\n'
    return s
CT = I['ctrl']; FUORI = {'botola_0', 'botola_1', 'vani', 'pulsante_est', 'pulsante_est_base', *(n for n in CT if n[:10] == 'sportello_')}; LUMI = ('lcd', 'orologio', 'avm_schermo', 'display_', 'spia_', 'specchio', 'luci_', 'targa', 'numero', 'finestrino_est', 'finestrino_int')
LAMP = {'gradini': (4, 5, 0, 2), 'sedili': (0, 1, 2, 6), 'sedili_b': (1, 2, 6, 7), 'sedili_c': (2, 3, 6, 7), 'sedili_d': (2, 3, 7, 6)} | {f'pulsanti_fermata_{k}': (1, 2, 3, 5) for k in range(8)}
INSIDE = {'interno', 'arredo', 'gradini', 'piastra_avs', 'piastra_aut', 'sedili', 'sedili_b', 'sedili_c', 'sedili_d', 'sedile_aut', 'cruscotto', 'volante', 'volante_clacson', *(f'pulsanti_fermata_{k}' for k in range(8)), 'strumenti', *(n for n in CT if n not in FUORI and not n.startswith(LUMI))}; FATTE = set()
def mesh(n, *extra, inside=None, mats=True, view=None):
    ins = n in INSIDE if inside is None else inside; s = f'\n[mesh]\n{n}.o3d\n'
    if view: s += f'[viewpoint]\n{view}\n'
    if ins: s += '[illumination_interior]\n' + ''.join(f'{v}\n' for v in LAMP.get(n, (0, 1, 2, 3)))          # at most four lamps a mesh: the nearest
    FATTE.add(n); c_ = CT.get(n, {})
    if c_.get('vis'): extra = (vis(c_['vis']),) + extra
    extra += tuple((rot if k == 'rot' else tr)(v, f) for k, v, f in c_.get('an', ())) + ((mou(c_['ev']),) if c_.get('ev') else ())
    if mats:
        seen = {}
        for t in I['meshes'][n]:
            if t[:-4] in LUCE: s += luminoso(t, *LUCE[t[:-4]](c_))
            else: s += mat(t, 0, inside=ins, **({'pioggia': 'Rain_Window_Wiped_Wetness'} if n == 'pioggia_ant' else {}))
    A(s + ''.join('\n' + e + '\n' for e in extra))
def luminoso(t, var, *items):
    """picture that changes with a variable: value n adds the light of item n"""
    return f'\n[matl_change]\n{t}\n0\n{var}\n[matl_lightmap]\nec_luce.dds\nlights_cabina_v\n' + ''.join(f'\n[matl_item]\n[matl_lightmap]\nec_luce.dds\nlights_cabina_v\n[matl_nightmap]\n{x}.dds\n' for x in items)
LUCE = {'ec_bilanciere': lambda c: (c['led'], 'ec_bilanciere_led', 'ec_bilanciere_luce', 'ec_bilanciere_on'), 'ec_tondi': lambda c: (c.get('led') or 'ec_mai', 'ec_tondi_on'), 'ec_obliteratrice': lambda c: ('ec_oblit_st', 'ec_obliteratrice_on', 'ec_obliteratrice_ok'), 'ec_lcd': lambda c: ('elec_busbar_main', 'ec_lcd_on')}
rot = lambda var, f=1, more='': f'[newanim]\norigin_from_mesh\nanim_rot\n{var}\n{f}\n{more}'
tr = lambda var, f=1: f'[newanim]\norigin_from_mesh\nanim_trans\n{var}\n{f}\n'
trx = lambda var, f=1: f'[newanim]\nanim_trans\n{var}\n{f}\n'
vis = lambda var, v=1: f'[visible]\n{var}\n{v}\n'
mou = lambda e: f'[mouseevent]\n{e}\n'
ON = lambda t, v: f'\n[matl]\n{t}\n0\n'
R2D = 57.29578
def wheel(n, sx, ax, k):
    x = sx * I['XW'][0 if ax > 0 else 1]; e = [rot(f'Wheel_Rotation_{k}_{"L" if sx < 0 else "R"}', R2D), f'[newanim]\norigin_rot_y\n-90\nanim_trans\nAxle_Suspension_{k}_{"L" if sx < 0 else "R"}\n1\n']
    if k == 0: e.append(f'[newanim]\norigin_trans\n{N(x, ax, ZC)}\norigin_rot_y\n-90\nanim_rot\nAxle_Steering_0_{"L" if sx < 0 else "R"}\n{-R2D}\n')
    mesh('ruota_' + n, *e)
def wheels(): wheel('al', -1, AX0, 0); wheel('ar', 1, AX0, 0); wheel('pl', -1, AX1, 1); wheel('pr', 1, AX1, 1)
def doors(gl):
    # one leaf each, pushed out and slid back over the side
    for n, d, f in (('porta_1', 0, -(I['D1'][1] - I['D1'][0] + .04)), ('porta_2', 1, -(I['D2'][1] - I['D2'][0] + .04))): mesh(n + ('_vetro' if gl else ''), trx(f'door_{d}_x'), tr(f'door_{d}_y', f), inside=False)
A('\n[LOD]\n0.05\n')
mesh('ombra', '[isshadow]\n\n[matl_alpha]\n2\n\n[matl_noZcheck]\n[matl_noZwrite]\n'); mesh('carrozzeria')
# lamps
import assetto
ZN = lambda y, z, f=assetto.dz: z + Z + float(f(y, z + Z))      # heights of the model put right as model.py does (assetto.py)
def il(v, r, c, x, y, z): A(f'\n[interiorlight]\n{v}\n{N(r, *c, x, y, ZN(y, z, assetto.dzi))}\n')
WM = (255, 238, 210); il('lights_aut_v', 1.6, WM, -.2, 4.75, 2.85); il('lights_int_v', 3.4, WM, 0.0, 2.4, 2.85); il('lights_int_v', 3.4, WM, 0.0, -1.2, 2.85); il('lights_int_v', 3.4, WM, 0.0, -4.4, 2.85); il('lights_gradini_v', 1.5, WM, .95, sum(I['D1']) / 2, .95); il('lights_gradini_v', 1.5, WM, .95, sum(I['D2']) / 2, .95); il('lights_notte_v', 2.2, (60, 110, 255), 0.0, 1.2, 2.80); il('lights_notte_v', 2.2, (60, 110, 255), 0.0, -3.4, 2.80)
def flare(x, y, z, dy, c, size, var, dx=0.0, f=1.0, ci=60, co=160, grezzo=False): A(f'\n[light_enh_2]\n{N(x, y, z if grezzo else ZN(y, z), dx, dy, 0, 0, 0, 1, 0, 0, *c, size, ci, co)}\n{var}\n{f}\n0.1\n1\n0\n0.08\n\n')
def pezzo(n, dove):
    """middle of a lit part, read from the finished mesh: the glow sits before its lens, the farther the larger it is, or the body would cut it"""
    b = open(f'{B}/Model/{n}.o3d', 'rb').read(); v = np.frombuffer(b, '<f4', struct.unpack_from('<H', b, 4)[0] * 8, 6).reshape(-1, 8)[:, [0, 2, 1]]; v = v[[bool(dove(*p)) for p in v]]; assert len(v), n; return [float(t) for t in (v.min(0) + v.max(0)) / 2]
def bagliore(n, dove, c, size, var, dy, dx=0.0): x, y, z = pezzo(n, dove); a = .03 + .15 * size; flare(x + a * dx, y + a * dy, z, dy, c, size, var, dx=dx, grezzo=True)
W_, A_, R_ = (255, 246, 225), (255, 150, 30), (255, 30, 24)
for s, q in ((-1, 'l'), (1, 'r')):
    av = lambda x, y, z: x * s > 0 and y > 5.6; di = lambda x, y, z: x * s > 0 and y < -5.6 and z < 1.2; fr = 'luce_freccia_' + ('sx' if s < 0 else 'dx')
    bagliore('luce_anabb', av, W_, .40, 'lights_abbl_on', 1); bagliore('luce_anabb', av, (235, 240, 255), .58, 'lights_fern_on', 1); bagliore('luce_pos', av, W_, .10, 'lights_pos_on', 1)
    bagliore(fr, av, A_, .26, 'lights_blinker_' + q, 1); bagliore(fr, di, A_, .28, 'lights_blinker_' + q, -1); bagliore(fr, lambda x, y, z: 4 < y < 5.2, A_, .14, 'lights_blinker_' + q, 0, s)
    for a, b in ((.6, .9), (.9, 1.3)): bagliore('luce_pos', lambda x, y, z: di(x, y, z) and a < abs(x) < b, R_, .15, 'lights_pos_on', -1)
    bagliore('luce_stop', di, (255, 36, 28), .30, 'lights_brems', -1); bagliore('luce_retro', di, (255, 250, 240), .22, 'lights_retro', -1); bagliore('luce_nebbia', di, R_, .34, 'lights_nebbia_on', -1)
    bagliore('luce_pos', lambda x, y, z: x * s > 0 and 5 < y < 5.5 and z > 2.5, (255, 226, 170), .09, 'lights_pos_on', 1); bagliore('luce_pos', lambda x, y, z: x * s > 0 and y < -5.6 and z > 2.5, R_, .09, 'lights_pos_on', -1)
A(f'\n[spotlight]\n{N(0, 6.0, ZN(6.0, .64), 0, 1, -.13, 255, 248, 228, 90, 30, 72)}\n\n[spotlight]\n{N(0, 6.0, ZN(6.0, .66), 0, 1, -.05, 240, 244, 255, 320, 26, 60)}\n')
A(f'\n[smoke]\n{N(.72, -6.05, ZN(-6.05, .31), 0, -1, -.2, 1.2, .5)}\nec_fumo\n{N(1.4, .9, -.03, .10, .55, .16, 0, 70, 70, 74)}\n')
mesh('esterni'); mesh('feritoia', vis('ec_feritoia_via', 0)); mesh('targa'); mesh('targa_post', '[matl]\nec_targa.dds\n0\n' + ENV % .35 + '[matl_lightmap]\nec_luce_targa.dds\nlights_pos_on\n', mats=False); mesh('decalc'); wheels(); doors(False)
LUCI = (('luce_anabb', 'lights_abbl_on'), ('luce_fern', 'lights_fern_on'), ('luce_pos', 'lights_pos_on'), ('luce_stop', 'lights_brems'), ('luce_retro', 'lights_retro'), ('luce_nebbia', 'lights_nebbia_on'), ('luce_freccia_sx', 'lights_blinker_l'), ('luce_freccia_dx', 'lights_blinker_r'))
luce = lambda n, v: mesh(n, vis(v), ''.join(f'[matl]\n{t}\n0\n[matl_nightmap]\n{t}\n\n' for t in I['meshes'][n]), mats=False)
for n, v in LUCI: luce(n, v)
for n in ('interno', 'arredo', 'gradini', 'sedili', 'sedili_b', 'sedili_c', 'sedili_d'): mesh(n)
mesh('piastra_avs', vis('ec_avs_v')); mesh('piastra_aut', vis('ec_avs_v', 0))
for n in sorted(FUORI): mesh(n, inside=False)
mesh('luci_interne', '[matl_change]\nec_plafoniera.dds\n0\nlights_plaf\n\n[matl_item]\n[matl_nightmap]\nec_plafoniera_on.dds\n\n[matl_item]\n[matl_nightmap]\nec_plafoniera_notte.dds\n', mats=False); mesh('luci_gradini', '[matl_change]\nec_plafoniera.dds\n0\nlights_gradini_on\n\n[matl_item]\n[matl_nightmap]\nec_plafoniera_on.dds\n', mats=False)
[mesh(n) for n in sorted(I['meshes']) if n.startswith('pulsanti_fermata_')]; mesh('sedile_aut'); mesh('cruscotto'); mesh('volante', rot('Axle_Steering_0_L', 1150, 'openomsi_cab_wheel\n')); mesh('volante_clacson', rot('Axle_Steering_0_L', 1150, 'openomsi_cab_wheel\n'), mou('horn'))
FATTE.add('strumenti'); A('\n[mesh]\nstrumenti.o3d\n[illumination_interior]\n0\n1\n2\n3\n' + '\n[matl]\nec_strumenti.dds\n0\n[matl_lightmap]\nec_strumenti_luce.dds\nluce_strum\n' + mat('ec_nero.dds', 0))
for k in I['gauges']: mesh('lancetta_' + k, rot('lanc_' + k), '[matl]\nec_lancetta.dds\n0\n[matl_lightmap]\nec_bianco.dds\nluce_strum\n', mats=False)
for k in I['lamps']: mesh('spia_' + k, vis('spia_' + k), '[matl]\nec_spie.dds\n0\n[matl_nightmap]\nec_spie.dds\n', mats=False)
for n in CT:
    if n not in FATTE and n not in ('lcd', 'orologio'): mesh(n)
mesh('orologio', inside=False); mesh('lcd', inside=False); mesh('avm_schermo', inside=False); mesh('display_ant', inside=False); mesh('display_lat', inside=False); mesh('display_int', inside=False)
for n, k in (('display_ant_txt', 0), ('display_lat_txt', 1), ('display_int_txt', 2), ('avm_txt0', 3), ('avm_txt1', 4), ('lcd_txt', 5), ('lcd_txt2', 12), ('orologio_txt', 13), ('km_txt', 14), ('targa_txt_f', 6), ('targa_txt_b', 7), *[('numero_' + c, t) for c, t in zip('0123456', (8, 8, 9, 9, 9, 8, 15))]): mesh(n, (vis('ec_num_pos', n[-1]) if n[:6] == 'numero' else '') + f'[matl]\nec_testo.dds\n0\n[useTextTexture]\n{k}\n[matl_alpha]\n2\n' + (f'[matl_nightmap]\n{"ec_ambra" if k < 3 or k == 13 else "ec_verde"}.dds\n' if k < 5 or k == 13 else '[matl_lightmap]\nec_bianco.dds\nluce_strum\n' if k == 14 else ''), mats=False)
for k, f in ((0, -84), (1, 84)): mesh(f'tergi_{k}', rot('wiper_pos', f)); mesh(f'wiperblade_{k}', rot('wiper_pos', f))
for n in ('specchio_sx', 'specchio_dx', 'specchio_int'): mesh(n, inside=False)
FIN = tr('finestrino', -.50)
for n in ('vetri_int', 'finestrino_int', 'parabrezza_int', 'vetri_est', 'finestrino_est', 'parabrezza_est'): mesh(n, *((FIN,) if n[:3] == 'fin' else ()), inside=False)
mesh('decalc_vetro', inside=False); mesh('numero_7', vis('ec_num_pos', 7) + '[matl]\nec_testo.dds\n0\n[useTextTexture]\n8\n[matl_alpha]\n2\n', mats=False)      # these lie on the rear glass: after it, or their empty parts would hide it
doors(True)
for n in ('pioggia_sx', 'pioggia_dx', 'pioggia_post', 'pioggia_fin', 'pioggia_ant'): mesh(n, *((FIN,) if n == 'pioggia_fin' else ()), inside=False)
A('\n[LOD]\n0\n'); mesh('carrozzeria'); mesh('esterni'); mesh('feritoia', vis('ec_feritoia_via', 0)); wheels(); doors(False)
for n, v in LUCI: luce(n, v)
mesh('decalc'); mesh('targa'); mesh('targa_post')
[mesh(n, inside=False) for n in (*sorted(FUORI), 'vetri_est')]; mesh('finestrino_est', FIN, inside=False); mesh('parabrezza_est', inside=False); mesh('decalc_vetro', inside=False); doors(True)
manca = set(I['meshes']) - FATTE; assert not manca, manca
w('Model/ec_model.cfg', '\n'.join(out))
# ------------------------------------------------------------------ paths + cabin
P = []; L = []; pt = lambda x, y, z: (P.append((float(x), float(y), float(z + Z))), len(P) - 1)[1]
y1, y2 = sum(I['D1']) / 2, sum(I['D2']) / 2; F0 = I['FLOOR']
PL = .94; e0 = pt(1.45, y1, .25); a = pt(1.08, y1, .36); b = pt(.84, y1, .66); c = pt(.55, y1, PL); ob = pt(.12, 4.62, PL); s_ = pt(.05, 4.30, F0)          # front door: two steps, the platform, one step up into the aisle
for u, v in ((e0, a), (a, b), (b, c), (c, ob), (ob, s_)): L.append((u, v))
rows = sorted({round(y, 2) for y in I['YL']} | {-5.0}, reverse=True); ais = [pt(0, y, F0) for y in rows]; L.append((s_, ais[0])); L += list(zip(ais, ais[1:]))
near = min(ais, key=lambda k: abs(P[k][1] - y2)); d = pt(.30, y2, F0); d2 = pt(.59, y2, .86); e = pt(.84, y2, .61); f = pt(1.08, y2, .36); x0 = pt(1.45, y2, .25); L += [(near, d), (d, d2), (d2, e), (e, f), (f, x0)]
w('Model/ec_percorsi.cfg', '[stepsoundpack]\n3\npasso_1.wav\npasso_2.wav\npasso_3.wav\n\n[next_stepsound]\n0\n\n[next_roomheight]\n1.92\n\n' + '\n'.join(f'{i}\n[pathpnt]\n{N(*p)}\n' for i, p in enumerate(P)) + '\n' + '\n'.join(f'[pathlink]\n{u}\n{v}\n' for u, v in L))
cab = [f'[entry]\n{e0}\n\n{{noticketsale}}\n', f'[exit]\n{x0}\n', f'[exit]\n{e0}\n', f'[stamper]\n{ob}\n{N(.40, 4.70, PL + .80 + Z)}\n', f'[drivpos]\n{N(-.68, 4.44, 1.40 + Z, .54, 0)}\n']
for x, y, z, h, r in I['seats']: cab.append(f'[passpos]\n{N(float(x), float(y), z + Z, h, r)}\n')
for y in (3.2, 2.1, 1.0, -.1, -1.0, -3.0, -4.1): cab.append(f'[passpos]\n{N(0, y, FL, 0, 90 if int(y * 10) % 2 else -90)}\n')
cab.append(f'[passpos]\n{N(.42, -.75, FL, 0, 90)}\n'); cab.append(f'[passpos]\n{N(.42, -1.2, FL, 0, 90)}\n'); w('Model/ec_posti.cfg', '\n'.join(cab))
# ------------------------------------------------------------------ sound.cfg
q = []
def snd(file, vol, *cond, d3=None, trig=None, view=None, loop=None, curves=(), noloop=False, rate=44100):
    s = (f'[loopsound]\n{file}.wav\n{rate}\n{loop[0]}\n{loop[1]}\n{vol}\n' if loop else f'[sound]\n{file}.wav\n{vol}\n')
    if view: s += f'\n[viewpoint]\n{view}\n'
    if d3: s += f'\n[3d]\n{N(*d3)}\n'
    for v, o, r in cond: s += f'\n[conditionSingle]\n{v}\n{o}\n{r}\n'
    for v, pts in curves: s += f'\n[volcurve]\n{v}\n' + ''.join(f'\n[pnt]\n{a}\n{b}\n' for a, b in pts)
    if noloop: s += '\n[noloop]\n'
    if trig: s += f'\n[trigger]\n{trig}\n'
    q.append(s)
REAR = (0.0, -5.2, 1.0, 9); import suoni as SU; DBV = lambda lev, clip: f'{10 ** ((lev - clip) / 20):.4f}'; IN, OUT = SU.IN0, SU.OUT0
for e_ in SU.layers():                                            # engine, turbocharger, fan, road, body: see suoni.py
    k = e_['kind']; rate = 22050 if k == 'tone' else 44100; cv = [(v, [(f'{x:g}', f'{y:.4f}') for x, y in p]) for v, p in e_['curves']]; c_ = [e_['cond']] if 'cond' in e_ else []
    snd(e_['f'], DBV(e_['lev'], SU.CLIP[k]), *c_, d3=e_.get('d3', REAR) if e_['view'] == 5 else None, view=e_['view'], loop=e_['var'] and (e_['var'][0], f"{e_['var'][1]:g}"), curves=cv, rate=rate)
snd('int_ventola_clima', DBV(IN - 3, -18), ('ec_ventola_v', .02, 3), view=2, loop=('ec_ventola_s', 1), curves=[('ec_ventola_v', [(0, 0), (.1, .12), (.5, .45), (1, 1)])]); snd('pioggia', DBV(IN - 5, -17), ('PrecipRate', 0, 3), view=2); snd('motorino', DBV(OUT + 1, -16), ('ec_motorino', 1, 1), d3=REAR, view=5); snd('motorino', DBV(IN - 2, -16), ('ec_motorino', 1, 1), view=2)
snd('rallentatore', DBV(IN - 1, -17), ('ec_retarder', .05, 3), loop=('n_Wheel', 330), curves=[('ec_retarder', [(0, 0), (1, 1)])], view=2); snd('clacson', .7, ('ec_clacson', 1, 1), d3=(0, 6, .6, 18)); snd('retromarcia', .22, ('ec_bip_retro', 1, 1), d3=(0, -6, .6, 9)); snd('cicalino', .10, ('ec_cicalino', 1, 1), view=2)
DR = {0: (1.2, y1, 1.3, 5), 1: (1.2, y2, 1.3, 5)}; S1 = lambda lev: DBV(lev, -12); CABP = (-1.0, 4.7, 1.0, 4)
for k in (0, 1): snd('porta_apre', S1(IN + 6), trig=f'ev_porta{k}_apre', d3=DR[k]); snd('porta_chiude', S1(IN + 6.5), trig=f'ev_porta{k}_chiude', d3=DR[k])
for f, v, e_, d, vw in (('accensione', OUT + 5.5, 'ev_accensione', REAR, 5), ('accensione', IN + 5, 'ev_accensione', None, 2), ('spegnimento', OUT + 2, 'ev_spegnimento', REAR, 5), ('spegnimento', IN + 3, 'ev_spegnimento', None, 2), ('freno_mano_ins', IN + 7, 'ev_freno_mano_ins', CABP, 2), ('freno_mano_ins_est', OUT + 4, 'ev_freno_mano_ins', (0, -2, .5, 8), 5), ('freno_mano_dis', IN + 3, 'ev_freno_mano_dis', CABP, 2), ('freno_mano_dis_est', OUT + 1, 'ev_freno_mano_dis', (0, -2, .5, 8), 5), ('scarico_aria', OUT + 5, 'ev_scarico_aria', (0, 0, .5, 8), 5), ('scarico_aria', IN - 5, 'ev_scarico_aria', None, 2), ('campanello', IN + 5, 'ev_campanello', (0, 4, 2.6, 5), None)): snd(f, S1(v), trig=e_, d3=d, view=vw)
for k in (0, 1, 2): snd(f'cambiata_{k}', S1(IN - 1), trig=f'ev_cambiata_{k}', view=2); snd(f'cambiata_est_{k}', S1(OUT - 3), trig=f'ev_cambiata_{k}', d3=REAR, view=5); snd(f'freno_rilascio_{k}', S1(IN), trig=f'ev_freno_rilascio_{k}', view=2); snd(f'freno_rilascio_est_{k}', S1(OUT + 2), trig=f'ev_freno_rilascio_{k}', d3=(0, 0, .5, 8), view=5)          # three takes each, drawn by the script
for f, v, e_ in (('tic', -29, 'ev_freccia_tic'), ('tac', -29, 'ev_freccia_tac'), ('interruttore', -27, 'ev_interruttore'), ('tasto', -28, 'ev_tasto'), ('avm_bip', -29, 'ev_avm'), ('avm_errore', -26, 'ev_avm_errore'), ('tergi', -27, 'ev_tergi'), ('leva_avs', -26, 'ev_leva'), ('chiave', -27, 'ev_chiave'), ('sportello', -27, 'ev_sportello'), ('fungo', -25, 'ev_fungo'), ('finestrino', -25, 'ev_finestrino'), ('tendina', -28, 'ev_tendina'), ('oblit', -27, 'ev_oblit'), ('gong', -24, 'ev_gong'), ('botola', -27, 'ev_botola')): snd(f, DBV(v, -20 if f in ('tic', 'tac', 'interruttore', 'tasto') else -18), trig=e_, view=2)
snd('vano', S1(OUT + 2), trig='ev_vano', d3=(0, 1.4, .6, 6))
FIS = [('ec_fischio_v', [(0, 0), (1, 1)])]; snd('freno_fischio', DBV(OUT + 2, -16), ('ec_fischio_v', .01, 3), loop=('ec_fischio_p', 1), curves=FIS, d3=(0, .4, .5, 9), view=5); snd('freno_fischio', DBV(IN - 3, -16), ('ec_fischio_v', .01, 3), loop=('ec_fischio_p', 1), curves=FIS, view=2)
w('Sound/ec_suoni.cfg', '\n'.join(q))
# ------------------------------------------------------------------ vehicle file
cam = lambda k, x, y, z, d, fov, yaw, pit: f'[add_camera_{k}]\n{N(x, y, z + Z, d, fov, yaw, pit)}\n'
SC = lambda g: ['ec_main.osc', 'ec_motore.osc', 'ec_freni.osc', g, 'ec_porte.osc', 'ec_luci.osc', 'ec_cabina.osc', 'ec_avm.osc']
for FILE, NAME, GEAR, CONST in (('EuroClass.bus', 'EuroClass 12 m (345 CV, cambio sequenziale ZF 8 marce AVS)', 'ec_cambio_avs.osc', 'ec_costanti.txt'), ('EuroClass_automatico.bus', 'EuroClass 12 m (345 CV, cambio automatico ZF 5 marce)', 'ec_cambio.osc', 'ec_costanti_aut.txt')):
  sc = SC(GEAR); w(FILE, f'''	Iveco 380 EuroClass 12 m interurbano - veicolo originale (modello, texture, script e suoni creati da zero)

[friendlyname]
Iveco
{NAME}
Azzurro extraurbano

[number]
EuroClass.org

[registration_automatic]
BM 
KD

[kmcounter_init]
2003
60000

[sound]
Sound\\ec_suoni.cfg

[sound_ai]
Sound\\ec_suoni.cfg

[model]
Model\\ec_model.cfg

[paths]
Model\\ec_percorsi.cfg

[passengercabin]
Model\\ec_posti.cfg

[varnamelist]
1
Script\\ec_variabili.txt

[stringvarnamelist]
1
Script\\ec_stringhe.txt

[script]
{len(sc)}
''' + '\n'.join('Script\\' + x for x in sc) + f'''

[constfile]
1
Script\\{CONST}

''' + '\n'.join([cam('driver', -.67, 4.58, 2.08, -.06, 52, -48, -10), cam('driver', -.67, 4.58, 2.08, -.06, 55, 4, -15), cam('driver', -.67, 4.58, 2.08, -.06, 52, 52, -12), '[set_camera_std]\n1\n', cam('driver', -.60, 4.66, 2.00, -.06, 40, 12, -38), '[view_schedule]\n', '[view_ticketselling]\n',
    cam('pax', 0.0, -5.52, 2.31, -.06, 55, 0, -6), cam('pax', .955, 3.12, 2.31, -.06, 52, 12, -6), cam('pax', -.955, -1.42, 2.31, -.06, 52, -20, -6), cam('pax', 0.0, 3.55, 2.66, -.06, 55, 180, -10),          # seated eyes on the high floor (seat 1.53), the last one standing
    '[set_camera_outside_center]\n0\n0\n1.4\n', *[cam('reflexion', *I['MIR'][k], 0, 34, round(I['MYAW'][k][0], 2), round(I['MYAW'][k][1], 2)) for k in ('-1', '1')], cam('reflexion', -0.1, 5.3, 2.42, 0, 50, 197.6, -15.6)]) + f'''
[mass]
11.5

[momentofintertia]
290
85
290

[boundingbox]
2.50
12.0
3.25
0
0
1.64

[schwerpunkt]
1.25

[rollwiderstand]
1000

[rot_pnt_long]
{AX1}

[inv_min_turnradius]
0.186

[ai_deltaheight]
-0.02

[newachse]
achse_long
{AX0}
achse_maxwidth
2.40
achse_minwidth
1.81
achse_raddurchmesser
1.02
achse_feder
240
achse_maxforce
100
achse_daempfer
22
achse_antrieb
0

[newachse]
achse_long
{AX1}
achse_maxwidth
2.47
achse_minwidth
1.24
achse_raddurchmesser
1.02
achse_feder
330
achse_maxforce
140
achse_daempfer
24
achse_antrieb
1

[suspension]
type air
level_time 4
''')
w('EuroClass.org', '\n' + '\n'.join(str(k) for k in range(101, 141)) + '\n')
