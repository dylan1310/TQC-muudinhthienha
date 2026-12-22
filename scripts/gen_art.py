#!/usr/bin/env python3
"""Sinh ảnh nền SVG phong cách Tam Quốc (thuỷ mặc, cờ trận, thành lầu) cho site/assets/.

Chạy:  python3 scripts/gen_art.py
Tạo:   site/assets/hero.svg       cảnh đầu trang (núi, thành lầu, quân kỳ, rừng giáo)
       site/assets/mountains.svg  dải núi đen trắng dùng làm mask cho nền trang
       site/assets/cloud.svg      hoa văn mây (tường vân) lặp ngang
Tất cả là hình vẽ gốc, không dùng ảnh của game.
"""
import math
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "site" / "assets"
OUT.mkdir(parents=True, exist_ok=True)
W, H = 1600, 520


def ridge(rng, y0, amp, rough, step=14, w=W, peaks=4):
    """Đường sống núi: vài đỉnh lớn + nhiễu nhỏ, trả path đóng xuống đáy."""
    centers = [rng.uniform(0, w) for _ in range(peaks)]
    widths = [rng.uniform(160, 420) for _ in range(peaks)]
    heights = [rng.uniform(0.5, 1.0) * amp for _ in range(peaks)]
    pts = []
    n = 0.0
    for x in range(-20, w + 40, step):
        h = 0.0
        for c, wd, ht in zip(centers, widths, heights):
            h = max(h, ht * math.exp(-((x - c) / wd) ** 2 * 2.2))
        n = n * 0.7 + rng.uniform(-1, 1) * rough
        pts.append((x, y0 - h + n))
    d = f"M-20,{H} " + " ".join(f"L{x:.0f},{y:.1f}" for x, y in pts) + f" L{w + 40},{H} Z"
    return d, pts


def y_at(pts, x):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if x1 <= x <= x2:
            return y1 + (y2 - y1) * (x - x1) / (x2 - x1)
    return pts[-1][1]


def hero():
    rng = random.Random(184)  # năm Khăn Vàng
    s = []
    s.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice">')
    s.append("""<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
 <stop offset="0" stop-color="#3a0a07"/><stop offset=".45" stop-color="#7a1a10"/><stop offset=".8" stop-color="#b8461f"/><stop offset="1" stop-color="#d9823a"/>
</linearGradient>
<radialGradient id="sun" cx=".5" cy=".5" r=".5">
 <stop offset="0" stop-color="#ffe7a8"/><stop offset=".55" stop-color="#f6b65a"/><stop offset="1" stop-color="#f6b65a" stop-opacity="0"/>
</radialGradient>
<linearGradient id="mist" x1="0" y1="0" x2="0" y2="1">
 <stop offset="0" stop-color="#f2b46a" stop-opacity="0"/><stop offset="1" stop-color="#f2b46a" stop-opacity=".35"/>
</linearGradient>
<filter id="soft"><feGaussianBlur stdDeviation="2.2"/></filter>
<filter id="grain" x="0" y="0" width="100%" height="100%">
 <feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="7"/>
 <feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 .09 0"/>
</filter>
</defs>""")
    s.append(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
    # mặt trời lặn sau thành
    s.append('<circle cx="1290" cy="240" r="170" fill="url(#sun)" opacity=".75"/>')
    s.append('<circle cx="1290" cy="240" r="78" fill="#ffd98a" opacity=".9"/>')
    # mây dải ngang
    for y, op in ((190, .18), (232, .12), (300, .1)):
        x = rng.uniform(-200, 200)
        while x < W:
            ln = rng.uniform(180, 420)
            s.append(f'<rect x="{x:.0f}" y="{y + rng.uniform(-8, 8):.0f}" width="{ln:.0f}" height="5" rx="2.5" fill="#ffe2a8" opacity="{op}"/>')
            x += ln + rng.uniform(120, 300)
    # các lớp núi xa → gần
    layers = [
        (330, 150, 4, "#9b3a1e", .55),
        (370, 170, 5, "#7a2614", .7),
        (420, 150, 6, "#541409", .85),
    ]
    near_pts = None
    for i, (y0, amp, rough, colr, op) in enumerate(layers):
        d, pts = ridge(rng, y0, amp, rough, peaks=5 - i)
        s.append(f'<path d="{d}" fill="{colr}" opacity="{op}"{" filter=\"url(#soft)\"" if i == 0 else ""}/>')
        s.append(f'<rect y="{y0 - amp}" width="{W}" height="{amp + 40}" fill="url(#mist)" opacity="{.6 - i * .15:.2f}"/>')
    # đồi gần có thành lầu
    d, near_pts = ridge(rng, 470, 70, 3, peaks=3)
    s.append(f'<path d="{d}" fill="#2a0905"/>')
    # thành lầu (cổng thành + lầu mái cong) đặt trên đồi phải
    cx = 1440
    gy = y_at(near_pts, cx) + 6
    s.append(castle(cx, gy))
    # tường thành chạy theo sống đồi
    wall = []
    for x in range(1250, 1620, 8):
        wall.append((x, y_at(near_pts, x) - 18))
    s.append('<path d="M1250,%d ' % (wall[0][1] + 30) + " ".join(f"L{x},{y:.1f}" for x, y in wall) +
             f' L1612,{wall[-1][1] + 30:.0f} Z" fill="#200603"/>')
    for x, y in wall[::2]:
        s.append(f'<rect x="{x}" y="{y - 6:.1f}" width="5" height="6" fill="#200603"/>')
    # rừng giáo + quân kỳ bên trái (đại quân hành tiến)
    s.append(army(rng, near_pts))
    # chim bay
    for _ in range(9):
        bx, by, sc = rng.uniform(950, 1500), rng.uniform(70, 200), rng.uniform(.6, 1.3)
        s.append(f'<path d="M{bx:.0f},{by:.0f} q{6 * sc:.1f},{-5 * sc:.1f} {12 * sc:.1f},0 q{6 * sc:.1f},{-5 * sc:.1f} {12 * sc:.1f},0" '
                 f'stroke="#2a0905" stroke-width="{1.6 * sc:.1f}" fill="none" opacity=".7"/>')
    # sương đáy + hạt giấy
    s.append(f'<rect y="{H - 90}" width="{W}" height="90" fill="url(#mist)" opacity=".5"/>')
    s.append(f'<rect width="{W}" height="{H}" filter="url(#grain)"/>')
    s.append("</svg>")
    (OUT / "hero.svg").write_text("\n".join(s), encoding="utf-8")


def castle(cx, gy):
    c = "#1c0502"
    p = []
    # đài cổng
    p.append(f'<path d="M{cx - 110},{gy} L{cx - 98},{gy - 70} L{cx + 98},{gy - 70} L{cx + 110},{gy} Z" fill="{c}"/>')
    p.append(f'<path d="M{cx - 20},{gy} L{cx - 20},{gy - 34} Q{cx},{gy - 52} {cx + 20},{gy - 34} L{cx + 20},{gy} Z" fill="#ffcf7a" opacity=".55"/>')
    # lầu hai tầng mái cong
    def roof(y, half, h):
        return (f'<path d="M{cx - half - 26},{y} Q{cx - half},{y - 4} {cx - half + 10},{y - h} '
                f'L{cx + half - 10},{y - h} Q{cx + half},{y - 4} {cx + half + 26},{y} '
                f'Q{cx},{y - 10} {cx - half - 26},{y} Z" fill="{c}"/>')
    p.append(f'<rect x="{cx - 70}" y="{gy - 100}" width="140" height="30" fill="{c}"/>')
    for k in range(6):
        p.append(f'<rect x="{cx - 58 + k * 22}" y="{gy - 94}" width="8" height="18" fill="#ffcf7a" opacity=".5"/>')
    p.append(roof(gy - 98, 82, 22))
    p.append(f'<rect x="{cx - 46}" y="{gy - 140}" width="92" height="24" fill="{c}"/>')
    p.append(roof(gy - 138, 56, 20))
    p.append(f'<path d="M{cx},{gy - 178} L{cx},{gy - 160}" stroke="{c}" stroke-width="3"/>')
    # cờ trên lầu
    p.append(f'<path d="M{cx + 60},{gy - 100} L{cx + 60},{gy - 190}" stroke="{c}" stroke-width="2.5"/>')
    p.append(f'<path d="M{cx + 60},{gy - 190} q22,6 44,0 q-6,14 0,28 q-22,6 -44,0 Z" fill="#c22a1c"/>')
    return "".join(p)


def army(rng, pts):
    out = []
    c = "#1a0402"
    # giáo
    for _ in range(150):
        x = rng.uniform(880, 1330)
        base = y_at(pts, x) + rng.uniform(0, 12)
        h = rng.uniform(46, 92)
        tilt = rng.uniform(-3, 3)
        out.append(f'<path d="M{x:.1f},{base:.1f} L{x + tilt:.1f},{base - h:.1f}" stroke="{c}" stroke-width="1.6"/>')
        out.append(f'<path d="M{x + tilt - 2.4:.1f},{base - h:.1f} L{x + tilt:.1f},{base - h - 9:.1f} L{x + tilt + 2.4:.1f},{base - h:.1f} Z" fill="{c}"/>')
    # mũ quân (hàng đầu người)
    for x in range(870, 1340, 7):
        b = y_at(pts, x) + rng.uniform(4, 14)
        out.append(f'<circle cx="{x + rng.uniform(-2, 2):.1f}" cy="{b - 8:.1f}" r="{rng.uniform(3.2, 4.4):.1f}" fill="{c}"/>')
    # đại kỳ: phấp phới, chữ Hán trên cờ
    flags = [(930, "魏", "#2a4f8f"), (1060, "蜀", "#2b6e45"), (1190, "吳", "#b33a16")]
    for x, ch, fc in flags:
        base = y_at(pts, x) + 4
        top = base - rng.uniform(170, 210)
        out.append(f'<path d="M{x},{base} L{x},{top - 6}" stroke="{c}" stroke-width="3.5"/>')
        out.append(f'<circle cx="{x}" cy="{top - 8}" r="4" fill="#c9a24a"/>')
        fw, fh = 70, 96
        out.append(f'<path d="M{x},{top} q{fw * .5},{-10} {fw},{4} q-8,{fh * .5} 4,{fh} q-{fw * .5},12 -{fw + 4},{-4} Z" '
                   f'fill="{fc}" stroke="#1a0402" stroke-width="1.5"/>')
        # viền răng cưa
        out.append(f'<path d="M{x},{top + fh} ' + " ".join(f"l{7},{8 if k % 2 == 0 else -8}" for k in range(10)) +
                   f'" stroke="{fc}" stroke-width="3" fill="none"/>')
        out.append(f'<text x="{x + fw * .52:.0f}" y="{top + fh * .66:.0f}" font-size="50" text-anchor="middle" '
                   f'font-family="Ma Shan Zheng,STKaiti,KaiTi,Kaiti SC,Songti SC,serif" fill="#fbe9c4">{ch}</text>')
    return "".join(out)


def mountains():
    rng = random.Random(208)  # Xích Bích
    w, h = 1600, 360
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMax slice">']
    for i, (y0, amp, op) in enumerate(((210, 170, .35), (270, 150, .6), (330, 110, 1))):
        pts = []
        cs = [rng.uniform(0, w) for _ in range(5)]
        ws = [rng.uniform(120, 360) for _ in range(5)]
        hs = [rng.uniform(.4, 1) * amp for _ in range(5)]
        n = 0
        for x in range(-10, w + 20, 10):
            v = max(hh * math.exp(-((x - c) / ww) ** 2 * 2.5) for c, ww, hh in zip(cs, ws, hs))
            n = n * .7 + rng.uniform(-1, 1) * 3
            pts.append(f"L{x},{y0 - v + n:.1f}")
        s.append(f'<path d="M-10,{h} {" ".join(pts)} L{w + 20},{h} Z" fill="#000" opacity="{op}"/>')
    # một cây tùng nghiêng bên phải
    s.append('<path d="M1420,360 C1415,300 1440,250 1470,215" stroke="#000" stroke-width="7" fill="none"/>')
    for bx, by, r in ((1470, 212, 34), (1438, 248, 26), (1500, 232, 22)):
        s.append(f'<ellipse cx="{bx}" cy="{by}" rx="{r * 1.6}" ry="{r * .45}" fill="#000"/>')
    s.append("</svg>")
    (OUT / "mountains.svg").write_text("\n".join(s), encoding="utf-8")


def cloud():
    # hoa văn mây cuộn (tường vân) – ô lặp 80x24
    s = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 80 24" width="80" height="24">'
         '<g fill="none" stroke="#e2bf6a" stroke-width="1.6" stroke-linecap="round">'
         '<path d="M0,18 H14 a6,6 0 1,1 6,-6 a3,3 0 1,0 -3,-3"/>'
         '<path d="M20,18 H40 a6,6 0 1,0 -6,-6 a3,3 0 1,1 3,-3"/>'
         '<path d="M40,18 H54 a6,6 0 1,1 6,-6 a3,3 0 1,0 -3,-3"/>'
         '<path d="M60,18 H80"/>'
         '<path d="M0,22 H80" stroke-width="1"/>'
         '</g></svg>')
    (OUT / "cloud.svg").write_text(s, encoding="utf-8")


if __name__ == "__main__":
    hero()
    mountains()
    cloud()
    print("ok", sorted(p.name for p in OUT.iterdir()))
