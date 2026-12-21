"""Pictograms of switches and warning lamps, drawn with lines in the manner of the ISO 2575 symbols (own drawings)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from math import *
import functools
WF = 'C:/Windows/Fonts/'; Q = 512
@functools.lru_cache(None)
def icona(n, size=128):
    im = Image.new('L', (Q, Q)); d = ImageDraw.Draw(im); W = 30
    X = lambda p: [(Q / 2 + x * 2.2, Q / 2 + y * 2.2) for x, y in p]                # drawing square -100..100, y down
    def L(*p, w=W, c=255): q = X(p); d.line(q, fill=c, width=w, joint='curve'); [d.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=c) for x, y in q]
    def P(*p, c=255): d.polygon(X(p), fill=c)
    def O(x, y, r, w=W, c=255, f=None, a=None, b=None, ry=None):
        (x0, y0), (x1, y1) = X([(x - r, y - (ry or r)), (x + r, y + (ry or r))])
        if a is None: d.ellipse([x0, y0, x1, y1], outline=c if w else None, width=w, fill=f)
        else: d.arc([x0, y0, x1, y1], a, b, fill=c, width=w)
    def R(x0, y0, x1, y1, r=10, w=W, f=None, c=255): (a, b), (e, g) = X([(x0, y0), (x1, y1)]); d.rounded_rectangle([a, b, e, g], r * 2.2, outline=c if w else None, width=w, fill=f)
    def T(s, y=0, h=90, x=0, c=255): d.text((Q / 2 + x * 2.2, Q / 2 + y * 2.2), s, fill=c, font=ImageFont.truetype(WF + 'arialbd.ttf', int(h * 2.2)), anchor='mm')
    lamp = lambda sx=1, x=0: (O(x, 0, 48, a=-90 if sx > 0 else 90, b=90 if sx > 0 else 270), L((x, -48), (x, 48)))
    bus = lambda: (R(-84, -56, 84, 44, 14), O(-48, 50, 17, 0, f=255), O(48, 50, 17, 0, f=255))
    if n in ('freccia_sx', 'freccia_dx'): s = -1 if n[-2:] == 'sx' else 1; P((s * 92, 0), (s * 4, -72), (s * 4, -30), (-s * 84, -30), (-s * 84, 30), (s * 4, 30), (s * 4, 72))
    elif n == 'abbagl': lamp(1, 10); [L((-90, y), (-14, y), w=26) for y in (-48, -16, 16, 48)]
    elif n == 'anabb': lamp(1, 10); [L((-88, y + 26), (-14, y), w=26) for y in (-48, -16, 16, 48)]
    elif n == 'posizione': lamp(1, 22); O(-22, 0, 40, a=90, b=270); L((-22, -40), (-22, 40)); [(L((70, y * .6), (94, y), w=20), L((-70, y * .6), (-94, y), w=20)) for y in (-44, 0, 44)]
    elif n == 'nebbia': lamp(-1, -8); [L((14, y), (90, y), w=22) for y in (-44, 0, 44)]; L(*[(52 + 10 * sin(t / 4), t) for t in range(-72, 73, 6)], w=20)
    elif n == 'batteria': R(-86, -44, 86, 62, 8); L((-52, -62), (-52, -44), w=40); L((52, -62), (52, -44), w=40); L((-64, 8), (-28, 8), w=22); L((28, 8), (64, 8), w=22); L((46, -10), (46, 26), w=22)
    elif n == 'olio': P((-60, -14), (30, -14), (92, -44), (40, 46), (-60, 46)); L((-60, -6), (-92, -30), w=26); L((-30, -14), (-30, -40), w=20); L((-48, -40), (-12, -40), w=20); O(92, 22, 12, 0, f=255)
    elif n == 'acqua': L((0, -84), (0, 22), w=34); O(0, 30, 24, 0, f=255); [L((6, y), (36, y), w=18) for y in (-70, -42, -14)]; [L(*[(s * 30 + s * t, 62 + 9 * sin(t / 9)) for t in range(0, 62, 4)], w=18) for s in (-1, 1)]; L(*[(t, 86 + 9 * sin(t / 9)) for t in range(-60, 61, 4)], w=18)
    elif n == 'carburante': R(-62, -80, 22, 78, 8); L((-76, 82), (36, 82), w=26); R(-42, -58, 2, -18, 4, 0, 255); L((22, 8), (48, 8), (48, 48), (74, 48), (74, -30), (46, -62), w=20)
    elif n == 'freno': O(0, 0, 50); O(0, 0, 84, a=130, b=230, w=26); O(0, 0, 84, a=-50, b=50, w=26); T('P', 2, 76)
    elif n == 'freno_ferm': O(0, 0, 50); O(0, 0, 84, a=130, b=230, w=26); O(0, 0, 84, a=-50, b=50, w=26); T('H', 2, 66)
    elif n == 'stop': T('STOP', 0, 74)
    elif n == 'abs': O(0, 0, 60, w=24); O(0, 0, 88, a=130, b=230, w=20); O(0, 0, 88, a=-50, b=50, w=20); T('ABS', 2, 46)
    elif n == 'aria': O(0, 0, 50); O(0, 0, 84, a=130, b=230, w=26); O(0, 0, 84, a=-50, b=50, w=26); L((0, -24), (0, 6), w=26); O(0, 26, 7, 0, f=255)
    elif n == 'preris': L((-92, 20), (-66, 20), w=24); [O(x, 0, 24, a=160, b=380, w=24) for x in (-42, 0, 42)]; L((66, 20), (92, 20), w=24)
    elif n == 'retro': T('R', 0, 170)
    elif n == 'rallent': O(0, 0, 46, w=26); O(0, 0, 14, 0, f=255); [L((-92, y), (-58 + abs(y) * .2, y), w=20) for y in (-34, 0, 34)]; [P((88, y), (60, y - 14), (60, y + 14)) for y in (-34, 0, 34)]
    elif n == 'cambio': O(0, 0, 44, w=28); [L((58 * cos(radians(a)), 58 * sin(radians(a))), (74 * cos(radians(a)), 74 * sin(radians(a))), w=34) for a in range(0, 360, 45)]; L((0, -20), (0, 6), w=22); O(0, 22, 7, 0, f=255)
    elif n == 'hazard': L((0, -78), (86, 68), (-86, 68), (0, -78), w=30); L((0, -24), (40, 46), (-40, 46), (0, -24), w=20)
    elif n in ('porta1', 'porta2'):
        bus(); x = 54 if n == 'porta1' else -8; R(x - 16, -36, x + 16, 44, 3, 0, 255); L((x - 30, 82), (x + 30, 82), w=1)
        P((x - 26, 66), (x - 50, 82), (x - 26, 98)); P((x + 26, 66), (x + 50, 82), (x + 26, 98)); L((x - 26, 82), (x + 26, 82), w=14); [L((q, -22), (q + 22, -22), w=22) for q in ((-66, -38, -10) if n == 'porta1' else (-66, 26, 50))]
    elif n == 'fermata': P((-74, 66), (-50, 40), (-50, -8), (-34, -46), (-8, -56), (-8, -76), (8, -76), (8, -56), (34, -46), (50, -8), (50, 40), (74, 66)); O(0, 78, 15, 0, f=255)
    elif n == 'botola': L((-90, 58), (90, 58)); L((-74, 24), (66, -40), w=34); L((20, 40), (20, 2), w=18); P((20, -2), (6, 18), (34, 18)); L((84, 30), (84, -30), w=16); P((84, -44), (70, -22), (98, -22))
    elif n == 'emergenza': T('!', 4, 190)
    elif n == 'luce_aut': O(-20, -54, 22, 0, f=255); P((-52, -26), (12, -26), (12, 40), (64, 40), (64, 82), (-52, 82)); [L((x, -84), (x - 14 + i * 14, -58), w=14) for i, x in enumerate((44, 60, 76))]; L((36, -92), (84, -92), w=20)
    elif n == 'specchi': R(-44, -84, 44, 30, 18); [L(*[(x + 8 * sin(t / 7), t) for t in range(-62, 10, 5)], w=16) for x in (-20, 0, 20)]; L((0, 30), (0, 60), (60, 78))
    elif n == 'provaspie': O(0, 0, 52); L((-36, -36), (36, 36), w=24); L((-36, 36), (36, -36), w=24)
    elif n == 'display': bus(); R(-62, -40, 62, -10, 3, 0, 255)
    elif n == 'gradini': L((-90, -26), (-34, -26), (-34, 24), (22, 24), (22, 74), (88, 74)); [L((34 + i * 18, -78), (22 + i * 22, -40), w=16) for i in range(3)]; L((20, -90), (84, -90), w=22)
    elif n == 'clima': [L((-84 * cos(a), -84 * sin(a)), (84 * cos(a), 84 * sin(a)), w=20) for a in (0, pi / 3, 2 * pi / 3)]; [L((50 * cos(a) + 22 * cos(a + s), 50 * sin(a) + 22 * sin(a + s)), (50 * cos(a), 50 * sin(a)), w=16) for a in [k * pi / 3 for k in range(6)] for s in (.9, -.9)]
    elif n == 'riscald': [L(*[(x + 14 * sin(t / 15), t) for t in range(-70, 46, 5)], w=24) for x in (-46, 0, 46)]; L((-80, 78), (80, 78))
    elif n == 'avviso': P((-74, -24), (-34, -24), (14, -66), (14, 66), (-34, 24), (-74, 24)); [O(14, 0, r, a=-48, b=48, w=22) for r in (40, 72)]
    elif n == 'salone': O(0, -28, 40, 0, f=255); P((-40, -28), (40, -28), (20, 22), (-20, 22)); L((-18, 40), (18, 40), w=20); [L((58 * cos(radians(a)), -28 + 58 * sin(radians(a))), (86 * cos(radians(a)), -28 + 86 * sin(radians(a))), w=16) for a in (-170, -135, -90, -45, -10)]
    elif n == 'notte': O(-6, 0, 74, 0, f=255); O(28, -14, 62, 0, f=0)
    elif n == 'tendina': L((-84, -74), (84, -74), w=40); R(-68, -74, 68, 16, 2, 22); [L((-52, y), (52, y), w=10) for y in (-40, -22, -4)]; L((0, 26), (0, 60), w=18); P((0, 90), (-20, 58), (20, 58))
    elif n == 'finestrino': R(-84, -58, 84, 62, 8); L((6, -58), (6, 62), w=18); L((-22, 2), (-60, 2), w=16); P((-72, 2), (-46, -16), (-46, 20)); L((40, -14), (40, 18), w=18)
    elif n == 'ventola': [(O(0 + 38 * cos(a), 38 * sin(a), 32, 0, f=255)) for a in (0, pi / 2, pi, 3 * pi / 2)]; O(0, 0, 16, 0, f=0)
    elif n == 'temp': L((0, -84), (0, 40), w=40); O(0, 52, 34, 0, f=255); [L((30, y), (58, y), w=16) for y in (-70, -40, -10)]
    elif n == 'tergi': P((-92, -40), (-50, -66), (0, -74), (50, -66), (92, -40), (40, 50), (-40, 50)); P((-74, -34), (-40, -52), (0, -58), (40, -52), (74, -34), (34, 36), (-34, 36), c=0); L((4, 40), (-44, -34), w=20); O(4, 44, 12, 0, f=255)
    elif n == 'lava': P((-92, 0), (-50, -20), (0, -26), (50, -20), (92, 0), (40, 72), (-40, 72)); P((-70, 6), (-40, -6), (0, -12), (40, -6), (70, 6), (32, 58), (-32, 58), c=0); [L((0, -40), (s * 46, -76), w=16) for s in (-1, 0, 1)]
    elif n == 'clacson': P((-84, -14), (-10, -14), (64, -58), (64, 58), (-10, 14), (-84, 14)); O(-84, 0, 20, w=16)
    elif n == 'frecce': P((-96, 0), (-44, -40), (-44, 40)); P((96, 0), (44, -40), (44, 40)); L((-44, 0), (-18, 0), w=34); L((44, 0), (18, 0), w=34)
    else: T(n, 0, 90)
    return im.resize((size, size), Image.LANCZOS)
if __name__ == '__main__':
    from comandi import *
    L_ = sorted({v[0] for v in ROCK.values()} | {v[0] for v in SPIE.values()} | {'ventola', 'temp', 'tergi', 'lava', 'clacson', 'frecce'}); s = Image.new('L', (10 * 110, (len(L_) + 9) // 10 * 110), 30)
    for k, n in enumerate(L_): s.paste(icona(n, 96), (k % 10 * 110 + 7, k // 10 * 110 + 7))
    s.save('prev_icone.png'); print(L_)
