"""Logo hocsauhocrong.com – cùng họ huy hiệu với daynentang / tamhonkhoe / anuongvandong.

Khung chung: vòm xanh than, viền kem, dải băng tên, thanh dưới ghi EST. 2026.
Biểu tượng giữa nói ý "sâu" (đi xuống) và "rộng" (trải ngang). Chữ chuyển thành nét (Inter).

    python3 _build/art/logo_art.py            # sinh 3 phương án vào _build/art/phuong-an/
    python3 _build/art/logo_art.py --chot A   # sinh bộ logo chính thức vào assets/logo/
"""
import argparse
import os
import sys

import cairosvg

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from textpath import centered

INTER = '/usr/share/fonts/opentype/inter/'
NAVY, NAVY2, CREAM = '#1b2a41', '#24385a', '#fffdf8'
ROSE, ROSE_D = '#e0526a', '#b63a52'          # màu nhấn riêng của site
SEA1, SEA2, SEA3 = '#2c5d8f', '#22476f', '#183352'
SUN_A, SUN_B = '#ffd08a', '#e0526a'
ACCENT = ROSE

ARCH_OUT = 'M36 400 V186 A164 164 0 0 1 364 186 V400 Z'
ARCH_IN = 'M48 392 V186 A152 152 0 0 1 352 186 V392 Z'


def nen():
    return f'<rect x="0" y="0" width="400" height="440" fill="{NAVY}"/>'


def sach(cx, y, w, mau=CREAM, gay=NAVY):
    """Quyển sách mở nhìn ngang: hai trang cong, gáy ở giữa."""
    h = w * 0.5
    return (f'<path d="M{cx} {y + 8} C{cx - h * 0.6} {y - 10} {cx - h} {y - 6} {cx - h} {y - 6} V{y + 26} '
            f'C{cx - h * 0.6} {y + 20} {cx - 10} {y + 28} {cx} {y + 36} Z" fill="{mau}"/>'
            f'<path d="M{cx} {y + 8} C{cx + h * 0.6} {y - 10} {cx + h} {y - 6} {cx + h} {y - 6} V{y + 26} '
            f'C{cx + h * 0.6} {y + 20} {cx + 10} {y + 28} {cx} {y + 36} Z" fill="{mau}"/>'
            f'<path d="M{cx} {y + 8} V{y + 36}" stroke="{gay}" stroke-width="3"/>')


def pa_A():
    """A – Rễ sâu, tán rộng (bản 2, 16/12): cây đa – tán trải rộng, rễ phụ thả từ cành,
    rễ dưới đất lan toả rộng ra hai bên và đâm sâu."""
    G = 200  # mặt đất
    troi = f'<circle cx="200" cy="124" r="112" fill="{NAVY2}"/>'
    dat = f'<rect x="0" y="{G}" width="400" height="240" fill="{SEA3}"/>'
    vach = f'<path d="M44 {G} H356" stroke="{CREAM}" stroke-width="5" stroke-linecap="round"/>'
    tan = (f'<path d="M66 150 C50 124 78 100 106 108 C112 78 152 64 178 80 C198 52 248 58 258 86 '
           f'C290 76 330 100 322 128 C350 138 344 170 316 170 H86 C62 172 52 160 66 150Z" fill="{ROSE}"/>'
           f'<path d="M96 170 C102 152 128 146 146 154 C162 136 196 136 210 152 C228 138 264 142 272 162 '
           f'C290 158 308 164 308 170Z" fill="{ROSE_D}"/>')
    # thân có bạnh gốc
    than = (f'<path d="M180 {G} C188 {G - 10} 190 {G - 30} 191 150 H209 C210 {G - 30} 212 {G - 10} 220 {G} Z" fill="{CREAM}"/>'
            f'<path d="M200 160 L166 132 M200 154 L236 126" stroke="{CREAM}" stroke-width="7" stroke-linecap="round"/>')
    # rễ phụ thả từ cành xuống đất (đặc trưng cây đa, cây si)
    phu = (f'<g stroke="{CREAM}" stroke-width="3.5" fill="none" stroke-linecap="round">'
           + ''.join(f'<path d="M{x} 170 C{x + d} 180 {x - d} 190 {x} {G}"/>'
                     for x, d in ((100, 3), (122, -3), (146, 3), (254, -3), (278, 3), (300, -3)))
           + '</g>')
    # rễ dưới đất: lan rộng sang hai bên, rồi toả xuống
    re_ = (f'<g stroke="{CREAM}" fill="none" stroke-linecap="round">'
           f'<path d="M188 {G + 4} C150 214 96 218 52 226" stroke-width="6"/>'
           f'<path d="M212 {G + 4} C250 214 304 218 348 226" stroke-width="6"/>'
           f'<path d="M190 {G + 8} C160 236 118 256 84 284" stroke-width="5.5"/>'
           f'<path d="M210 {G + 8} C240 236 282 256 316 284" stroke-width="5.5"/>'
           f'<path d="M196 {G + 10} C184 246 160 276 146 306" stroke-width="5"/>'
           f'<path d="M204 {G + 10} C216 246 240 276 254 306" stroke-width="5"/>'
           f'<path d="M200 {G + 10} V312" stroke-width="5"/>'
           f'<path d="M120 218 C108 232 100 246 98 260" stroke-width="3.5"/>'
           f'<path d="M280 218 C292 232 300 246 302 260" stroke-width="3.5"/>'
           f'<path d="M84 222 C70 236 62 250 60 262" stroke-width="3"/>'
           f'<path d="M316 222 C330 236 338 250 340 262" stroke-width="3"/>'
           f'<path d="M130 266 C118 276 112 290 112 302" stroke-width="3"/>'
           f'<path d="M270 266 C282 276 288 290 288 302" stroke-width="3"/>'
           f'<path d="M172 262 C176 280 178 294 176 308" stroke-width="3"/>'
           f'<path d="M228 262 C224 280 222 294 224 308" stroke-width="3"/></g>'
           f'<g fill="{ROSE}">' + ''.join(f'<circle cx="{x}" cy="{y}" r="4.5"/>' for x, y in (
               (52, 226), (348, 226), (84, 284), (316, 284), (146, 306), (254, 306), (200, 312),
               (60, 262), (340, 262), (98, 260), (302, 260))) + '</g>')
    return nen() + troi + dat + tan + phu + than + vach + re_

def pa_B():
    """B – Kính lúp trên sách mở: soi sâu một trang, chân trời trải rộng phía sau."""
    troi = f'<rect x="0" y="0" width="400" height="300" fill="{NAVY2}"/>'
    mat = f'<circle cx="200" cy="196" r="76" fill="url(#sun)"/>'
    bien = (f'<rect x="0" y="196" width="400" height="250" fill="{SEA1}"/>'
            f'<path d="M40 196 H360" stroke="{CREAM}" stroke-width="4" stroke-linecap="round"/>')
    book = sach(200, 236, 230)
    dong = ''.join(f'<path d="M{x1} {y} H{x2}" stroke="{NAVY2}" stroke-width="3" stroke-linecap="round" opacity=".55"/>'
                   for x1, x2, y in ((112, 182, 242), (112, 182, 252), (112, 170, 262), (218, 288, 242), (218, 288, 252), (218, 276, 262)))
    kinh = (f'<circle cx="246" cy="132" r="40" fill="{CREAM}" fill-opacity=".18" stroke="{CREAM}" stroke-width="10"/>'
            f'<path d="M217 161 L184 196" stroke="{CREAM}" stroke-width="14" stroke-linecap="round"/>'
            f'<path d="M226 122 A24 24 0 0 1 254 108" stroke="{CREAM}" stroke-width="5" fill="none" stroke-linecap="round"/>')
    return nen() + troi + mat + bien + book + dong + kinh


def pa_C():
    """C – Neo thả sâu dưới biển rộng: chân trời trải ngang, dây neo đi qua các lớp nước."""
    troi = f'<rect x="0" y="0" width="400" height="160" fill="{NAVY2}"/>'
    mat = f'<circle cx="200" cy="150" r="62" fill="url(#sun)"/>'
    lop = (f'<rect x="0" y="150" width="400" height="50" fill="{SEA1}"/>'
           f'<rect x="0" y="200" width="400" height="52" fill="{SEA2}"/>'
           f'<rect x="0" y="252" width="400" height="190" fill="{SEA3}"/>')
    song = ''.join(f'<path d="M{x} 150 q14 -10 28 0 t28 0" stroke="{CREAM}" stroke-width="4" fill="none" stroke-linecap="round"/>'
                   for x in (66, 278))
    book = sach(200, 128, 132)
    day = f'<path d="M200 166 V238" stroke="{CREAM}" stroke-width="5" stroke-dasharray="10 7" stroke-linecap="round"/>'
    neo = (f'<g stroke="{ROSE}" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round">'
           f'<circle cx="200" cy="248" r="9"/><path d="M200 257 V304"/><path d="M182 270 H218"/>'
           f'<path d="M164 286 C170 304 186 310 200 310 C214 310 230 304 236 286"/></g>')
    vach = ''.join(f'<path d="M{x} {y} h14" stroke="{CREAM}" stroke-width="3" opacity=".6" stroke-linecap="round"/>'
                   for x, y in ((70, 200), (70, 252), (316, 200), (316, 252)))
    return nen() + troi + mat + lop + song + vach + day + neo + book

PHUONG_AN = {'A': pa_A, 'B': pa_B, 'C': pa_C}


def svg(art, chu=True, icon=False):
    defs = (f'<defs><clipPath id="c"><path d="{ARCH_IN}"/></clipPath><linearGradient id="sun" x1="0" y1="0" '
            f'x2="0" y2="1"><stop offset="0" stop-color="{SUN_A}"/><stop offset="1" stop-color="{SUN_B}"/>'
            f'</linearGradient></defs>')
    if icon:
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="20 40 360 360">{defs}'
                f'<rect x="20" y="40" width="360" height="360" rx="64" fill="{NAVY}"/>'
                f'<g clip-path="url(#c)">{art}</g>'
                f'<path d="{ARCH_IN}" fill="none" stroke="{CREAM}" stroke-width="5"/></svg>')
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 428">{defs}'
         f'<path d="{ARCH_OUT}" fill="{NAVY}"/><g clip-path="url(#c)">{art}</g>'
         f'<path d="{ARCH_IN}" fill="none" stroke="{CREAM}" stroke-width="4"/>')
    if chu:
        t, _ = centered('HỌC SÂU · HỌC RỘNG', INTER + 'Inter-Bold.otf', 24, 200.2, 362, 0.8)
        b, _ = centered('EST. 2026 · HOCSAUHOCRONG.COM', INTER + 'Inter-SemiBold.otf', 13, 200, 412, 1.4)
        s += (f'<path d="M14 322 H386 L374 352 L386 382 H14 L26 352Z" fill="{CREAM}" stroke="{NAVY}" stroke-width="6"/>'
              f'<rect x="27" y="392" width="346" height="30" fill="{NAVY}"/>'
              f'<path fill="{NAVY}" d="{t}"/><path fill="{ACCENT}" d="{b}"/>')
    return s + '</svg>'


def ghi(path, noi_dung):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(noi_dung)


def png(svg_path, png_path, w):
    cairosvg.svg2png(url=svg_path, write_to=png_path, output_width=w)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--chot', choices=list(PHUONG_AN))
    a = ap.parse_args()
    goc = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    if not a.chot:
        out = os.path.join(goc, '_build', 'art', 'phuong-an')
        for k, f in PHUONG_AN.items():
            p = os.path.join(out, f'logo-{k}.svg')
            ghi(p, svg(f()))
            png(p, p[:-4] + '.png', 512)
            pi = os.path.join(out, f'icon-{k}.svg')
            ghi(pi, svg(f(), icon=True))
            png(pi, pi[:-4] + '.png', 256)
        print('Đã sinh 3 phương án ->', out)
        return
    art = PHUONG_AN[a.chot]()
    out = os.path.join(goc, 'assets', 'logo')
    ten = 'hocsauhocrong'
    ghi(os.path.join(out, f'{ten}-logo.svg'), svg(art))
    ghi(os.path.join(out, f'{ten}-logo-khong-chu.svg'), svg(art, chu=False))
    ghi(os.path.join(out, f'{ten}-icon.svg'), svg(art, icon=True))
    ghi(os.path.join(out, 'favicon.svg'), svg(art, icon=True))
    for w in (512, 1024):
        png(os.path.join(out, f'{ten}-logo.svg'), os.path.join(out, f'{ten}-logo-{w}.png'), w)
    png(os.path.join(out, f'{ten}-icon.svg'), os.path.join(out, f'{ten}-icon-512.png'), 512)
    png(os.path.join(out, f'{ten}-icon.svg'), os.path.join(out, 'apple-touch-icon.png'), 180)
    png(os.path.join(out, f'{ten}-icon.svg'), '/tmp/fav48.png', 48)
    import subprocess
    subprocess.run(['convert', '/tmp/fav48.png', '-define', 'icon:auto-resize=48,32,16',
                    os.path.join(out, 'favicon.ico')], check=True)
    print('Đã chốt phương án', a.chot, '->', out)


if __name__ == '__main__':
    main()
