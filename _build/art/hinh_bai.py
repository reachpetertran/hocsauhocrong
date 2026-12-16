"""Vẽ hình minh họa cho bài học bằng mã (SVG), mỗi hình có bản Việt và bản Anh.

Chạy: python3 _build/art/hinh_bai.py  -> assets/hinh/<id>-<n>-vi.svg, assets/hinh/<id>-<n>-en.svg
Mỗi bài 2–3 hình: một hình đồ thật (cách làm), một mô thức (quy luật), một lưu đồ (các bước).
Số trong hình là ví dụ minh họa, ghi rõ "ví dụ" khi không phải số đo thật.
"""
import os
from html import escape

GOC = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
RA = os.path.join(GOC, 'assets', 'hinh')
INK, CREAM, ROSE, ROSE2, NAU, GO = '#1f2a48', '#fffdf8', '#e0526a', '#fde3e9', '#8a6a4f', '#e9d3b4'
XANH, VANG, XAM, NUOC = '#2f8f6a', '#fff1c2', '#6b7280', '#bfe0f2'
W, H = 320, 220
FONT = "'Be Vietnam Pro','Segoe UI',Arial,sans-serif"


def svg(noi_dung, nhan):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(nhan)}" '
            f'font-family="{FONT}"><rect width="{W}" height="{H}" rx="14" fill="{CREAM}"/>{noi_dung}</svg>\n')


def chu(x, y, s, size=13, anchor='middle', mau=INK, dam=False):
    w = ' font-weight="700"' if dam else ''
    return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{mau}"{w}>{escape(s)}</text>'


def tieu_de(s):
    return chu(W / 2, 24, s, 14, dam=True)


def dung(x, y):
    return (f'<circle cx="{x}" cy="{y}" r="11" fill="{XANH}"/>'
            f'<path d="M{x-5} {y} l4 4 l7 -8" stroke="#fff" stroke-width="2.6" fill="none" stroke-linecap="round"/>')


def sai(x, y):
    return (f'<circle cx="{x}" cy="{y}" r="11" fill="{ROSE}"/>'
            f'<path d="M{x-4} {y-4} l8 8 M{x+4} {y-4} l-8 8" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>')


def gang(x, y, dai, mau=ROSE2):
    """Một gang tay nhìn từ trên: cung từ ngón cái đến ngón út."""
    return (f'<path d="M{x} {y} Q{x + dai / 2} {y - dai * 0.55} {x + dai} {y}" fill="{mau}" stroke="{INK}" stroke-width="2"/>'
            f'<circle cx="{x}" cy="{y}" r="3" fill="{INK}"/><circle cx="{x + dai}" cy="{y}" r="3" fill="{INK}"/>')


def luu_do(buoc, tieu):
    """Lưu đồ dọc các bước, mũi tên nối."""
    n = len(buoc)
    h_o, khe = 26, (H - 44 - n * 26) / max(n - 1, 1)
    s = tieu_de(tieu)
    y = 38
    for i, b in enumerate(buoc):
        mau = VANG if i == n - 1 else '#fff'
        s += (f'<rect x="60" y="{y}" width="200" height="{h_o}" rx="10" fill="{mau}" stroke="{INK}" stroke-width="2"/>'
              f'<circle cx="60" cy="{y + h_o / 2}" r="10" fill="{ROSE}"/>' + chu(60, y + h_o / 2 + 4.5, str(i + 1), 12, mau='#fff', dam=True)
              + chu(162, y + h_o / 2 + 4.5, b, 12.5))
        if i < n - 1:
            y2 = y + h_o
            s += f'<path d="M160 {y2 + 2} V{y2 + khe - 3}" stroke="{INK}" stroke-width="2"/>' \
                 f'<path d="M155 {y2 + khe - 8} l5 6 l5 -6" fill="none" stroke="{INK}" stroke-width="2"/>'
        y += h_o + khe
    return s


def coc(x, y, w=26, h=34, day=True):
    s = f'<path d="M{x} {y} L{x + 3} {y + h} H{x + w - 3} L{x + w} {y}Z" fill="#fff" stroke="{INK}" stroke-width="2"/>'
    if day:
        s += f'<path d="M{x + 1.5} {y + 6} L{x + 3} {y + h} H{x + w - 3} L{x + w - 1.5} {y + 6}Z" fill="{NUOC}"/>'
    return s


# ---------------------------------------------------------------- toan-01
def t01_1(en):
    s = tieu_de('Measuring with hand-spans' if en else 'Đo bằng gang tay')
    nhan = (('no gaps, no overlaps', 'gap: count comes out too small', 'overlap: count comes out too big') if en
            else ('không hở, không chồng', 'để hở: đếm ra ít quá', 'chồng lên: đếm ra nhiều quá'))
    for row, (y, kieu) in enumerate(((66, 'ok'), (128, 'gap'), (190, 'over'))):
        s += f'<rect x="30" y="{y}" width="230" height="10" rx="3" fill="{GO}" stroke="{NAU}" stroke-width="2"/>'
        x = 30
        for i in range(4):
            s += gang(x, y, 46)
            x += 46 + (12 if kieu == 'gap' else -12 if kieu == 'over' else 0)
        s += (dung if kieu == 'ok' else sai)(288, y - 4)
        s += chu(145, y + 26, nhan[row], 11.5, mau=XANH if kieu == 'ok' else ROSE)
    return svg(s, 'Correct and incorrect ways to measure with hand-spans' if en else 'Cách đo gang tay đúng và sai')


def t01_2(en):
    s = tieu_de('Same table, two numbers' if en else 'Cùng một bàn, hai số')
    for y, d, n, ai in ((72, 50, 4, 'Mum' if en else 'Mẹ'), (148, 33, 6, 'Child' if en else 'Con')):
        s += f'<rect x="60" y="{y}" width="200" height="10" rx="3" fill="{GO}" stroke="{NAU}" stroke-width="2"/>'
        for i in range(n):
            s += gang(60 + i * d, y, d, ROSE2 if ai in ('Mẹ', 'Mum') else VANG)
        s += chu(36, y + 9, ai, 13, dam=True)
        s += chu(160, y + 32, (f'{n} spans' if en else f'{n} gang'), 13, dam=True)
    s += chu(160, 206, ('Bigger hand → fewer spans (example)' if en else 'Tay to hơn → ít gang hơn (ví dụ)'), 12.5, mau=ROSE)
    return svg(s, 'Mum needs fewer hand-spans than the child for the same table' if en
               else 'Mẹ cần ít gang hơn con khi đo cùng một cái bàn')


def t01_3(en):
    b = (['Guess', 'Measure', 'Write it in the table', 'Compare with your guess', 'Say why'] if en
         else ['Đoán', 'Đo', 'Ghi vào bảng', 'So với số đoán', 'Nói vì sao'])
    return svg(luu_do(b, 'Steps of the lesson' if en else 'Các bước của buổi học'),
               'Flow: ' + ', '.join(b) if en else 'Lưu đồ: ' + ', '.join(b))


# ---------------------------------------------------------------- toan-02
def thuoc(x, y, cm=8, buoc=30, ho=14):
    s = f'<rect x="{x}" y="{y}" width="{ho + cm * buoc + 14}" height="40" rx="4" fill="{VANG}" stroke="{INK}" stroke-width="2"/>'
    for i in range(cm + 1):
        xx = x + ho + i * buoc
        s += f'<path d="M{xx} {y} v16" stroke="{INK}" stroke-width="2"/>' + chu(xx, y + 31, str(i), 11)
        if i < cm:
            s += f'<path d="M{xx + buoc / 2} {y} v9" stroke="{INK}" stroke-width="1.2"/>'
    return s


def t02_1(en):
    s = tieu_de('Find 0 on the ruler' if en else 'Tìm vạch 0 trên thước')
    x0, y = 30, 110
    s += thuoc(x0, y)
    s += f'<path d="M44 {y - 6} V72" stroke="{ROSE}" stroke-width="2"/>' + chu(48, 64, ('the 0 line' if en else 'vạch 0'), 12.5, 'start', ROSE, True)
    s += f'<path d="M37 {y + 46} V178" stroke="{XAM}" stroke-width="1.5"/>' + chu(26, 192, ('empty edge before 0' if en else 'khoảng trống trước vạch 0'), 11.5, 'start', XAM)
    s += (f'<path d="M44 {y - 14} h30" stroke="{INK}" stroke-width="2"/><path d="M44 {y - 19} v10 M74 {y - 19} v10" stroke="{INK}" stroke-width="2"/>'
          + chu(59, y - 24, '1 cm', 12, dam=True)
          + chu(300, 64, ('one line to the next = 1 cm' if en else 'vạch này đến vạch kế: 1 cm'), 11.5, 'end'))
    return svg(s, 'A ruler: the 0 line, the empty edge, and 1 centimetre' if en else 'Thước kẻ: vạch 0, khoảng trống, 1 xăng-ti-mét')


def but_chi(x, y, dai):
    return (f'<rect x="{x}" y="{y}" width="{dai - 14}" height="12" fill="{VANG}" stroke="{INK}" stroke-width="2"/>'
            f'<path d="M{x + dai - 14} {y} l14 6 l-14 6Z" fill="{GO}" stroke="{INK}" stroke-width="2"/>')


def t02_2(en):
    s = tieu_de('Start at 0' if en else 'Bắt đầu từ vạch 0')
    for y, x_bd, ok, ghi in ((48, 0, True, '5 cm'), (130, 1, False, '6 cm?')):
        s += thuoc(20, y + 18, cm=8, buoc=30)
        s += but_chi(34 + x_bd * 30, y, 150)
        s += (dung if ok else sai)(296, y + 30)
        s += chu(250, y + 10, ghi, 13, dam=True, mau=XANH if ok else ROSE)
    s += chu(160, 210, ('Starting at 1 adds 1 cm too many' if en else 'Đặt ở vạch 1 thì thừa 1 cm'), 12, mau=ROSE)
    return svg(s, 'A pencil measured from 0 reads 5 cm; from 1 it wrongly reads 6 cm' if en
               else 'Bút chì đặt ở vạch 0 đọc 5 cm; đặt ở vạch 1 đọc nhầm 6 cm')


def t02_3(en):
    b = (['Hand-spans: everyone differs', 'One shared string', 'Ruler in cm: same for all'] if en
         else ['Gang tay: mỗi người một khác', 'Một sợi dây chung', 'Thước cm: ai cũng như nhau'])
    s = tieu_de('From hand-span to ruler' if en else 'Từ gang tay đến cái thước')
    for i, t in enumerate(b):
        y = 46 + i * 58
        s += f'<rect x="30" y="{y}" width="260" height="36" rx="10" fill="{[ROSE2, "#fff", VANG][i]}" stroke="{INK}" stroke-width="2"/>'
        s += chu(160, y + 23, t, 13, dam=i == 2)
        if i < 2:
            s += f'<path d="M160 {y + 38} V{y + 54}" stroke="{INK}" stroke-width="2"/><path d="M155 {y + 49} l5 6 l5 -6" fill="none" stroke="{INK}" stroke-width="2"/>'
    return svg(s, ' → '.join(b), )


# ---------------------------------------------------------------- toan-03
def hop(x, y, w=46, h=90, muc=1.0):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#fff" stroke="{INK}" stroke-width="2"/>'
    if muc:
        s += f'<rect x="{x + 2}" y="{y + h - h * muc + 2}" width="{w - 4}" height="{h * muc - 4}" fill="{NUOC}"/>'
    return s + f'<path d="M{x} {y} l{w / 2} -14 l{w / 2} 14" fill="none" stroke="{INK}" stroke-width="2"/>'


def t03_1(en):
    s = tieu_de('1 litre = how many of our cups?' if en else '1 lít = mấy cốc nhà mình?')
    s += hop(40, 70, 56, 110)
    for i in range(1, 5):
        s += f'<path d="M40 {180 - i * 22} h14" stroke="{INK}" stroke-width="1.6"/>'
    s += chu(68, 200, '1 l', 14, dam=True)
    s += chu(122, 130, '=', 26, dam=True)
    for i in range(5):
        s += coc(146 + (i % 3) * 36, 74 + (i // 3) * 52, day=i < 4 or True)
    s += f'<path d="M226 126 h28" stroke="{XAM}" stroke-width="1.5" stroke-dasharray="3 3"/>'
    s += chu(222, 204, ('about 4–5 cups (example)' if en else 'khoảng 4–5 cốc (ví dụ)'), 12, mau=ROSE)
    return svg(s, 'A 1-litre carton fills about 4 to 5 ordinary cups' if en else 'Hộp 1 lít đổ ra khoảng 4 đến 5 cốc thường')


def t03_2(en):
    s = tieu_de('Bigger cup → fewer cups' if en else 'Cốc to hơn → ít cốc hơn')
    s += hop(24, 80, 46, 96)
    s += chu(47, 196, '1 l', 13, dam=True)
    for i in range(3):
        s += coc(96 + i * 42, 66, 34, 44)
    s += chu(270, 94, ('3 big' if en else '3 cốc to'), 12.5, dam=True)
    for i in range(6):
        s += coc(96 + i * 30, 140, 20, 26)
    s += chu(160, 196, ('6 small (example)' if en else '6 cốc nhỏ (ví dụ)'), 12.5, dam=True)
    s += chu(160, 213, ('Just like hand-spans' if en else 'Giống bài gang tay'), 11.5, mau=ROSE)
    return svg(s, 'The same litre fills 3 big cups or 6 small cups' if en else 'Cùng 1 lít đổ được 3 cốc to hoặc 6 cốc nhỏ')


def t03_3(en):
    s = tieu_de('Taller does not always hold more' if en else 'Cao hơn chưa chắc chứa nhiều hơn')
    s += f'<rect x="60" y="48" width="44" height="130" rx="6" fill="#fff" stroke="{INK}" stroke-width="2"/>'
    s += f'<rect x="62" y="80" width="40" height="96" fill="{NUOC}"/>'
    s += f'<path d="M180 120 h110 l-8 58 h-94z" fill="#fff" stroke="{INK}" stroke-width="2"/><path d="M184 130 h102 l-6 46 h-90z" fill="{NUOC}"/>'
    s += chu(82, 194, ('tall, narrow' if en else 'cao, hẹp'), 12)
    s += chu(235, 194, ('short, wide' if en else 'thấp, rộng'), 12)
    s += chu(160, 104, '?', 30, dam=True, mau=ROSE)
    s += chu(160, 214, ('Pour to check, don\'t judge by height' if en else 'Đổ ra để kiểm, đừng nhìn chiều cao'), 11.5, mau=ROSE)
    return svg(s, 'A tall narrow bottle and a short wide pot: pour to compare' if en else 'Bình cao hẹp và nồi thấp rộng: đổ ra để so')


# ---------------------------------------------------------------- toan-04
def t04_1(en):
    s = tieu_de('Heavier or lighter than 1 kg?' if en else 'Nặng hơn hay nhẹ hơn 1 kg?')
    # hai tay đỡ
    for x, nhan in ((70, '1 kg'), (250, '')):
        s += f'<path d="M{x - 40} 150 q40 26 80 0" fill="{ROSE2}" stroke="{INK}" stroke-width="2"/>'
    s += f'<rect x="44" y="104" width="52" height="46" rx="6" fill="#fff" stroke="{INK}" stroke-width="2"/>' + chu(70, 133, '1 kg', 14, dam=True)
    s += f'<rect x="226" y="98" width="48" height="52" rx="8" fill="{VANG}" stroke="{INK}" stroke-width="2"/>' + chu(250, 130, '?', 20, dam=True)
    s += (f'<path d="M130 112 h60 M184 106 l6 6 l-6 6" fill="none" stroke="{ROSE}" stroke-width="2.5"/>'
          f'<path d="M190 128 h-60 M136 122 l-6 6 l6 6" fill="none" stroke="{ROSE}" stroke-width="2.5"/>')
    s += chu(70, 86, ('left hand' if en else 'tay trái'), 11.5, mau=XAM) + chu(250, 86, ('right hand' if en else 'tay phải'), 11.5, mau=XAM)
    s += chu(160, 196, ('One in each hand, then sort into two groups' if en else 'Mỗi tay một vật, rồi chia hai nhóm'), 12)
    return svg(s, 'Hold the 1 kg bag in one hand and the object in the other' if en else 'Cầm gói 1 kg một tay, vật cần so tay kia')


def t04_2(en):
    s = tieu_de('Big does not mean heavy' if en else 'To không có nghĩa là nặng')
    # cân đĩa nghiêng về phía chai
    s += f'<path d="M160 70 V180 M130 182 h60" stroke="{INK}" stroke-width="3"/>'
    s += f'<path d="M70 58 L250 92" stroke="{INK}" stroke-width="3"/><circle cx="160" cy="75" r="5" fill="{INK}"/>'
    s += f'<path d="M70 58 v18 M250 92 v18" stroke="{INK}" stroke-width="2"/>'
    s += f'<path d="M36 76 h68 q-34 16 -68 0z M216 110 h68 q-34 16 -68 0z" fill="{GO}" stroke="{INK}" stroke-width="2"/>'
    s += f'<rect x="40" y="30" width="60" height="44" rx="18" fill="#fff" stroke="{INK}" stroke-width="2"/>'
    s += f'<rect x="240" y="60" width="20" height="50" rx="5" fill="{NUOC}" stroke="{INK}" stroke-width="2"/><rect x="245" y="52" width="10" height="9" fill="{INK}"/>'
    s += chu(70, 104, ('pillow: big, light' if en else 'gối: to, nhẹ'), 12)
    s += chu(250, 140, ('1.5 l water' if en else 'chai nước 1,5 l'), 12)
    s += chu(160, 206, ('The heavier side goes down' if en else 'Bên nặng hơn thì hạ xuống'), 12, mau=ROSE)
    return svg(s, 'A balance tips toward a 1.5 litre bottle, away from a big pillow' if en
               else 'Cân đĩa nghiêng về chai nước 1,5 lít, không về phía cái gối to')


def t04_3(en):
    b = (['Hold and compare with 1 kg', 'Line up: light → heavy', 'Weigh each one', 'Fix the line'] if en
         else ['Cầm so với gói 1 kg', 'Xếp hàng: nhẹ → nặng', 'Cân từng vật', 'Sửa lại hàng'])
    return svg(luu_do(b, 'Steps of the lesson' if en else 'Các bước của buổi học'), ' → '.join(b))


HINH = {
    'toan-01': [t01_1, t01_2, t01_3],
    'toan-02': [t02_1, t02_2, t02_3],
    'toan-03': [t03_1, t03_2, t03_3],
    'toan-04': [t04_1, t04_2, t04_3],
}


def main():
    os.makedirs(RA, exist_ok=True)
    for bai, ds in HINH.items():
        for i, f in enumerate(ds, 1):
            for lang in ('vi', 'en'):
                with open(os.path.join(RA, f'{bai}-{i}-{lang}.svg'), 'w', encoding='utf-8') as fh:
                    fh.write(f(lang == 'en'))
    print('Đã vẽ', sum(len(v) for v in HINH.values()) * 2, 'hình ->', RA)


if __name__ == '__main__':
    main()
