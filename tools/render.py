"""Ve anh chu nen mau kieu bai nen mau cua Facebook. Khung ngang 1080x750 (~1.44:1), chu dam Open Sans ExtraBold, can giua, do dac 100%.
12 bo nen: 1-6 pastel co mang tron o goc (kieu Tin giao duc Ha Noi), 7-12 nen mac dinh cua Facebook (song mau, xanh tim, tim hong, tim, hoang hon, do tim).
Dung: python3 tools/render.py "Noi dung" "" "" 2026-11/20261128-1200.png 7      (so cuoi = 1..12)
  Ban cu 4 tham so (co ma mau #1E88E5...) van chay, tu doi sang bo pastel 1-6.
"""
import os, sys
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

def _hex(c): return np.array([int(c[i:i+2],16) for i in (1,3,5)], dtype=np.float32)
def _ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t*t*(3-2*t)
def _grid(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); return x/w, y/h
def _img(a): return Image.fromarray(np.clip(a,0,255).astype(np.uint8), "RGB")

def lin(w, h, stops, angle_deg):
    """Gradient tuyen tinh theo goc, stops=[(pos,hex),...]"""
    u, v = _grid(w, h)
    a = math.radians(angle_deg); t = (u-0.5)*math.cos(a) + (v-0.5)*math.sin(a)
    t = (t - t.min()) / (t.max() - t.min())
    out = np.zeros((h, w, 3), np.float32)
    for (p0,c0),(p1,c1) in zip(stops, stops[1:]):
        m = _ss(p0, p1, t)[..., None]; seg = _hex(c0)*(1-m) + _hex(c1)*m
        sel = ((t >= p0) & (t <= p1))[..., None]; out = np.where(sel, seg, out)
    out = np.where((t < stops[0][0])[..., None], _hex(stops[0][1]), out)
    out = np.where((t > stops[-1][0])[..., None], _hex(stops[-1][1]), out)
    return _img(out)

def waves(w, h):
    u, v = _grid(w, h)
    y1 = 0.30 + 0.13*np.sin(2*np.pi*(u*0.75+0.05))
    y2 = 0.66 + 0.10*np.sin(2*np.pi*(u*0.85+0.35))
    top = _hex("#FF6F61")[None,None,:]*(1-_ss(0.35,0.95,u))[...,None] + _hex("#B9B3CC")[None,None,:]*_ss(0.35,0.95,u)[...,None]
    mid = _hex("#FF9560")[None,None,:]*(1-_ss(0.1,0.8,u))[...,None] + _hex("#FFD93D")[None,None,:]*_ss(0.1,0.8,u)[...,None]
    bot = _hex("#FF8F7A")[None,None,:]*(1-_ss(0.0,0.45,u))[...,None] + _hex("#77DCD8")[None,None,:]*_ss(0.0,0.45,u)[...,None]
    m1 = _ss(-0.08, 0.08, v - y1)[..., None]; m2 = _ss(-0.10, 0.10, v - y2)[..., None]
    out = top*(1-m1) + mid*m1; out = out*(1-m2) + bot*m2
    return _img(out)

def periwinkle(w, h):
    im = Image.new("RGB", (w, h), "#C2C5F5"); d = ImageDraw.Draw(im); L = "#D8DAFF"
    for b in [(-0.30,-0.50,0.40,0.34),(0.44,-0.55,1.04,0.26),(-0.34,0.44,0.38,1.30),(0.50,0.46,1.25,1.40),(0.92,0.10,1.30,0.36)]:
        d.ellipse([b[0]*w, b[1]*h, b[2]*w, b[3]*h], fill=L)
    return im

def _heart_mask(px):
    s = px*4; m = Image.new("L", (s, s), 0); d = ImageDraw.Draw(m)
    pts = []
    for i in range(361):
        t = math.radians(i)
        x = 16*math.sin(t)**3; y = -(13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t))
        pts.append((s/2 + x*s/36, s/2 + (y+1.5)*s/36))
    d.polygon(pts, fill=255)
    return m.resize((px, px), Image.LANCZOS)

def _paste(base, layer, pos):
    x, y = pos; lw, lh = layer.size
    sx, sy = max(0, -x), max(0, -y); ex, ey = min(lw, base.width - x), min(lh, base.height - y)
    if ex <= sx or ey <= sy: return
    base.alpha_composite(layer.crop((sx, sy, ex, ey)), (x+sx, y+sy))

def hearts(w, h):
    base = Image.new("RGBA", (w, h), "#EEDDE0")
    spec = [(0.07,0.12,0.36,-18,1.5),(0.22,0.17,0.17,-10,0),(0.67,0.15,0.13,8,1.5),(0.88,0.30,0.26,12,0),
            (0.05,0.93,0.24,-14,2.5),(0.50,1.00,0.18,0,3),(0.92,0.96,0.28,14,0.5),(0.12,0.58,0.10,0,4)]
    for cx, cy, size, rot, blur in spec:
        px = int(size*w); m0 = _heart_mask(px).rotate(rot, expand=True, resample=Image.BICUBIC)
        pad = int(px*0.5); mw, mh = m0.size[0]+2*pad, m0.size[1]+2*pad
        m = Image.new("L", (mw, mh), 0); m.paste(m0, (pad, pad))
        gx, gy = np.meshgrid(np.linspace(-1,1,mw), np.linspace(-1,1,mh))
        k = np.clip(np.sqrt((gx+0.30)**2 + (gy+0.40)**2)/1.5, 0, 1)[..., None]
        col = _hex("#FFC9D2")*(1-k) + _hex("#EE8CA0")*k
        layer = Image.fromarray(np.dstack([col, np.full((mh,mw),255,np.float32)]).astype(np.uint8), "RGBA")
        sh = Image.new("RGBA", (mw, mh), (190,110,125,255))
        shm = m.point(lambda a: int(a*0.35)).filter(ImageFilter.GaussianBlur(px*0.08))
        sh.putalpha(shm)
        if blur:
            r = blur*w/540; m = m.filter(ImageFilter.GaussianBlur(r)); sh.putalpha(shm.filter(ImageFilter.GaussianBlur(r)))
        layer.putalpha(m)
        pos = (int(cx*w - mw/2), int(cy*h - mh/2))
        base.alpha_composite(sh, (0,0), (0,0)) if False else None
        _paste(base, sh, (pos[0]+int(px*0.03), pos[1]+int(px*0.06)))
        _paste(base, layer, pos)
    return base.convert("RGB")


FONT = "/usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf"
if not os.path.exists(FONT):
    FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "OpenSans-ExtraBold.ttf")
W, H, S = 1080, 750, 2
OLD = ["#1E88E5", "#00897B", "#8E24AA", "#E53935", "#FB8C00", "#43A047"]
PASTEL = [
    ("#FDEEE2", "#E4DDF7", "#FFC53D", "#C4EBDD", "#FAD3D9"),
    ("#E8F5EF", "#FFE08A", "#D9D2F2", "#FAD0C4", "#BFDDF7"),
    ("#EEE9FA", "#FAD3D9", "#BFDDF7", "#FFE08A", "#C4EBDD"),
    ("#E6F1FB", "#C4EBDD", "#FFE08A", "#FAD3D9", "#D9D2F2"),
    ("#FFF6D9", "#BFDDF7", "#FAD3D9", "#C4EBDD", "#D9D2F2"),
    ("#FDE8EC", "#D9D2F2", "#FFE08A", "#BFDDF7", "#C4EBDD"),
]

def pastel(i):
    def f(w, h):
        bg, tl, bl, br, tr = PASTEL[i]
        im = Image.new("RGB", (w * 4, h * 4), bg); d = ImageDraw.Draw(im); k = 4
        d.ellipse([-260*k, -300*k, 330*k, 230*k], fill=tl); d.ellipse([-170*k, 560*k, 330*k, 930*k], fill=bl)
        d.ellipse([800*k, 520*k, 1330*k, 1000*k], fill=br); d.ellipse([930*k, -150*k, 1230*k, 130*k], fill=tr)
        return im.resize((w, h), Image.LANCZOS)
    return f

DARK = "#1C1E21"
# (nen, mau chu dac). Mau chu o nen toi/gradient: trang; o nen sang: dam cung tong.
STYLES = [(pastel(i), DARK) for i in range(6)] + [
    (waves, "#7A2E1F"), (periwinkle, "#4B4FB8"), (hearts, "#8E3B47"),
    (lambda w, h: lin(w, h, [(0, "#6A3DE0"), (1, "#FF3CF5")], -35), "#FFFFFF"),
    (lambda w, h: lin(w, h, [(0, "#FFD23F"), (0.45, "#FF7A3D"), (1, "#B02EA8")], 90), "#FFFFFF"),
    (lambda w, h: lin(w, h, [(0, "#FF1F57"), (0.5, "#9A1F8A"), (1, "#2B35C8")], -40), "#FFFFFF"),
]

def _wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    return lines + ([cur] if cur else [])

def render(text, out, style=0):
    fn, color = STYLES[style % len(STYLES)]
    bg = fn(W, H).convert("RGBA")
    lay = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    n = len(text)
    fs = 66 if n <= 40 else 56 if n <= 80 else 50 if n <= 120 else 44 if n <= 170 else 38
    top = (W * 0.80) * S
    while True:
        f = ImageFont.truetype(FONT, fs * S)
        try: f.set_variation_by_axes([800, 100])  # Weight 800 (dam nhat), Width 100
        except Exception: pass
        lines = _wrap(d, text, f, top); lh = int(fs * S * 1.3)
        if lh * len(lines) <= (H - 200) * S or fs <= 28: break
        fs -= 2
    n0, mx = len(lines), top        # can bang do dai dong, tranh chu le o dong cuoi
    while mx > top * 0.70:
        mx -= 10 * S; t2 = _wrap(d, text, f, mx)
        if len(t2) != n0: break
        lines = t2
    y = (H * S - lh * len(lines)) // 2
    rgb = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
    for ln in lines:
        d.text(((W * S - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=rgb + (255,)); y += lh
    bg.alpha_composite(lay.resize((W, H), Image.LANCZOS))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    bg.convert("RGB").save(out, optimize=True)

if __name__ == "__main__":
    if len(sys.argv) not in (5, 6): sys.exit(__doc__)
    text, c1, _c2, out = sys.argv[1:5]
    render(text, out, int(sys.argv[5]) - 1 if len(sys.argv) == 6 else (OLD.index(c1.upper()) if c1.upper() in OLD else 0))
