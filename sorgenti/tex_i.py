"""Textures of the interior, painted from code (no photo, no third-party file)."""
from com import *
import loghi
from comandi import *
from icone import icona
from scipy import ndimage as ndi
rng = np.random.default_rng(11)
def nz(w, h, base, amp, blur=0):
    n = rng.normal(0, 1, (h, w)); n = ndi.gaussian_filter(n, blur, mode='wrap') if blur else n; n /= n.std(); return np.clip(np.array(base, float)[None, None] + n[..., None] * amp, 0, 255)
IM = lambda a: Image.fromarray(np.uint8(np.clip(a, 0, 255)))
def grana(n, base, amp, gloss, size=256, blur=.6): save(IM(nz(size, size, base, amp, blur)), n, gloss)
# ------------------------------------------------------------------ plain materials
for n, c, a, g in (('ec_montante', (70, 72, 75), 1.6, .05), ('ec_corrimano', (124, 127, 131), 1.2, .16), ('ec_guscio', (104, 107, 112), 1.5, .06), ('ec_cruscotto', (64, 65, 67), 2, .05), ('ec_plancia_top', (50, 51, 54), 2, .03), ('ec_plancia_blu', (72, 74, 78), 1.8, .05), ('ec_plastica', (166, 169, 168), 1.8, .05),
                   ('ec_rosso', (186, 32, 26), 3, .10), ('ec_parete', (146, 153, 160), 1.8, .03), ('ec_soffitto', (206, 204, 196), 1.0, .02), ('ec_volante', (84, 86, 88), 1.6, .07), ('ec_volante_c', (132, 135, 134), 1.6, .06), ('ec_tenda', (46, 48, 58), 3, .02), ('ec_targhetta_blu', (24, 124, 196), 3, .12), ('ec_lcd_nero', (14, 12, 12), 1, .12)): grana(n, c, a, g)
# floor of the saloon: dark, speckled, with fine ribs along the aisle; mat with bubbles at the driver's place and on the steps
yy, xx = np.mgrid[0:1024, 0:1024]; f = nz(1024, 1024, (80, 82, 86), 4, .7); sp = ndi.gaussian_filter((rng.random((1024, 1024)) > .992).astype(float), 1.1, mode='wrap'); f += (sp / sp.max() * 46)[..., None]; f += (np.sin(xx / 1024 * 2 * pi * 64) * 5)[..., None]; save(IM(f), 'ec_pavimento', .05)
py = 1024 / 48; px_ = 1024 / 42; r = np.full((1024, 1024), 9.0)
for dy in (0, 1): gx, gy = (xx + dy * px_ / 2) % px_ - px_ / 2, (yy + dy * py) % (2 * py) - py; r = np.minimum(r, np.hypot(gx, gy) / 8.6)
sh = np.clip(1 - r ** 4, 0, 1); dz_ = np.gradient(ndi.gaussian_filter(sh, 1.2, mode='wrap'), axis=0); f = nz(1024, 1024, (86, 89, 93), 3, .6) + (sh * 18 - dz_ * 190)[..., None]; save(IM(f), 'ec_tappeto', .06)
g = IM(nz(512, 922, (80, 82, 86), 4, .7)); d = ImageDraw.Draw(g)
for k, c, w in ((10, (146, 149, 152), 10), (19, (34, 35, 37), 5), (7, (196, 198, 200), 2)): d.rounded_rectangle([k, k, 511 - k, 921 - k], 46, outline=c, width=w)
for x, y in ((60, 60), (452, 60), (60, 862), (452, 862)): d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(150, 152, 155)); d.line([(x - 8, y), (x + 8, y)], fill=(50, 50, 52), width=4)
d.rounded_rectangle([196, 806, 316, 852], 18, fill=(38, 39, 41), outline=(150, 152, 155), width=5); save(g.resize((512, 1024), Image.LANCZOS), 'ec_botola_pav', .08)
# rack bottoms: slots in slanted rows between plain bands; v 0 = window side
g = IM(nz(1024, 512, (182, 181, 174), 2.5, .8)); m = Image.new('L', (2048, 1024)); d = ImageDraw.Draw(m)
for j in range(9):
    for i in range(-1, 28): x = i * 73.1 + (j % 2) * 36; y = 170 + j * 78; d.line([(x, y), (x + 44, y - 26)], fill=255, width=15); [d.ellipse([q - 7, w - 7, q + 7, w + 7], fill=255) for q, w in ((x, y), (x + 44, y - 26))]
m = np.asarray(m.resize((1024, 512), Image.LANCZOS), float)[..., None] / 255; f = np.asarray(g, float) * (1 - m) + m * 34; f += np.roll(m, 2, 0) * (1 - m) * 22; f[:14] *= .72; f[498:] *= .8; save(IM(f), 'ec_cappelliera', .03)
g = Image.new('RGB', (512, 256), (30, 31, 33)); d = ImageDraw.Draw(g); d.rectangle([0, 0, 511, 255], outline=(70, 72, 74), width=10)
for j in range(7): y = 24 + j * 31; d.rectangle([18, y, 493, y + 17], fill=(8, 8, 9)); d.line([(18, y + 19), (493, y + 19)], fill=(84, 86, 88), width=4)
for x in range(64, 500, 64): d.line([(x, 14), (x, 242)], fill=(44, 45, 47), width=7)
save(g, 'ec_bocchetta', .05)
# ------------------------------------------------------------------ cloth: charcoal with short coloured dashes (EuroClass of Cotral and SITA), driver's seat with stripes
def nube(n, s): a = ndi.gaussian_filter(rng.normal(0, 1, (n, n)), s, mode='wrap'); return (a - a.mean()) / a.std()
n = 1024; f = np.ones((n, n, 3)) * np.array([50., 52, 58]) + nube(n, 14)[..., None] * 4 + nube(n, 40)[..., None] * 3
g_ = Image.new('RGB', (n * 2, n * 2), (0, 0, 0)); m_ = Image.new('L', (n * 2, n * 2), 0); dg, dm = ImageDraw.Draw(g_), ImageDraw.Draw(m_)
PAL = [(52, 84, 150), (46, 70, 132), (146, 48, 58), (72, 128, 150), (100, 80, 128), (62, 100, 160)]
for k in range(380):
    x, y = rng.uniform(0, n * 2, 2); L = rng.uniform(48, 104); t = rng.uniform(22, 34); c = PAL[rng.integers(len(PAL))]; a_ = rng.normal(0, .25)
    for ox in (-n * 2, 0, n * 2):
        for oy in (-n * 2, 0, n * 2):
            q = [(x + ox + dx * cos(a_) - dy * sin(a_), y + oy + dx * sin(a_) + dy * cos(a_)) for dx, dy in ((-L / 2, -t / 2), (L / 2, -t / 2 * .7), (L / 2, t / 2 * .7), (-L / 2, t / 2))]; dg.polygon(q, fill=c); dm.polygon(q, fill=255)
g_ = ndi.gaussian_filter(np.asarray(g_.resize((n, n), Image.LANCZOS), float), (2.5, 2.5, 0), mode='wrap'); m_ = ndi.gaussian_filter(np.asarray(m_.resize((n, n), Image.LANCZOS), float), 2.5, mode='wrap')[..., None] / 255 * .8
m_ = m_ * (.75 + .25 * np.clip(nube(n, 3)[..., None], -1, 1)); f = f * (1 - m_) + g_ * m_ / np.maximum(m_, 1e-3) * m_
f += rng.normal(0, 5, (n, n, 1)) + 3 * np.sin(yy * 2 * pi / 8)[..., None]; save(IM(f), 'ec_sedile', .0)
f = np.ones((n, n, 1)) * np.array([64., 80, 146]); u = xx / n
for x0, x1, col in ((.270, .276, (232, 236, 238)), (.290, .318, (52, 146, 150)), (.318, .324, (232, 236, 238)), (.345, .395, (84, 170, 214)), (.395, .402, (232, 236, 238)), (.440, .470, (44, 138, 196)), (.470, .530, (222, 230, 236)), (.530, .560, (44, 138, 196)), (.598, .605, (232, 236, 238)), (.605, .655, (84, 170, 214)), (.676, .682, (232, 236, 238)), (.682, .710, (52, 146, 150)), (.724, .730, (232, 236, 238))): f[(u >= x0) & (u < x1)] = col
f = ndi.gaussian_filter(f, (0, 1.2, 0)) + rng.normal(0, 6, (n, n, 1)) + 4 * np.sin(yy * 2 * pi / 6)[..., None] + nube(n, 60)[..., None] * 3; save(IM(f), 'ec_sedile_aut', .0)
f = nz(64, 64, (26, 27, 30), 3); f[:, ::8] += 14; save(IM(f), 'ec_cintura', .03); f = nz(256, 256, (150, 146, 136), 3, .6); f[::16] -= 16; save(IM(f), 'ec_tendina', .0)
g = IM(nz(128, 128, (24, 24, 25), 2)); d = ImageDraw.Draw(g)
for y in range(4, 128, 16): d.line([(4, y + 7), (64, y), (123, y + 7)], fill=(66, 67, 69), width=5); d.line([(4, y + 11), (64, y + 4), (123, y + 11)], fill=(8, 8, 8), width=3)
save(g, 'ec_pedale', .05)
# ------------------------------------------------------------------ stickers and notices
B = lambda s: F('arialbd.ttf', s); A_ = lambda s: F('arial.ttf', s)
def ic(g, n, x, y, s, c): k = icona(n, int(s)); g.paste(Image.new('RGB', k.size, c), (int(x - s / 2), int(y - s / 2)), k)
g = Image.new('RGB', (1024, 512), (240, 240, 236)); d = ImageDraw.Draw(g)
d.rectangle([0, 0, 255, 255], fill=(0, 122, 72)); d.rounded_rectangle([8, 8, 247, 247], 12, outline='white', width=4); d.ellipse([150, 34, 182, 66], fill='white'); d.line([(160, 72), (128, 128)], fill='white', width=26); d.line([(158, 80), (196, 100), (214, 84)], fill='white', width=12, joint='curve'); d.line([(148, 84), (108, 84), (94, 108)], fill='white', width=12, joint='curve'); d.line([(130, 128), (160, 152), (148, 186)], fill='white', width=15, joint='curve'); d.line([(124, 126), (104, 158), (64, 160)], fill='white', width=15, joint='curve'); d.text((128, 218), 'USCITA DI EMERGENZA', fill='white', font=B(19), anchor='mm')
d.ellipse([278, 22, 490, 234], fill='white', outline=(200, 26, 30), width=22); d.rectangle([330, 96, 420, 190], outline=(20, 20, 22), width=10); d.ellipse([366, 60, 398, 92], fill=(20, 20, 22)); d.line([(382, 92), (382, 140), (446, 120)], fill=(20, 20, 22), width=13, joint='curve'); d.line([(316, 60), (452, 196)], fill=(200, 26, 30), width=18)
d.rectangle([512, 0, 767, 255], fill=(196, 28, 26)); d.multiline_text((640, 70), 'EMERGENZA', fill='white', font=B(38), anchor='mm'); d.multiline_text((640, 160), 'GIRARE LA MANOPOLA\nPER APRIRE LA PORTA', fill='white', font=B(20), anchor='mm', align='center', spacing=8); save(g, 'ec_targhette', .06)
g = Image.new('RGB', (1024, 1024), (236, 236, 230)); d = ImageDraw.Draw(g); d.text((256, 60), 'AVVISO AI VIAGGIATORI', fill=(20, 40, 110), font=B(36), anchor='mm'); d.line([(40, 92), (472, 92)], fill=(20, 40, 110), width=4)
for k, s in enumerate(('Salire muniti di biglietto e obliterarlo', 'subito alla macchinetta.', '', 'Prenotare la fermata con anticipo,', 'premendo il pulsante rosso.', '', 'Durante la marcia restare seduti', 'e allacciare le cinture dove presenti.', '', 'I bagagli non devono ingombrare', 'il corridoio e le uscite.', '', 'Cedere il posto a invalidi, anziani', 'e donne in attesa.', '', 'Vietato fumare a bordo.')): d.text((42, 130 + k * 46), s, fill=(34, 34, 38), font=A_(24.5))
d.text((256, 940), 'LA DIREZIONE', fill=(20, 40, 110), font=B(26), anchor='mm'); d.rectangle([512, 0, 1023, 511], fill=(24, 60, 140)); d.multiline_text((768, 256), 'NON PARLARE\nAL CONDUCENTE\nDURANTE\nLA MARCIA', fill='white', font=B(54), anchor='mm', align='center', spacing=16); save(g, 'ec_avvisi', .03)
for nm, ok in (('ec_obliteratrice', None), ('ec_obliteratrice_on', 0), ('ec_obliteratrice_ok', 1)):          # plain face, then only what glows: waiting, stamped
    g = Image.new('RGB', (256, 512), (226, 176, 22) if ok is None else (0, 0, 0)); d = ImageDraw.Draw(g)
    if ok is None: d.rounded_rectangle([34, 50, 222, 176], 12, fill=(16, 20, 18)); d.ellipse([106, 190, 150, 234], fill=(70, 44, 34)); d.rectangle([50, 270, 206, 302], fill=(10, 10, 10)); d.polygon([(128, 262), (104, 240), (152, 240)], fill=(30, 30, 30)); d.multiline_text((128, 390), 'OBLITERARE\nIL BIGLIETTO', fill=(30, 30, 30), font=B(30), anchor='mm', align='center')
    else: d.multiline_text((128, 113), 'VALIDATO\nGRAZIE' if ok else 'INSERIRE\nBIGLIETTO', fill=(110, 250, 130) if ok else (70, 180, 90), font=F('consolab.ttf', 32), anchor='mm', align='center'); d.ellipse([106, 190, 150, 234], fill=(60, 230, 90) if ok else (190, 40, 24))
    save(g, nm, .05 if ok is None else 1)
grana('ec_plafoniera_notte', (22, 48, 120), 1, 1, 64)
# ------------------------------------------------------------------ steering wheel marks, stalks, selector plate, heater sliders
def rilievo(im, m, d_=3, k=46):
    """embossed: light edge above left, dark edge below right"""
    m = np.asarray(m, float) / 255; h = ndi.gaussian_filter(m, 1.4); e = h - np.roll(np.roll(h, d_, 0), d_, 1); return IM(np.asarray(im, float) + e[..., None] * k * 2 + m[..., None] * 5)
g = IM(nz(1024, 336, (132, 135, 134), 1.6, .6)); q = loghi.iveco_flat(230, (255, 255, 255)); m = Image.new('L', g.size); m.paste(q.split()[-1], (512 - q.width // 2, 168 - q.height // 2)); save(rilievo(g, m, 4, 60), 'ec_stemma', .06)
g = Image.new('RGB', (128, 128), (84, 86, 88)); ic(g, 'clacson', 64, 64, 110, (206, 208, 206)); save(g, 'ec_clacson', .06)
g = Image.new('RGB', (512, 512), (150, 152, 154)); d = ImageDraw.Draw(g); d.rectangle([0, 256, 511, 383], fill=(30, 31, 33)); K_ = (36, 38, 40)
for n_, x in (('abbagl', 80), ('anabb', 200), ('frecce', 340)): ic(g, n_, x, 64, 100, K_)
for n_, x in (('tergi', 80), ('lava', 200)): ic(g, n_, x, 192, 100, K_)
for k, t_ in enumerate(('0', 'I', 'II', 'III')): d.text((300 + k * 56, 192), t_, fill=K_, font=B(44), anchor='mm')
ic(g, 'rallent', 80, 320, 100, (224, 224, 222)); [d.text((190 + k * 64, 320), str(k), fill=(224, 224, 222), font=B(50), anchor='mm') for k in range(5)]; save(g, 'ec_leve', .12)
g = IM(nz(552, 1024, (178, 181, 183), 2.5, .6)); d = ImageDraw.Draw(g); d.rounded_rectangle([8, 8, 543, 1015], 30, outline=(70, 72, 74), width=8); P = lambda v: 1024 * (1 - (v - .030) / .290)
d.text((90, P(.170)), '+', fill=(24, 25, 27), font=B(110), anchor='mm'); d.polygon([(462, P(.180)), (424, P(.160)), (500, P(.160))], fill=(24, 25, 27)); d.text((90, P(.062)), '–', fill=(24, 25, 27), font=B(110), anchor='mm'); d.polygon([(462, P(.052)), (424, P(.072)), (500, P(.072))], fill=(24, 25, 27)); d.text((276, P(.205)), 'AVS', fill=(24, 25, 27), font=B(64), anchor='mm'); d.rounded_rectangle([40, P(.292), 512, P(.244)], 24, fill=(40, 41, 43)); save(g.resize((512, 1024), Image.LANCZOS), 'ec_piastra', .14)
g = IM(nz(552, 1024, (178, 181, 183), 2.5, .6)); d = ImageDraw.Draw(g); d.rounded_rectangle([8, 8, 543, 1015], 30, outline=(70, 72, 74), width=8); d.rounded_rectangle([40, P(.292), 512, P(.244)], 24, fill=(40, 41, 43)); d.multiline_text((276, P(.190)), 'CAMBIO\nAUTOMATICO', fill=(24, 25, 27), font=B(58), anchor='mm', align='center', spacing=14)
d.rounded_rectangle([60, P(.150), 492, P(.055)], 20, outline=(110, 112, 114), width=5); d.multiline_text((276, P(.1025)), 'INSERIRE D O R\nA BUS FERMO CON\nIL FRENO PREMUTO', fill=(60, 62, 64), font=B(38), anchor='mm', align='center', spacing=16); save(g.resize((512, 1024), Image.LANCZOS), 'ec_piastra_aut', .14)
g = Image.new('RGB', (1024, 242), (52, 53, 55)); d = ImageDraw.Draw(g); X = lambda u: (u - .02) / .36 * 1024; Y = lambda v: 242 * (1 - (v - .030) / .085); d.rounded_rectangle([3, 3, 1020, 238], 14, outline=(26, 27, 28), width=5)
for v, n_ in ((.089, 'temp'), (.055, 'ventola')):
    d.rounded_rectangle([X(.070), Y(v) - 8, X(.322), Y(v) + 8], 8, fill=(8, 8, 9)); ic(g, n_, 70, Y(v), 72, (230, 230, 228))
    for k in range(9 if n_ == 'temp' else 5): x = X(.086 + .22 * k / (8 if n_ == 'temp' else 4)); c = (int(70 + 22 * k), 90, int(240 - 24 * k)) if n_ == 'temp' else (226, 226, 224); d.line([(x, Y(v) - 30), (x, Y(v) - 16)], fill=c, width=8); (n_ == 'ventola' or k % 4 == 0) and d.text((x, Y(v) + 30), str(16 + int(k * 1.5)) if n_ == 'temp' else str(k), fill=(226, 226, 224), font=B(26), anchor='mm')
save(g.resize((1024, 256), Image.LANCZOS), 'ec_riscald', .08)
# ------------------------------------------------------------------ check panel, monitor, clock
g = Image.new('RGB', (1024, 385), (34, 35, 37)); d = ImageDraw.Draw(g); d.rounded_rectangle([6, 6, 1017, 378], 18, outline=(84, 86, 88), width=6); d.rounded_rectangle([120, 34, 990, 176], 12, fill=(10, 10, 11), outline=(60, 61, 63), width=5); q = loghi.iveco_flat(44, (214, 216, 218)); g.paste(q, (390, 105 - q.height // 2), q); d.text((390 + q.width + 28, 106), 'Control', fill=(214, 216, 218), font=A_(48), anchor='lm')
for k, n_ in enumerate(('carburante', 'olio', 'acqua', 'lava', 'rallent')): x = 190 + k * 180; d.rounded_rectangle([x - 78, 206, x + 78, 352], 12, fill=(22, 23, 24), outline=(64, 66, 68), width=4); ic(g, n_, x, 264, 92, (206, 208, 208)); d.ellipse([x - 8, 322, x + 8, 338], fill=(60, 120, 70))
save(g.resize((1024, 384), Image.LANCZOS), 'ec_controllo', .08); grana('ec_lcd', (112, 124, 98), 1.5, .10, 64); grana('ec_lcd_on', (78, 100, 54), 1.0, 1, 64)
# ------------------------------------------------------------------ console face 0.60 x 0.272 m
CW, CH = I['console']; n, h = 2048, 1024; S_ = 2; g = IM(nz(n, h, (68, 69, 70), 2.2, .7)).resize((n * S_, h * S_), Image.BICUBIC); d = ImageDraw.Draw(g); X = lambda u: u / CW * n * S_; Y = lambda v: (1 - v / CH) * h * S_
def giunto(u0, v0, u1, v1): d.line([(X(u0), Y(v0)), (X(u1), Y(v1))], fill=(30, 31, 32), width=9); d.line([(X(u0) + 7, Y(v0) + 7), (X(u1) + 7, Y(v1) + 7)], fill=(124, 126, 127), width=4)
for q in ((.004, .2035, .455, .2035), (.004, .134, .596, .134), (.004, .074, .596, .074), (.152, .2035, .152, .270), (.311, .2035, .311, .270), (.455, .134, .455, .270), (.099, .134, .099, .2035), (.2255, .134, .2255, .2035), (.365, .134, .365, .2035), (.122, .004, .122, .134), (.300, .004, .300, .134)): giunto(*q)
for u in (.173, .2735, .301, .3285, .3855, .413, .4405): x0, x1, y0, y1 = X(u - .0105), X(u + .0105), Y(.168 + .0215), Y(.168 - .0215); d.rounded_rectangle([x0, y0, x1, y1], 14, fill=(44, 45, 47), outline=(26, 27, 28), width=6); d.line([(x0 + 16, (y0 + y1) / 2), (x1 - 16, (y0 + y1) / 2)], fill=(58, 59, 61), width=5)
d.rounded_rectangle([X(.135), Y(.066), X(.288), Y(.016)], 26, fill=(76, 78, 79), outline=(40, 41, 42), width=7); d.rounded_rectangle([X(.316), Y(.126), X(.585), Y(.084)], 20, fill=(80, 82, 83), outline=(54, 55, 56), width=6)
q = loghi.iveco_flat(96, (190, 193, 196)); g.paste(q, (int(X(.450) - q.width / 2), int(Y(.040) - q.height / 2)), q); save(g.resize((n, h), Image.LANCZOS), 'ec_plancia', .05)
# ------------------------------------------------------------------ instrument panel 0.795 x 0.235 m
IPW, IPH = I['ip']; n, h = 4096, 1024; MX = n * 2 / IPW; hh = int(IPH * MX); g = IM(nz(n, hh // 2, (102, 101, 101), 2.2, .7)).resize((n * 2, hh), Image.BICUBIC); d = ImageDraw.Draw(g); gl = Image.new('RGB', g.size); dl = ImageDraw.Draw(gl); X = lambda u: u * MX; Y = lambda v: hh - v * MX
def giunto(u0, v0, u1, v1): d.line([(X(u0), Y(v0)), (X(u1), Y(v1))], fill=(28, 29, 30), width=11); d.line([(X(u0) + 8, Y(v0) + 8), (X(u1) + 8, Y(v1) + 8)], fill=(122, 124, 125), width=4)
d.rectangle([X(.155), Y(.2345), X(.660), Y(.1765)], fill=(15, 16, 18))
for k in range(4): u = .155 + k * .12625; d.rounded_rectangle([X(u + .004), Y(.2325), X(u + .1225), Y(.1785)], 20, fill=(26, 28, 32), outline=(52, 54, 58), width=7)
for (u, v), nme in zip(I['lu'], I['lamps']): ic(g, SPIE[nme][0], X(u), Y(v), .019 * MX, (40, 42, 47))
for q in ((.155, 0, .155, .235), (.310, 0, .310, .1765), (.482, 0, .482, .1765), (.660, 0, .660, .235), (.155, .1765, .660, .1765), (.155, .012 - .006, .660, .006), (.004, .176, .155, .176), (.004, .068, .155, .068)): giunto(*q)
ang = {'speed': lambda v: -133 + .9 * v if v < 20 else -115 + 2.39 * (v - 20), 'rpm': lambda v: -125 + 4.2 * v if v < 5 else -104 + 9.2 * (v - 5), 'olio': lambda v: -105 + 21 * v, 'aria': lambda v: -105 + 17.5 * v, 'fuel': lambda v: -105 + 210 * v, 'temp': lambda v: -105 + 210 * (v - 40) / 80}
def dial(k):
    u, v, r = I['gauges'][k]; cx, cy, R = X(u), Y(v), r * MX; big = R > 400; m = Image.new('L', g.size); dm = ImageDraw.Draw(m); dm.ellipse([cx - R, cy - R, cx + R, cy + R], fill=255); dm.rectangle([0, cy + R * .80, n * 2, hh], fill=0); g.paste(Image.new('RGB', g.size, (26, 28, 31)), (0, 0), m)
    p = lambda a, q: (cx + R * q * sin(radians(a)), cy - R * q * cos(radians(a))); a = ang[k]; W_, G_ = (232, 234, 234), (96, 214, 140)
    def seg(x, q0, q1, c, w): d.line([p(a(x), q0), p(a(x), q1)], fill=c, width=w); dl.line([p(a(x), q0), p(a(x), q1)], fill=G_ if c == W_ else c, width=w)
    def arc(x0, x1, q, c, w): L = [p(a(x), q) for x in np.linspace(x0, x1, 80)]; d.line(L, fill=c, width=w, joint='curve'); dl.line(L, fill=c, width=w, joint='curve')
    def txt(s, x, y, hz, c=W_, b=True): f_ = (B if b else A_)(hz); d.text((x, y), s, fill=c, font=f_, anchor='mm'); dl.text((x, y), s, fill=G_, font=f_, anchor='mm')
    if k == 'speed':
        for x in range(20, 126, 5): seg(x, .955, .86 if x % 10 == 0 else .90, W_, 9 if x % 10 == 0 else 5)
        for x in range(20, 121, 20): txt(str(x), *p(a(x), .70), R * .155)
        for x in range(30, 121, 20): txt(str(x), *p(a(x), .74), R * .085)
        arc(20, 125, .965, W_, 4); txt('km/h', *p(-104, .42), R * .085); c = p(180, .46); rr = R * .20; d.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], fill=(12, 13, 15), outline=(206, 208, 208), width=7); [d.line([(c[0] + rr * .72 * sin(t), c[1] - rr * .72 * cos(t)), (c[0] + rr * .92 * sin(t), c[1] - rr * .92 * cos(t))], fill=W_, width=5) for t in np.arange(12) * pi / 6]; d.line([c, (c[0] + rr * .5, c[1] - rr * .2)], fill=W_, width=9); d.line([c, (c[0] - rr * .1, c[1] - rr * .78)], fill=W_, width=7)
        x, y = X(u), Y(.0145); d.rounded_rectangle([x - .034 * MX, y - .0062 * MX, x + .0165 * MX, y + .0062 * MX], 10, fill=(10, 10, 11), outline=(50, 51, 52), width=6); d.text((x - .009 * MX, y - .0100 * MX), 'km', fill=(214, 216, 216), font=A_(.0062 * MX), anchor='mm')
    elif k == 'rpm':
        arc(12, 20, .90, (40, 176, 112), 34); arc(5, 25, .965, W_, 4)
        for x in np.arange(5, 25.1, 1): seg(x, .955, .85 if x % 5 == 0 else .895, W_, 10 if x % 5 == 0 else 5)
        for x in np.arange(25, 30.1, .5): seg(x, .965, .84, (226, 48, 36), 12)
        for x in range(5, 31, 5): txt(str(x), *p(a(x), .70), R * .165)
        txt('RPM x100', cx, cy + R * .60, R * .10); q = loghi.iveco_flat(int(R * .10), (206, 208, 210)); g.paste(q, (int(cx - q.width / 2), int(cy - R * .42)), q); txt('ELECTRONIC', cx, cy + R * .42, R * .07, b=False)
    else:
        arc(*{'olio': (0, 10), 'aria': (0, 12), 'fuel': (0, 1), 'temp': (40, 120)}[k], .94, W_, 5); red, lab, pic = {'olio': ((0, 1), ((0, '0'), (5, '5'), (10, '10')), 'olio'), 'aria': ((0, 5.5), ((0, '0'), (6, '6'), (12, '12')), 'aria'), 'fuel': ((0, .12), ((0, '0'), (.5, '½'), (1, '1')), 'carburante'), 'temp': ((105, 120), ((40, '40'), (80, '80'), (120, '120')), 'acqua')}[k]; arc(*red, .84, (226, 48, 36), 26)
        for x in np.linspace(*{'olio': (0, 10), 'aria': (0, 12), 'fuel': (0, 1), 'temp': (40, 120)}[k], 9): seg(x, .93, .76, W_, 7)
        for x, s in lab: txt(s, *p(a(x), .52), R * .24)
        ic(g, pic, cx, cy + R * .46, R * .46, (200, 202, 202))
    e = R * 1.0; d.arc([cx - e, cy - e, cx + e, cy + e], 0, 360, fill=(14, 14, 15), width=8) if False else None
for k in I['gauges']: dial(k)
x, y = X(.2325), Y(.1615); d.ellipse([x - .006 * MX, y - .006 * MX, x + .006 * MX, y + .006 * MX], fill=(150, 152, 154), outline=(40, 41, 42), width=6); d.line([(x, y - .0035 * MX), (x, y + .0035 * MX)], fill=(20, 20, 21), width=14)
save(g.resize((n, h), Image.LANCZOS), 'ec_strumenti', .04); save(gl.resize((n, h), Image.LANCZOS), 'ec_strumenti_luce', 1)
# ------------------------------------------------------------------ warning lamps 8 x 4 (only the lit picture is drawn)
g = Image.new('RGB', (1024, 512), (26, 28, 32)); d = ImageDraw.Draw(g)
for k, (nme, (p_, c)) in enumerate(SPIE.items()): x, y = k % 8 * 128, k // 8 * 128; d.rectangle([x, y, x + 127, y + 127], fill=tuple(int(v * .16 + 8) for v in c)); ic(g, p_, x + 64, y + 64, 112, c)
save(g, 'ec_spie', .02)
# ------------------------------------------------------------------ rockers 16 x 4 tiles of 128 x 256: off, on (amber light), lit by the side lamps
def bil(st):
    g = Image.new('RGB', (2048, 1024), (36, 37, 39) if st < 2 else (0, 0, 0)); d = ImageDraw.Draw(g)
    for k, nm in enumerate(RN):
        x, y = k % 16 * 128, k // 16 * 256
        if st < 2: f = nz(128, 256, (118, 121, 124), 1.6, .5); f[:128] += np.linspace(18, 0, 128)[:, None, None]; f[128:] = nz(128, 128, (62, 64, 66), 1.4, .5); f[128:] -= np.linspace(0, 8, 128)[:, None, None]; f[:, :5] *= .55; f[:, -5:] *= .55; f[:5] *= .6; f[-5:] *= .6; f[125:131] *= .72; g.paste(IM(f), (x, y)); ic(g, ROCK[nm][0], x + 64, y + 190, 92, (238, 239, 236) if nm != 'hazard' else (236, 60, 44)); d.rounded_rectangle([x + 44, y + 20, x + 84, y + 34], 6, fill=(58, 42, 22))
        if st == 1: d.rounded_rectangle([x + 42, y + 18, x + 86, y + 36], 7, fill=(255, 176, 44))
    if st == 1: return g
    return g if st == 0 else g
def luce_b(on, simb):
    """what glows: the pictogram, and with the function on also its amber window"""
    g = Image.new('RGB', (2048, 1024)); d = ImageDraw.Draw(g)
    for k, nm in enumerate(RN):
        x, y = k % 16 * 128, k // 16 * 256; simb and ic(g, ROCK[nm][0], x + 64, y + 190, 92, ((255, 90, 60) if nm == 'hazard' else (255, 196, 110)) if on else (100, 190, 130))
        if on: d.rounded_rectangle([x + 42, y + 18, x + 86, y + 36], 7, fill=(255, 176, 44))
    return g
save(bil(0), 'ec_bilanciere', .06); [save(luce_b(q, p_), 'ec_bilanciere_' + n_, 1) for n_, q, p_ in (('led', 1, 0), ('luce', 0, 1), ('on', 1, 1))]
# ------------------------------------------------------------------ round buttons and keys 8 x 4
def tondi(on):
    g = Image.new('RGB', (1024, 512), (26, 27, 29) if not on else (0, 0, 0)); d = ImageDraw.Draw(g)
    for k, t in enumerate(TONDI):
        x, y = k % 8 * 128, k // 8 * 128; cx, cy = x + 64, y + 64; e = lambda r, c: d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
        if t in ('porta1', 'porta2'): (e(62, (44, 45, 47)), e(46, (150, 24, 24)), e(38, (176, 30, 28))) if not on else (e(46, (255, 60, 40)), e(38, (214, 34, 26))); ic(g, t, cx, cy, 68, (245, 240, 236))
        elif t in 'DNR': (e(62, (70, 72, 75)), e(52, (46, 48, 50))) if not on else e(52, (206, 120, 24)); d.text((cx, cy + 2), t, fill=(240, 240, 238) if not on else (255, 250, 236), font=B(78), anchor='mm')
        elif t == 'fungo': e(64, (196, 34, 28)); e(48, (212, 44, 36)); [d.polygon([(cx + 34 * cos(a) , cy + 34 * sin(a)), (cx + 24 * cos(a + .42), cy + 24 * sin(a + .42)), (cx + 44 * cos(a + .42), cy + 44 * sin(a + .42))], fill=(250, 236, 232)) for a in (0, 2 * pi / 3, 4 * pi / 3)]
        elif t == 'orologio': e(62, (120, 122, 124))
        elif len(t) and (t.isdigit() or t in ('LINEA', 'PERC.', 'DEST.', 'C', 'OK', 'FERM.')):
            c = (204, 206, 204) if t.isdigit() else (170, 40, 36) if t == 'C' else (36, 124, 62) if t == 'OK' else (52, 88, 150); c = tuple(int(v * (.34 if on else 1)) for v in c); d.rounded_rectangle([x + 4, y + 4, x + 123, y + 123], 16, fill=tuple(int(v * .6) for v in c)); d.rounded_rectangle([x + 9, y + 7, x + 118, y + 114], 13, fill=c); d.text((cx, cy - 3), t, fill=((20, 20, 22) if t.isdigit() else (246, 246, 244)) if not on else (255, 252, 240), font=B(70 if len(t) < 3 else 32), anchor='mm')
    return g
save(tondi(0), 'ec_tondi', .07); save(tondi(1), 'ec_tondi_on', 1)
for n_ in ('ec_strumenti', 'ec_plancia', 'ec_bilanciere', 'ec_tondi', 'ec_sedile', 'ec_sedile_aut', 'ec_tappeto', 'ec_cappelliera', 'ec_piastra', 'ec_riscald', 'ec_controllo', 'ec_leve', 'ec_targhette', 'ec_avvisi'): Image.open(f'{T}/{n_}.dds').convert('RGB').save(f'prev_{n_[3:]}.png')
