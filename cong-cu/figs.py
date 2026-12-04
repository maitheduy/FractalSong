"""Vẽ lại các hình của giáo trình bằng SVG (fractal sinh từ đúng hệ hàm lặp mô tả trong bài)."""
import math, os, sys, random
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
INK, BLUE, MINT, SUN, SKY, RED = '#143454', '#22668B', '#2fb894', '#e2a92a', '#9fd3f2', '#b8452f'
BG = '#fffdf8'

def svg(name, w, h, body):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
         f'font-family="DejaVu Sans, Arial, sans-serif"><rect width="{w}" height="{h}" rx="10" fill="{BG}"/>{body}</svg>')
    open(os.path.join(OUT, name + '.svg'), 'w').write(s)

def T(x, y, t, size=14, anchor='middle', col=INK, it=False, bold=False):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{col}"'
            f'{" font-style=\"italic\"" if it else ""}{" font-weight=\"bold\"" if bold else ""}>{t}</text>')

# 1. Tập Cantor --------------------------------------------------------------
def cantor():
    W, x0, L = 640, 60, 540; b = []; segs = [(0.0, 1.0)]
    for k in range(6):
        y = 30 + k * 42
        b.append(T(30, y + 8, f'E<tspan font-size="10" dy="4">{k}</tspan>', 15, 'middle', INK, True))
        for a, c in segs:
            b.append(f'<rect x="{x0 + a * L:.2f}" y="{y}" width="{max((c - a) * L, .6):.2f}" height="10" fill="{BLUE}"/>')
        segs = [s for a, c in segs for s in ((a, a + (c - a) / 3), (c - (c - a) / 3, c))]
    b.append(T(x0, 290, '0', 13)); b.append(T(x0 + L, 290, '1', 13))
    svg('cantor', W, 300, ''.join(b))

# 2. Bụi Cantor: f1=(x/4+1/4, y/4), f2=(x/4+3/4, y/4+1/4), f3=(x/4+1/2, y/4+3/4), f4=(x/4, y/4+1/2)
def cantordust():
    maps = [(.25, 0), (.75, .25), (.5, .75), (0, .5)]
    def sq(k):
        out = [(0.0, 0.0, 1.0)]
        for _ in range(k):
            out = [(x + s * dx, y + s * dy, s / 4) for (x, y, s) in out for (dx, dy) in maps]
        return out
    S = 200; b = []
    for i, k in enumerate([1, 2, 4]):
        ox, oy = 25 + i * (S + 30), 20
        b.append(f'<rect x="{ox}" y="{oy}" width="{S}" height="{S}" fill="none" stroke="#d9d2c0"/>')
        for (x, y, s) in sq(k):
            b.append(f'<rect x="{ox + x * S:.2f}" y="{oy + (1 - y - s) * S:.2f}" width="{s * S:.2f}" height="{s * S:.2f}" fill="{INK}"/>')
        b.append(T(ox + S / 2, oy + S + 24, f'bước {k}', 13))
    svg('cantordust', 3 * S + 110, S + 60, ''.join(b))

# 3. Tam giác Sierpinski ------------------------------------------------------
def sier_tris(depth, x, y, s):
    if depth == 0: return [(x, y, s)]
    h = s / 2
    return sier_tris(depth - 1, x, y, h) + sier_tris(depth - 1, x + h, y, h) + sier_tris(depth - 1, x + h / 2, y + h * math.sqrt(3) / 2, h)
def tri_path(tris, ox, oy, S, col):
    d = ''.join(f'M{ox + x * S:.2f} {oy - y * S:.2f}h{s * S:.2f}l{-s * S / 2:.2f} {-s * S * math.sqrt(3) / 2:.2f}z' for x, y, s in tris)
    return f'<path d="{d}" fill="{col}"/>'
def tamgiac():
    S = 170; b = []
    for i, k in enumerate([0, 1, 2, 6]):
        ox, oy = 20 + i * (S + 20), 30 + S * math.sqrt(3) / 2
        b.append(tri_path(sier_tris(k, 0, 0, 1), ox, oy, S, BLUE))
        b.append(T(ox + S / 2, oy + 24, f'E<tspan font-size="10" dy="4">{k if k < 6 else "6"}</tspan>', 14, 'middle', INK, True))
    svg('tamgiac', 4 * S + 100, int(S * math.sqrt(3) / 2 + 70), ''.join(b))

# 4. Von Koch -----------------------------------------------------------------
def koch_pts(p, q, k):
    if k == 0: return [p]
    (x1, y1), (x2, y2) = p, q; dx, dy = (x2 - x1) / 3, (y2 - y1) / 3
    a = (x1 + dx, y1 + dy); c = (x1 + 2 * dx, y1 + 2 * dy)
    ang = math.atan2(dy, dx) + math.pi / 3; L = math.hypot(dx, dy)
    bpt = (a[0] + L * math.cos(ang), a[1] + L * math.sin(ang))
    return koch_pts(p, a, k - 1) + koch_pts(a, bpt, k - 1) + koch_pts(bpt, c, k - 1) + koch_pts(c, q, k - 1)
def poly(pts, ox, oy, S, col, close=False, sw=1.3, fill='none'):
    d = 'M' + ' L'.join(f'{ox + x * S:.2f} {oy - y * S:.2f}' for x, y in pts) + (' Z' if close else '')
    return f'<path d="{d}" fill="{fill}" stroke="{col}" stroke-width="{sw}" stroke-linejoin="round"/>'
def vonkoch():
    S = 520; b = []
    for k in range(5):
        oy = 70 + k * 78
        pts = koch_pts((0, 0), (1, 0), k) + [(1, 0)]
        b.append(poly(pts, 60, oy, S, BLUE, sw=1.4)); b.append(T(30, oy - 4, f'E<tspan font-size="10" dy="4">{k}</tspan>', 15, 'middle', INK, True))
    svg('VonKoch', 640, 440, ''.join(b))
def snowflake(k):
    A, B, Cc = (0, 0), (.5, math.sqrt(3) / 2), (1, 0)
    return koch_pts(A, B, k) + koch_pts(B, Cc, k) + koch_pts(Cc, A, k)
def sierpinsky():
    b = [tri_path(sier_tris(7, 0, 0, 1), 30, 290, 300, BLUE)]
    b.append(poly(snowflake(4), 370, 220, 250, INK, True, 1, '#cfe9f7'))
    b.append(T(180, 318, 'Tam giác Sierpinski', 14)); b.append(T(495, 318, 'Bông tuyết Von Koch', 14))
    svg('Sierpinsky', 660, 335, ''.join(b))

# 5. Thảm Sierpinski ----------------------------------------------------------
def carpet():
    S = 360; ox, oy = 40, 20; b = [f'<rect x="{ox}" y="{oy}" width="{S}" height="{S}" fill="{INK}"/>']
    def holes(x, y, s, k):
        if k == 0: return
        t = s / 3
        b.append(f'<rect x="{ox + (x + t) * S:.2f}" y="{oy + (y + t) * S:.2f}" width="{t * S:.2f}" height="{t * S:.2f}" fill="{BG}"/>')
        for i in range(3):
            for j in range(3):
                if i == 1 and j == 1: continue
                holes(x + i * t, y + j * t, t, k - 1)
    holes(0, 0, 1, 4)
    svg('sierpinskycapet', 440, 400, ''.join(b))

# 6. Rồng Heighway -------------------------------------------------------------
def dragon_turns(n):
    seq = []
    for _ in range(n): seq = seq + [1] + [-t for t in reversed(seq)]
    return seq
def dragon_pts(n):
    x, y, a = 0.0, 0.0, 0; pts = [(x, y)]; L = 1 / (math.sqrt(2) ** n)
    a = -n * math.pi / 4
    for t in [0] + dragon_turns(n):
        a += t * math.pi / 2; x += L * math.cos(a); y += L * math.sin(a); pts.append((x, y))
    return pts
def fit(pts, ox, oy, w, h):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; s = min(w / (max(xs) - min(xs) + 1e-9), h / (max(ys) - min(ys) + 1e-9))
    return [(ox + (x - min(xs)) * s, oy + (max(ys) - y) * s) for x, y in pts]
def pathxy(pts, col, sw):
    return f'<path d="M{" L".join(f"{x:.2f} {y:.2f}" for x, y in pts)}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linejoin="round"/>'
def dragon():
    b = []
    for i, n in enumerate([1, 2, 3, 4, 6]):
        b.append(pathxy(fit(dragon_pts(n), 20 + i * 130, 40, 110, 90), BLUE, 2))
        b.append(T(75 + i * 130, 160, f'bước {n}', 13))
    svg('Dragon1', 670, 180, ''.join(b))
    svg('Dragon2', 520, 380, pathxy(fit(dragon_pts(13), 30, 30, 460, 320), INK, .7))

# 7. Đường cong Peano (L-system) ----------------------------------------------
def peano():
    s = 'X'
    for _ in range(3):
        s = ''.join({'X': 'XFYFX+F+YFXFY-F-XFYFX', 'Y': 'YFXFY-F-XFYFX+F+YFXFY'}.get(c, c) for c in s)
    x = y = 0; a = 90; pts = [(0, 0)]
    for c in s:
        if c == 'F': x += math.cos(math.radians(a)); y += math.sin(math.radians(a)); pts.append((x, y))
        elif c == '+': a += 90
        elif c == '-': a -= 90
    svg('peanocurve', 420, 420, pathxy(fit(pts, 30, 30, 360, 360), BLUE, 1.6))

# 8. Một số hình ảnh fractal: dương xỉ Barnsley + cây fractal + bông tuyết ------
def collage():
    random.seed(7); x = y = 0; d = []
    for i in range(16000):
        r = random.random()
        if r < .01: x, y = 0, .16 * y
        elif r < .86: x, y = .85 * x + .04 * y, -.04 * x + .85 * y + 1.6
        elif r < .93: x, y = .2 * x - .26 * y, .23 * x + .22 * y + 1.6
        else: x, y = -.15 * x + .28 * y, .26 * x + .24 * y + .44
        if i > 20: d.append(f'M{40 + (x + 2.75) * 36:.1f} {20 + (10 - y) * 32:.1f}h1')
    b = [f'<path d="{"".join(d)}" stroke="{MINT}" stroke-width="1.1"/>']
    lines = []
    def tree(x, y, a, L, k):
        if k == 0: return
        x2, y2 = x + L * math.cos(a), y - L * math.sin(a)
        lines.append(f'M{x:.1f} {y:.1f}L{x2:.1f} {y2:.1f}')
        tree(x2, y2, a + .45, L * .72, k - 1); tree(x2, y2, a - .45, L * .72, k - 1)
    tree(330, 330, math.pi / 2, 85, 10)
    b.append(f'<path d="{"".join(lines)}" stroke="#7a5a2f" stroke-width="1.1" fill="none"/>')
    b.append(poly(snowflake(4), 470, 260, 200, INK, True, .9, '#cfe9f7'))
    svg('h0', 700, 350, ''.join(b))

# 9. Khoảng cách Hausdorff (Ví dụ: đĩa đơn vị A và hình chữ nhật B=[0,3]×[0,1]) --
def khoangcach():
    s = 80; ox, oy = 120, 200; P = lambda x, y: (ox + x * s, oy - y * s); b = []
    cx, cy = P(0, 0)
    b.append(f'<line x1="20" y1="{oy}" x2="430" y2="{oy}" stroke="#bbb"/><line x1="{cx}" y1="290" x2="{cx}" y2="40" stroke="#bbb"/>')
    b.append(f'<circle cx="{cx}" cy="{cy}" r="{s}" fill="{SKY}" fill-opacity=".55" stroke="{BLUE}" stroke-width="2"/>')
    x1, y1 = P(0, 1); b.append(f'<rect x="{cx}" y="{y1}" width="{3 * s}" height="{s}" fill="{SUN}" fill-opacity=".55" stroke="{RED}" stroke-width="2"/>')
    r = 1 / math.sqrt(10); qx, qy = P(3 * r, r); px, py = P(3, 1)
    b.append(f'<line x1="{qx:.1f}" y1="{qy:.1f}" x2="{px}" y2="{py}" stroke="{INK}" stroke-width="2" stroke-dasharray="6 4"/>')
    ax, ay = P(-1, 0); b.append(f'<line x1="{ax}" y1="{ay}" x2="{cx}" y2="{cy}" stroke="{RED}" stroke-width="3"/>')
    for (x, y) in [(qx, qy), (px, py), (ax, ay), (cx, cy)]: b.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{INK}"/>')
    b.append(T(cx - 45, cy + 55, 'A', 18, it=True, bold=True, col=BLUE)); b.append(T(cx + 200, cy - 30, 'B', 18, it=True, bold=True, col=RED))
    b.append(T(px + 8, py - 8, '(3, 1)', 13, 'start')); b.append(T(ax - 4, ay + 20, '(−1, 0)', 13))
    b.append(T((qx + px) / 2 + 10, (qy + py) / 2 - 12, '√10 − 1', 14, it=True)); b.append(T((ax + cx) / 2, ay - 8, '1', 14, it=True, col=RED))
    svg('khoangcachHau', 450, 300, ''.join(b))
def kcH():
    b = []
    b.append(f'<ellipse cx="170" cy="150" rx="110" ry="70" fill="none" stroke="{BLUE}" stroke-dasharray="6 5" stroke-width="1.5"/>')
    b.append(f'<ellipse cx="170" cy="150" rx="80" ry="40" fill="{SKY}" stroke="{BLUE}" stroke-width="2"/>')
    b.append(f'<rect x="250" y="70" width="210" height="160" rx="40" fill="none" stroke="{RED}" stroke-dasharray="6 5" stroke-width="1.5"/>')
    b.append(f'<rect x="280" y="100" width="150" height="100" rx="14" fill="{SUN}" fill-opacity=".7" stroke="{RED}" stroke-width="2"/>')
    b.append(T(150, 157, 'A', 20, it=True, bold=True, col=BLUE)); b.append(T(370, 157, 'B', 20, it=True, bold=True, col=RED))
    b.append(T(110, 240, 'A', 15, it=True, col=BLUE) + T(122, 246, 'δ', 11, 'start', BLUE, True))
    b.append(T(470, 62, 'B', 15, it=True, col=RED) + T(482, 68, 'δ', 11, 'start', RED, True))
    b.append(T(250, 290, 'd(A, B) = inf{ δ > 0 : A ⊂ B_δ và B ⊂ A_δ }', 15, it=True))
    svg('kcHausdorff', 500, 310, ''.join(b))

# 10. Sự phân bố khối lượng ---------------------------------------------------
def phanphoi():
    b = []; ox, W = 40, 560
    levels = [[(0, 1, 1.0)]]
    w = [.5, .3, .2]
    for k in range(2):
        nxt = []
        for a, c, m in levels[-1]:
            L = c - a; pos = a
            for t in w:
                nxt.append((pos, pos + L * t * .8, m * t)); pos += L * t * .8 + L * .2 / 2
        levels.append(nxt)
    names = ['E', '𝒞₁', '𝒞₂']
    for k, lev in enumerate(levels):
        y = 40 + k * 95
        b.append(T(20, y + 22, names[k], 15, 'middle', INK, True))
        for a, c, m in lev:
            hgt = 50 * m ** .5
            b.append(f'<rect x="{ox + a * W:.1f}" y="{y + 50 - hgt:.1f}" width="{(c - a) * W:.1f}" height="{hgt:.1f}" fill="{BLUE}" fill-opacity="{.35 + .2 * k}" stroke="{INK}"/>')
            if k < 2: b.append(T(ox + (a + c) / 2 * W, y + 66, f'{m:.2g}', 11))
    b.append(T(330, 325, 'Tổng khối lượng ở mỗi bước luôn bằng μ(E)', 14, it=True))
    svg('phanphoi', 640, 340, ''.join(b))

# 11. Đồ thị H^s(F) theo s -----------------------------------------------------
def dimHaus():
    b = []; ox, oy = 70, 250
    b.append(f'<line x1="{ox}" y1="{oy}" x2="560" y2="{oy}" stroke="{INK}" stroke-width="1.5"/><line x1="{ox}" y1="{oy}" x2="{ox}" y2="30" stroke="{INK}" stroke-width="1.5"/>')
    d = 300
    b.append(f'<line x1="{ox}" y1="60" x2="{d}" y2="60" stroke="{BLUE}" stroke-width="3"/><line x1="{d}" y1="{oy}" x2="550" y2="{oy}" stroke="{BLUE}" stroke-width="3"/>')
    b.append(f'<line x1="{d}" y1="60" x2="{d}" y2="{oy}" stroke="{RED}" stroke-dasharray="5 4"/>')
    b.append(f'<circle cx="{d}" cy="150" r="5" fill="{RED}"/>')
    b.append(T(ox - 14, 64, '∞', 18)); b.append(T(ox - 14, oy + 5, '0', 14)); b.append(T(d, oy + 24, 'dim_H F', 14, it=True, col=RED))
    b.append(T(560, oy + 24, 's', 15, it=True)); b.append(T(ox + 6, 24, 'ℋˢ(F)', 15, 'start', INK, True))
    svg('dimHaus', 600, 290, ''.join(b))

# 12. Thảm Bedford–McMullen (Bài 3.2: lưới 3 cột × 2 hàng, giữ (0,0),(2,0),(1,1)) -
def bedford():
    S = {(0, 0), (2, 0), (1, 1)}
    def rects(k):
        out = [(0.0, 0.0, 1.0, 1.0)]
        for _ in range(k):
            out = [(x + i * w / 3, y + j * h / 2, w / 3, h / 2) for (x, y, w, h) in out for (i, j) in S]
        return out
    b = []; W, H = 200, 160
    for n, k in enumerate([1, 2, 5]):
        ox, oy = 20 + n * (W + 25), 20
        b.append(f'<rect x="{ox}" y="{oy}" width="{W}" height="{H}" fill="none" stroke="#d9d2c0"/>')
        for (x, y, w, h) in rects(k):
            b.append(f'<rect x="{ox + x * W:.2f}" y="{oy + (1 - y - h) * H:.2f}" width="{w * W:.2f}" height="{h * H:.2f}" fill="{INK}"/>')
        b.append(T(ox + W / 2, oy + H + 22, f'F<tspan font-size="10" dy="4">{k}</tspan>', 14, 'middle', INK, True))
    svg('btchuong3', 3 * W + 90, H + 50, ''.join(b))
def bedford_general():
    l, m = 5, 3; S = {(0, 0), (2, 0), (4, 1), (1, 2), (3, 2)}; W, H = 250, 180; b = []
    for n in range(2):
        ox, oy = 20 + n * (W + 40), 20
        b.append(f'<rect x="{ox}" y="{oy}" width="{W}" height="{H}" fill="none" stroke="{INK}"/>')
        for i in range(1, l): b.append(f'<line x1="{ox + i * W / l}" y1="{oy}" x2="{ox + i * W / l}" y2="{oy + H}" stroke="#d9d2c0"/>')
        for j in range(1, m): b.append(f'<line x1="{ox}" y1="{oy + j * H / m}" x2="{ox + W}" y2="{oy + j * H / m}" stroke="#d9d2c0"/>')
        cells = [(i / l, j / m, 1 / l, 1 / m) for (i, j) in S]
        if n == 1: cells = [(x + i * w / l, y + j * h / m, w / l, h / m) for (x, y, w, h) in cells for (i, j) in S]
        for (x, y, w, h) in cells:
            b.append(f'<rect x="{ox + x * W:.2f}" y="{oy + (1 - y - h) * H:.2f}" width="{w * W:.2f}" height="{h * H:.2f}" fill="{BLUE}"/>')
        b.append(T(ox + W / 2, oy + H + 22, 'bước 1: l = 5 cột, m = 3 hàng' if n == 0 else 'bước 2', 13))
    svg('btchuong31', 2 * W + 80, H + 50, ''.join(b))

# 13. Ảnh chụp (không vẽ lại được) --------------------------------------------
def photo_placeholder(name, what):
    b = [f'<rect x="20" y="20" width="460" height="200" rx="12" fill="none" stroke="#cfc6b3" stroke-dasharray="8 6"/>',
         f'<circle cx="250" cy="95" r="30" fill="none" stroke="{BLUE}" stroke-width="2"/><rect x="215" y="72" width="70" height="46" rx="8" fill="none" stroke="{BLUE}" stroke-width="2"/>',
         T(250, 160, f'Ảnh chụp: {what}', 16, col=INK), T(250, 186, 'đang chờ tác giả bổ sung', 13, col='#8a8170', it=True)]
    svg(name, 500, 240, ''.join(b))

# Bìa: tam giác Sierpinski nhiều màu ------------------------------------------
def cover():
    tris = sier_tris(6, 0, 0, 1); cols = [BLUE, MINT, SUN, '#5aa9d6']
    d = {c: '' for c in cols}
    for idx, (x, y, s) in enumerate(tris):
        c = cols[(int(x * 8) + int(y * 9)) % 4]
        d[c] += f'M{x * 600:.1f} {520 - y * 600:.1f}h{s * 600:.2f}l{-s * 300:.2f} {-s * 519.6:.2f}z'
    body = ''.join(f'<path d="{v}" fill="{c}"/>' for c, v in d.items())
    open(os.path.join(OUT, 'cover.svg'), 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 530">{body}</svg>')

for f in [cantor, cantordust, tamgiac, vonkoch, sierpinsky, carpet, dragon, peano, collage, khoangcach, kcH, phanphoi, dimHaus, bedford, bedford_general, cover]:
    f()
photo_placeholder('picture2', 'hoa súp lơ')
print(sorted(os.listdir(OUT)))
