"""Shared helpers of the texture generators."""
import sys, os, json, numpy as np
from math import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
BUS = sys.argv[1]; FONTS = sys.argv[2]; T = BUS + '/Texture'; os.makedirs(T + '/Livree', exist_ok=True); os.makedirs(FONTS, exist_ok=True)
I = json.load(open(sys.argv[3] if len(sys.argv) > 3 else 'info.json')); rng = np.random.default_rng(7); WF = 'C:/Windows/Fonts/'
F = lambda n, s: ImageFont.truetype(WF + n, int(s))
def bc3(im):
    """DXT5 blocks of one picture. Colour ends lie on the main axis of each block, so thin dark lines survive in the reduced copies"""
    from concurrent.futures import ThreadPoolExecutor
    a = np.asarray(im.convert('RGBA')); h, w = a.shape[:2]; a = np.pad(a, ((0, -h % 4), (0, -w % 4), (0, 0)), 'edge'); h, w = a.shape[:2]
    B = a.reshape(h // 4, 4, w // 4, 4, 4).transpose(0, 2, 1, 3, 4).reshape(-1, 16, 4)
    def part(k):
        b = B[k:k + 32768]; P = b[..., :3].astype(np.float32); mn = P.mean(1, keepdims=True); D = P - mn; C = np.einsum('nij,nik->njk', D, D)
        v = C[np.arange(len(b)), np.argmax(np.einsum('njj->nj', C), 1)] + 1e-6
        for _ in range(5): v = np.einsum('njk,nk->nj', C, v) + 1e-9; v /= np.abs(v).max(1, keepdims=True)
        v /= np.linalg.norm(v, axis=1, keepdims=True); t = np.einsum('nij,nj->ni', D, v)
        e = [np.rint(np.clip(mn[:, 0] + v * q[:, None], 0, 255) * (np.array([31, 63, 31], np.float32) / 255)).astype(np.uint32) for q in (t.max(1), t.min(1))]
        c0, c1 = [(x[:, 0] << 11 | x[:, 1] << 5 | x[:, 2]) for x in e]; g = [np.stack([x[:, 0] << 3 | x[:, 0] >> 2, x[:, 1] << 2 | x[:, 1] >> 4, x[:, 2] << 3 | x[:, 2] >> 2], 1).astype(np.float32) for x in e]
        pal = np.stack([g[0], g[1], (2 * g[0] + g[1]) / 3, (g[0] + 2 * g[1]) / 3], 1); ix = ((P[:, :, None] - pal[:, None]) ** 2).sum(-1).argmin(-1).astype(np.uint32)
        s = c0 < c1; c0, c1 = np.where(s, c1, c0), np.where(s, c0, c1); ix = np.where(s[:, None], ix ^ 1, ix)          # larger end first, as every reader expects
        A = b[..., 3].astype(np.int32); hi, lo = A.max(1), A.min(1); q = np.rint((hi[:, None] - A) * 7 / np.maximum(hi - lo, 1)[:, None]).astype(np.uint64); q = np.where(q == 0, 0, np.where(q == 7, 1, q + 1)).astype(np.uint64)
        o = np.zeros((len(b), 2), np.uint64); sh = np.arange(16, dtype=np.uint64); o[:, 0] = hi.astype(np.uint64) | lo.astype(np.uint64) << np.uint64(8) | (q << (sh * np.uint64(3) + np.uint64(16))).sum(1, dtype=np.uint64)
        o[:, 1] = c0.astype(np.uint64) | c1.astype(np.uint64) << np.uint64(16) | (ix.astype(np.uint64) << (sh * np.uint64(2) + np.uint64(32))).sum(1, dtype=np.uint64); return o.tobytes()
    with ThreadPoolExecutor(3) as ex: return b''.join(ex.map(part, range(0, len(B), 32768)))
def dds(im, path):
    """DXT5 with a full mip chain"""
    import io, struct
    lv = []; m = im
    while True:
        b = io.BytesIO()
        if m is im: Image.new('RGBA', m.size).save(b, 'DDS', pixel_format='DXT5')          # only for its header
        lv.append(b.getvalue()[:128].ljust(128, b'\0') + bc3(m))
        if max(m.size) <= 4: break
        z_ = (max(1, m.width // 2), max(1, m.height // 2)); m = Image.merge('RGBA', [b_.resize(z_, Image.BOX) for b_ in m.convert('RGBA').split()])   # channel by channel: colour must not be weighted by alpha
    h = bytearray(lv[0][:128]); struct.pack_into('<I', h, 8, struct.unpack_from('<I', h, 8)[0] | 0x20000); struct.pack_into('<I', h, 28, len(lv)); struct.pack_into('<I', h, 108, 0x401008)
    open(path, 'wb').write(bytes(h) + b''.join(x[128:] for x in lv))
def save(im, n, a=None):
    im = im.convert('RGBA')
    if a is not None: im.putalpha(a if isinstance(a, Image.Image) else Image.new('L', im.size, int(a * 255)))
    dds(im, f'{T}/{n}.dds')
def noise(w, h, base, amp, blur=0, a=1.0):
    n = rng.normal(0, 1, (h, w)); im = Image.fromarray(np.uint8(np.clip(128 + 40 * n, 0, 255)))
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    n = (np.asarray(im, float) - np.asarray(im, float).mean()); n /= max(n.std(), 1e-6)
    return Image.fromarray(np.uint8(np.clip(np.array(base)[None, None] + n[..., None] * amp, 0, 255)))
