"""(run it from the sorgenti folder: python strumenti/vista.py out.png)  Quick look at the model without the game: flat-shaded views of the outside meshes. vista.py out.png [views]"""
import sys, os, numpy as np; sys.path.insert(0, os.getcwd())
from PIL import Image, ImageDraw
out = sys.argv[1]; views = sys.argv[2].split(',') if len(sys.argv) > 2 else ['R', 'L', 'F', 'B', 'FR', 'BL']
src = open('model.py', encoding='utf-8').read(); i = src.index("# ---------------------------------------------------------------- write")
sys.argv = ['model.py', os.path.join(os.environ.get('TEMP', '.'), 'ec_vista')]
ns = {'__file__': os.path.abspath('model.py'), '__name__': 'x'}; exec(compile(src[:i], 'model.py', 'exec'), ns)
MS = ns['MS']; Z0 = ns['Z0']
SHOW = ('carrozzeria', 'vetri_est', 'parabrezza_est', 'finestrino_est', 'esterni', 'porta_1', 'porta_2', 'porta_1_vetro', 'porta_2_vetro', 'targa', 'specchio_sx', 'specchio_dx', 'vani')
COL = {'ec_livrea.dds': (70, 140, 222), 'ec_vetro.dds': (38, 48, 58), 'ec_vetro_ant.dds': (38, 48, 58), 'ec_fari_ant.dds': (215, 215, 205), 'ec_fari.dds': (190, 40, 30), 'ec_targa.dds': (240, 240, 240), 'ec_griglia.dds': (40, 40, 40), 'ec_cerchio.dds': (170, 170, 175), 'ec_gomma.dds': (28, 28, 28)}
tri = []
for n, m in MS.items():
    if not m.V or not (n in SHOW or n.startswith(('ruota_', 'sportello_', 'tergi_', 'wiperblade_'))): continue
    V = np.vstack(m.V)[:, :3].copy(); T = np.vstack(m.T)
    if not n.startswith('ruota'): V[:, 2] += 0
    for t in T:
        mat = m.mats[t[3]]
        if 'pioggia' in mat or mat.endswith('_int.dds') or 'reflexion' in mat: c = (120, 130, 140) if 'reflexion' in mat else None
        else: c = COL.get(mat, (25, 25, 27) if any(k in mat for k in ('nero', 'plastica', 'gomma')) else (130, 130, 130))
        if c: tri.append((V[t[0]], V[t[1]], V[t[2]], c))
P = np.array([[a, b, c] for a, b, c, _ in tri]); CC = np.array([c for *_, c in tri], float)
Nn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); Nn /= np.maximum(np.linalg.norm(Nn, axis=1, keepdims=True), 1e-12)
L = np.array([.4, -.5, .75]); L /= np.linalg.norm(L)
def view(k, w=1400, h=520):
    yaw = {'R': 90, 'L': -90, 'F': 180, 'B': 0, 'FR': 135, 'BL': -45, 'FL': -135, 'BR': 45}[k]; persp = len(k) == 2
    d = np.array([-np.sin(np.radians(yaw)), np.cos(np.radians(yaw)), 0.0])   # view direction
    if persp: d = d + np.array([0, 0, -.12]); d /= np.linalg.norm(d)
    r = np.cross(d, [0, 0, 1.0]); r /= np.linalg.norm(r); u = np.cross(r, d)
    C = np.array([0, 0, 1.5]) - d * (22 if persp else 50); X = P - C
    xs, yz, zd = X @ r, X @ u, X @ d
    if persp: fx = 1.0 / zd; xs, yz = xs * fx, yz * fx
    vis = (Nn @ -d) > -0.05 if not persp else np.ones(len(P), bool)
    pts = np.stack([xs, yz], -1); lo, hi = pts.reshape(-1, 2).min(0), pts.reshape(-1, 2).max(0); s = min((w - 40) / (hi[0] - lo[0]), (h - 40) / (hi[1] - lo[1]))
    im = Image.new('RGB', (w, h), (235, 235, 235)); dr = ImageDraw.Draw(im)
    sh = np.clip(.45 + .55 * np.abs(Nn @ L), 0, 1); depth = zd.mean(1); order = np.argsort(-depth)
    for i in order:
        if not vis[i]: continue
        q = [((pp[0] - lo[0]) * s + 20, h - 20 - (pp[1] - lo[1]) * s) for pp in pts[i]]; c = tuple(int(v) for v in CC[i] * sh[i]); dr.polygon(q, fill=c)
    return im, s
ims = [view(k)[0] for k in views]; Wd = max(i.width for i in ims); out_im = Image.new('RGB', (Wd, sum(i.height for i in ims)), 'white'); y = 0
for i in ims: out_im.paste(i, (0, y)); y += i.height
out_im.save(out); print('ok', out)
