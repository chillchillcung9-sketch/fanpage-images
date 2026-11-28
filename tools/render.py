"""Ve anh chu nen mau kieu bai nen mau cua Facebook / Tin giao duc Ha Noi.
Khung ngang 1080x750 (~1.44:1), nen pastel + 4 mang mau tron o goc, chu den dam (Open Sans Bold) can giua.
Dung: python3 tools/render.py "Noi dung" "#1E88E5" "#1565C0" 2026-11/20261128-1200.png
  (2 tham so mau giu lai cho tuong thich script cu: mau tren khop dong nao trong PALETTE.md thi dung bo nen so do)
Hoac: python3 tools/render.py "Noi dung" "" "" out.png 3   (them so 1-6 de chon thang bo nen)
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

FONT = "/usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf"
if not os.path.exists(FONT):
    FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "OpenSans-Bold.ttf")
W, H, S = 1080, 750, 2
OLD = ["#1E88E5", "#00897B", "#8E24AA", "#E53935", "#FB8C00", "#43A047"]
# (nen, tren-trai, duoi-trai, duoi-phai, tren-phai)
PRESETS = [
    ("#FDEEE2", "#E4DDF7", "#FFC53D", "#C4EBDD", "#FAD3D9"),
    ("#E8F5EF", "#FFE08A", "#D9D2F2", "#FAD0C4", "#BFDDF7"),
    ("#EEE9FA", "#FAD3D9", "#BFDDF7", "#FFE08A", "#C4EBDD"),
    ("#E6F1FB", "#C4EBDD", "#FFE08A", "#FAD3D9", "#D9D2F2"),
    ("#FFF6D9", "#BFDDF7", "#FAD3D9", "#C4EBDD", "#D9D2F2"),
    ("#FDE8EC", "#D9D2F2", "#FFE08A", "#BFDDF7", "#C4EBDD"),
]

def _wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    return lines + ([cur] if cur else [])

def render(text, out, preset=0):
    bg, tl, bl, br, tr = PRESETS[preset % len(PRESETS)]
    im = Image.new("RGB", (W * S, H * S), bg)
    d = ImageDraw.Draw(im)
    d.ellipse([-260 * S, -300 * S, 330 * S, 230 * S], fill=tl)
    d.ellipse([-170 * S, 560 * S, 330 * S, 930 * S], fill=bl)
    d.ellipse([800 * S, 520 * S, 1330 * S, 1000 * S], fill=br)
    d.ellipse([930 * S, -150 * S, 1230 * S, 130 * S], fill=tr)
    n = len(text)
    fs = 64 if n <= 90 else 54 if n <= 140 else 44
    maxw = (W - 2 * 130) * S
    while True:
        f = ImageFont.truetype(FONT, fs * S)
        try:
            f.set_variation_by_axes([700, 100])  # Weight, Width
        except Exception:
            pass
        lines = _wrap(d, text, f, maxw)
        lh = int(fs * S * 1.32)
        if lh * len(lines) <= (H - 220) * S or fs <= 30:
            break
        fs -= 2
    y = (H * S - lh * len(lines)) // 2
    for line in lines:
        d.text(((W * S - d.textlength(line, font=f)) / 2, y), line, font=f, fill="#1C1E21")
        y += lh
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    im.resize((W, H), Image.LANCZOS).save(out, optimize=True)

if __name__ == "__main__":
    if len(sys.argv) not in (5, 6):
        sys.exit(__doc__)
    text, c1, _c2, out = sys.argv[1:5]
    if len(sys.argv) == 6:
        p = int(sys.argv[5]) - 1
    else:
        p = OLD.index(c1.upper().replace("#", "#")) if c1.upper() in OLD else 0
    render(text, out, p)
