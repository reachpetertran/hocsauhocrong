"""Sinh trang tĩnh hocsauhocrong.com (tiếng Việt).

    python3 _build/build.py            # bản công khai -> public/ (chỉ bài trang_thai: da_dang)
    python3 _build/build.py --preview  # bản xem thử -> _preview/ (có cả nháp, gắn noindex)

Build DỪNG (thoát mã 1) khi một bài định đăng vi phạm quy tắc dự án:
thiếu trường front matter, còn nhãn [Cần kiểm chứng], thiếu ghi "chưa dạy thử",
bài nhạy cảm chưa có ngày Peter duyệt (duyet_ngay).
"""
import argparse
import datetime as dt
import html
import json
import os
import re
import shutil
import sys

import markdown
import yaml

GOC = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SITE = 'https://hocsauhocrong.com'
TEN = 'hocsauhocrong.com'
GIAY_PHEP = ('CC BY-NC-SA 4.0', 'https://creativecommons.org/licenses/by-nc-sa/4.0/')

TRUONG_BAI = ['id', 'khoa', 'cap', 'tieu_de', 'mo_ta', 'tuoi', 'phut', 'muc_tieu', 'trang_thai', 'nguon', 'kiem_ngay']
NHAN_CAM = ['[Cần kiểm chứng]']
NHAN = {'Đã xác nhận': 'xac-nhan', 'Suy luận': 'suy-luan', 'Cần kiểm chứng': 'can-kiem-chung',
        'Ví dụ giả định': 'suy-luan', 'chưa dạy thử': 'can-kiem-chung'}
TIEN_TO = [('toan-', 'toan'), ('kh-', 'khoa-hoc'), ('su-', 'hoi-nguon'), ('n', 'hoi-nguon'),
           ('doc-', 'doc-p4c'), ('p', 'doc-p4c'), ('cd-', 'cong-dan')]

NAV = [('/', 'Trang chủ'), ('/hoc-cung-con/', 'Học cùng con'), ('/cach-hoc-cach-nghi/', 'Cách học, cách nghĩ'),
       ('/gioi-thieu/', 'Giới thiệu')]
ANH_EM = [('daynentang.com', 'https://daynentang.com'), ('anuongvandong.com', 'https://anuongvandong.com'),
          ('tamhonkhoe.com', 'https://tamhonkhoe.com'), ('tienganhcanban.com', 'https://tienganhcanban.com'),
          ('kynanglamviec.com', 'https://kynanglamviec.com'), ('trachnhiemxahoi.com', 'https://trachnhiemxahoi.com')]
HEADERS = '''/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), interest-cohort=()
  Content-Security-Policy: default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'none'
  X-Frame-Options: DENY
/lessons.json
  Access-Control-Allow-Origin: *
'''
e = html.escape


class LoiNoiDung(Exception):
    pass


def mach_cua(ma):
    for t, m in TIEN_TO:
        if ma.startswith(t) and (len(t) > 1 or ma[len(t):].isdigit()):
            return m
    return None


class Bai:
    def __init__(self, path):
        raw = open(path, encoding='utf-8').read()
        m = re.match(r'^---\n(.*?)\n---\n(.*)$', raw, re.S)
        if not m:
            raise LoiNoiDung(f'{path}: thiếu front matter')
        self.meta = yaml.safe_load(m.group(1)) or {}
        self.md = m.group(2)
        self.path = os.path.relpath(path, GOC)
        self.id = str(self.meta.get('id', ''))
        self.mach = mach_cua(self.id)
        self.url = f'/{self.mach}/{self.id}/'
        self.title = str(self.meta.get('tieu_de', ''))

    @property
    def dang(self):
        return self.meta.get('trang_thai') == 'da_dang'


def doc_bai():
    thu_muc = os.path.join(GOC, 'content', 'bai')
    return [Bai(os.path.join(thu_muc, f)) for f in sorted(os.listdir(thu_muc)) if f.endswith('.md')]


def kiem_tra(b):
    loi = [f'thiếu trường {k}' for k in TRUONG_BAI if b.meta.get(k) in (None, '', [])]
    if not b.mach:
        loi.append('mã bài không thuộc mạch nào')
    for n in NHAN_CAM:
        if n in b.md:
            loi.append(f'còn nhãn {n}')
    if b.meta.get('nhay_cam') and not b.meta.get('duyet_ngay'):
        loi.append('bài nhạy cảm chưa có duyet_ngay (Peter duyệt từng bài)')
    if b.mach in ('hoi-nguon', 'cong-dan') and not b.meta.get('duyet_ngay'):
        loi.append('bài Hỏi nguồn / Công dân phải có duyet_ngay')
    if 'chua_day_thu' not in b.meta:
        loi.append('thiếu cờ chua_day_thu')
    return loi


def md_html(text):
    out = markdown.markdown(text, extensions=['tables', 'attr_list', 'sane_lists'])
    out = out.replace('<table>', '<div class="table-wrap"><table>').replace('</table>', '</table></div>')

    def nhan(m):
        lop = NHAN.get(m.group(1))
        return f'<span class="nhan {lop}">{e(m.group(1))}</span>' if lop else m.group(0)
    return re.sub(r'\[([^\[\]]{3,40})\](?!\()', nhan, out)


def trang(out, path, title, desc, body, current=None, preview=False, nhap=False, toan=False):
    cur = ' aria-current="page"'
    nav = ''.join(f'<a href="{h}"{cur if h == current else ""}>{t}</a>' for h, t in NAV)
    full = title if TEN in title else f'{title} – {TEN}'
    robots = '<meta name="robots" content="noindex, nofollow">\n' if preview else ''
    banner = ('<div class="nhap-banner"><div class="wrap"><p><strong>BẢN NHÁP</strong> – chưa đăng công khai.'
              '</p></div></div>') if nhap else ''
    anh_em = ' · '.join(f'<a href="{u}">{t}</a>' for t, u in ANH_EM)
    foot = (f'<div><p><strong>{TEN}</strong> – Học sâu, học rộng. Bài học cùng con 20 phút, không màn hình, '
            f'và cách học, cách nghĩ cho người lớn. Miễn phí.</p>'
            f'<p>Không quảng cáo, không cookie, không theo dõi, không tài khoản.</p></div>'
            f'<div><p><a href="/gioi-thieu/">Giới thiệu</a> · <a href="/nguon-va-giay-phep/">Nguồn và giấy phép</a>'
            f' · <a href="/rieng-tu/">Quyền riêng tư</a></p>'
            f'<p>Nội dung: <a href="{GIAY_PHEP[1]}" rel="license noopener">{GIAY_PHEP[0]}</a> · Peter Tran. '
            f'Logo và tên giữ mọi quyền.</p></div>'
            f'<div><p>Trang anh em: {anh_em}</p></div>')
    doc = f'''<!doctype html>
<html lang="vi" data-site="hocsauhocrong" data-muc="giadinh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<meta name="author" content="Peter Tran">
{robots}<link rel="canonical" href="{SITE}{path}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#1b2a41">
<meta property="og:title" content="{e(full)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/assets/logo/hocsauhocrong-logo-1024.png">
<link rel="stylesheet" href="/assets/style.css">
<script src="/assets/in.js" defer></script>
</head>
<body>
<a class="skip" href="#noi-dung">Bỏ qua, đến nội dung</a>
{banner}<header class="site-head">
  <div class="wrap">
    <a class="brand" href="/"><img src="/assets/logo/hocsauhocrong-icon.svg" alt="" width="40" height="40">Học sâu, học rộng</a>
    <nav class="nav" aria-label="Điều hướng chính">{nav}</nav>
  </div>
</header>
<main id="noi-dung"{' class="toan"' if toan else ''}><div class="wrap">
{body}
</div></main>
<footer class="site-foot"><div class="wrap"><div class="cols">{foot}</div></div></footer>
</body>
</html>
'''
    dich = os.path.join(out, path.lstrip('/'))
    if path.endswith('/'):
        dich = os.path.join(dich, 'index.html')
    os.makedirs(os.path.dirname(dich), exist_ok=True)
    with open(dich, 'w', encoding='utf-8') as f:
        f.write(doc)


# ---------- Hình cây ở trang chủ: tán = 5 mạch, rễ = cách học, cách nghĩ ----------
def hinh_cay(mach):
    vi_tri = [(92, 236), (186, 128), (300, 80), (414, 128), (508, 236)]
    mau = {'m-toan': '#fff1c2', 'm-kh': '#dcedf5', 'm-su': '#efe3d6', 'm-doc': '#fde3e9', 'm-cd': '#e3e7f3'}
    ink = '#1f2a48'
    s = (f'<path d="M286 300 L292 180 H308 L314 300Z" fill="#8a6a4f" stroke="{ink}" stroke-width="3"/>'
         f'<path d="M300 210 L196 140 M300 204 L404 140 M300 250 L110 240 M300 250 L490 240 M300 186 V110" '
         f'stroke="#8a6a4f" stroke-width="9" stroke-linecap="round"/>'
         f'<rect x="0" y="300" width="600" height="170" fill="#efe3d6"/>'
         f'<path d="M20 300 H580" stroke="{ink}" stroke-width="3"/>')
    re_ = ('<g stroke="#8a6a4f" stroke-width="7" fill="none" stroke-linecap="round">'
           '<path d="M300 300 V440"/><path d="M296 312 C250 340 210 372 190 420"/>'
           '<path d="M304 312 C350 340 390 372 410 420"/><path d="M300 360 C270 380 255 400 250 440"/>'
           '<path d="M300 356 C330 376 345 396 350 440"/><path d="M292 306 C220 320 150 340 100 380"/>'
           '<path d="M308 306 C380 320 450 340 500 380"/></g>')
    re_ += (f'<a href="/cach-hoc-cach-nghi/" aria-label="Cách học, cách nghĩ"><g class="k">'
          f'<rect x="150" y="388" width="300" height="56" rx="16" fill="#fff" stroke="{ink}" stroke-width="3"/>'
          f'<text x="300" y="423" text-anchor="middle" font-size="22">Rễ: Cách học, cách nghĩ</text></g></a>')
    tan = ''
    for (x, y), m in zip(vi_tri, mach):
        dong = m['ten'].rsplit(' ', 1) if len(m['ten']) > 9 else [m['ten']]
        chu = ''.join(f'<text x="{x}" y="{y + 7 - 12 * (len(dong) - 1) + 24 * i}" text-anchor="middle" '
                      f'font-size="21">{e(d)}</text>' for i, d in enumerate(dong))
        tan += (f'<a href="/{m["slug"]}/" aria-label="{e(m["ten"])}"><g class="k">'
                f'<circle cx="{x}" cy="{y}" r="62" fill="{mau[m["lop"]]}" stroke="{ink}" stroke-width="3"/>'
                f'{chu}</g></a>')
    return (f'<figure class="cay"><svg viewBox="0 0 600 460" role="group" aria-label="Cây học: tán là năm mạch '
            f'học cùng con, rễ là cách học, cách nghĩ">{s}{re_}{tan}</svg>'
            f'<figcaption>Tán rộng: năm mạch học cùng con. Rễ sâu: cách học, cách nghĩ. Bấm vào từng phần.</figcaption></figure>')


def the_mach(m, so_dang):
    trang_thai = f'{so_dang} bài đã đăng' if so_dang else 'Đang soạn'
    return (f'<a class="card {m["lop"]}" href="/{m["slug"]}/"><h3>{e(m["ten"])}</h3>'
            f'<p class="small">{e(m["mo_ta"])}</p><p class="small muted">Bậc {e(m["bac"])}</p>'
            f'<span class="tag soon">{trang_thai}</span></a>')


def build(out, preview):
    ds = doc_bai()
    loi_tong, dang = [], []
    for b in ds:
        if b.dang:
            loi = kiem_tra(b)
            if loi:
                loi_tong.append(f'{b.path}: ' + '; '.join(loi))
            dang.append(b)
        elif preview:
            dang.append(b)
    if loi_tong:
        raise LoiNoiDung('\n  ' + '\n  '.join(loi_tong))

    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out)
    shutil.copytree(os.path.join(GOC, 'assets'), os.path.join(out, 'assets'))
    for fn in ('favicon.svg', 'favicon.ico', 'apple-touch-icon.png'):
        shutil.copy(os.path.join(GOC, 'assets', 'logo', fn), os.path.join(out, fn))

    data = yaml.safe_load(open(os.path.join(GOC, 'data', 'mach.yaml'), encoding='utf-8'))
    mach, nhom = data['mach'], data['nhom_nguoi_lon']
    theo_id = {b.id: b for b in dang}
    da_co = set()

    # Trang bài
    for b in dang:
        m = b.meta
        muc_tieu = ''.join(f'<li>{e(str(x))}</li>' for x in (m.get('muc_tieu') or []))
        nhan_thu = ('<span class="nhan can-kiem-chung">chưa dạy thử</span>' if m.get('chua_day_thu', True)
                    else '<span class="nhan xac-nhan">đã dạy thử</span>')
        dau = (f'<div class="lesson-meta"><span>{e(str(m.get("phut", 20)))} phút</span>'
               f'<span>{e(str(m.get("tuoi", "")))} tuổi</span><span>Kiểm tra: {e(str(m.get("kiem_ngay", "")))}</span>'
               f'<span>Tác giả: Peter Tran</span></div>'
               f'<div class="print-row"><button class="btn btn-in" type="button" data-in>In 1 trang A4</button> {nhan_thu}</div>'
               + (f'<div class="box"><p><strong>Con làm được:</strong></p><ul>{muc_tieu}</ul></div>' if muc_tieu else ''))
        body = f'<article class="lesson"><h1>{e(b.title)}</h1>{dau}{md_html(b.md)}</article>'
        trang(out, b.url, b.title, str(m.get('mo_ta', b.title)), body, preview=preview, nhap=not b.dang)
        da_co.add(b.url)

    # Trang mạch
    for mc in mach:
        s = (f'<p class="eyebrow"><a href="/hoc-cung-con/">Học cùng con</a> · Bậc {e(mc["bac"])}</p>'
             f'<h1>{e(mc["ten"])}</h1><p class="lead">{e(mc["gioi_thieu"])}</p>')
        if mc.get('nhay_cam'):
            s += ('<div class="box"><p>Mạch này đang soạn. Mỗi bài được đọc duyệt riêng trước khi đăng.</p></div>')
        else:
            s += ('<p class="small muted">Danh sách dưới đây là <strong>dự kiến</strong> và có thể đổi. '
                  'Bài có link là bài đã đăng.</p>')
            for c in mc.get('cap', []):
                items = ''
                for x in c['bai']:
                    b = theo_id.get(x['ma'])
                    ten = f'<a href="{b.url}">{e(x["ten"])}</a>' if b else e(x['ten'])
                    if b and not b.dang:
                        ten += ' <span class="tag soon">nháp</span>'
                    items += (f'<li><span class="ma">{e(x["ma"])}</span><span>{ten}'
                              f'<span class="lam">Con làm được: {e(x["lam"])}</span></span></li>')
                s += f'<h2 class="cap-h">{e(c["ten"])}</h2><ul class="ds-bai">{items}</ul>'
        if mc['slug'] == 'toan':
            s += ('<p class="small">Bài về tiền và đi chợ của trẻ: xem <a href="https://daynentang.com">daynentang.com</a>.</p>')
        trang(out, f'/{mc["slug"]}/', mc['ten'], mc['mo_ta'], s, preview=preview)
        da_co.add(f'/{mc["slug"]}/')

    dem = {mc['slug']: sum(1 for b in dang if b.mach == mc['slug'] and b.dang) for mc in mach}
    luoi = '<div class="mach">' + ''.join(the_mach(mc, dem[mc['slug']]) for mc in mach) + '</div>'

    # Trang chủ
    chu = (
        '<section class="band hero-cay"><div class="rong"><div>'
        '<p class="eyebrow">Miễn phí · không màn hình · 20 phút</p><h1>Học sâu, học rộng</h1>'
        '<p class="lead">Mỗi tuần vài buổi 20 phút. Bố mẹ cầm một trang giấy là dạy được. '
        'Con hiểu sâu một ý, rồi nối được nó với thế giới rộng hơn.</p>'
        '<div class="cta"><a class="btn primary" href="/hoc-cung-con/">Học cùng con</a>'
        '<a class="btn" href="/cach-hoc-cach-nghi/">Cách học, cách nghĩ</a></div></div>'
        + hinh_cay(mach) + '</div></section>'
        '<section class="band"><div class="rong"><h2>Năm mạch học cùng con</h2>' + luoi +
        '<div class="two"><div class="card"><h3>Một bài trông thế nào?</h3><ul class="small">'
        '<li>Vừa một trang A4, 20–25 phút, có bản rút gọn 10 phút.</li>'
        '<li>Một mục tiêu đo được: con làm được gì sau buổi học.</li>'
        '<li>Câu hỏi cho con kèm câu trả lời mẫu cho bố mẹ.</li>'
        '<li>Vật liệu có sẵn trong nhà, có mục An toàn.</li></ul></div>'
        '<div class="card"><h3>Site này không làm gì</h3><ul class="small">'
        '<li>Không dạy lại bài trên lớp, không giải bài tập sách giáo khoa.</li>'
        '<li>Không hứa tăng điểm.</li><li>Không tài khoản, quảng cáo, cookie, theo dõi, điểm thưởng.</li>'
        '</ul></div></div>'
        '<p class="small muted">Bài đang được viết theo từng đợt và dạy thử trong gia đình trước khi đăng.</p>'
        '</div></section>')
    trang(out, '/', 'Học sâu, học rộng – hocsauhocrong.com',
          'Bài học cùng con 20 phút, không màn hình: Toán, Khoa học, Hỏi nguồn, Đọc và P4C, Công dân nhỏ. '
          'Và cách học, cách nghĩ cho người lớn. Miễn phí.', chu, '/', preview, toan=True)
    da_co.add('/')

    trang(out, '/hoc-cung-con/', 'Học cùng con', 'Năm mạch học cùng con, mỗi bài 20 phút, không màn hình.',
          '<h1>Học cùng con</h1><p class="lead">Dành cho bố mẹ dạy con 6–18 tuổi tại nhà. Mỗi bài 20 phút, '
          'in vừa một trang A4. Bài bổ trợ cho trường, không thay bài trên lớp.</p>' + luoi +
          '<h2>Bậc tuổi</h2><div class="table-wrap"><table><thead><tr><th>Bậc</th><th>Tuổi</th><th>Lớp</th></tr>'
          '</thead><tbody><tr><td>A</td><td>2–5</td><td>Mầm non</td></tr><tr><td>B</td><td>6–8</td><td>1–3</td></tr>'
          '<tr><td>C</td><td>9–11</td><td>4–5</td></tr><tr><td>D</td><td>12–15</td><td>6–9</td></tr>'
          '<tr><td>E</td><td>16–18</td><td>10–12</td></tr></tbody></table></div>'
          '<h2>Chủ đề ở trang anh em</h2><ul><li>Tiền, thói quen, giá trị: <a href="https://daynentang.com">daynentang.com</a></li>'
          '<li>Ăn uống, vận động, giấc ngủ: <a href="https://anuongvandong.com">anuongvandong.com</a></li>'
          '<li>Tiếng Anh: <a href="https://tienganhcanban.com">tienganhcanban.com</a></li></ul>',
          '/hoc-cung-con/', preview)
    da_co.add('/hoc-cung-con/')

    the_nhom = ''.join(f'<div class="card"><h3>{e(n["ten"])}</h3><p class="small">{e(n["y"])}</p>'
                       f'<span class="tag soon">Đang nghiên cứu</span></div>' for n in nhom)
    trang(out, '/cach-hoc-cach-nghi/', 'Cách học, cách nghĩ',
          'Cách học sâu, học rộng, ghi chú và tự học suốt đời cho người lớn và học sinh lớn.',
          '<h1>Cách học, cách nghĩ</h1><p class="lead">Cho người lớn và học sinh từ lớp 10. Bố mẹ học cách hỏi, '
          'cách nhớ, rồi dùng chính cách đó khi học cùng con.</p><div class="grid">' + the_nhom + '</div>'
          '<p class="small muted">Các ý trên là hướng dự kiến. Phần này sẽ có bài sau khi nghiên cứu xong.</p>',
          '/cach-hoc-cach-nghi/', preview)
    da_co.add('/cach-hoc-cach-nghi/')

    trang(out, '/gioi-thieu/', 'Giới thiệu', 'Học sâu, học rộng là gì, ai viết, viết thế nào.',
          '<h1>Giới thiệu</h1><p class="lead">Học sâu, học rộng là trang tự học miễn phí của Peter Tran, '
          'cùng nhóm với daynentang.com.</p><h2>Hai phần</h2><ul>'
          '<li><strong>Học cùng con</strong>: bài 20 phút để bố mẹ dạy con ở nhà. Làm trước.</li>'
          '<li><strong>Cách học, cách nghĩ</strong>: cho người lớn và học sinh lớn. Làm sau.</li></ul>'
          '<h2>Cách viết</h2><ul><li>Viết từng đợt 4 bài, dạy thử trong gia đình, sửa rồi mới viết tiếp. '
          'Bài chưa dạy thử ghi rõ "chưa dạy thử".</li>'
          '<li>Không bịa số liệu, nghiên cứu hay đường link. Thông tin trong bài có nhãn: Đã xác nhận (kèm nguồn), '
          'Suy luận.</li><li>Dùng đúng thuật ngữ sách giáo khoa; chỗ chưa đối chiếu không được đăng.</li>'
          '<li>An toàn trước: không điện lưới, pin lithium, nước sôi, lửa, hoá chất tẩy rửa.</li></ul>'
          '<h2>Có dùng AI</h2><p>Bài được soạn với sự hỗ trợ của công cụ AI. Peter Tran đọc duyệt và chịu trách nhiệm '
          'nội dung.</p>', '/gioi-thieu/', preview)
    da_co.add('/gioi-thieu/')

    trang(out, '/nguon-va-giay-phep/', 'Nguồn và giấy phép', 'Giấy phép nội dung và cách dùng lại bài.',
          f'<h1>Nguồn và giấy phép</h1><p>Nội dung bài viết dùng giấy phép <a href="{GIAY_PHEP[1]}" '
          f'rel="license noopener">{GIAY_PHEP[0]}</a>: được chia sẻ và chuyển thể, ghi tên Peter Tran và '
          f'hocsauhocrong.com, không dùng vào mục đích thương mại, giữ cùng giấy phép.</p>'
          f'<p>Logo và tên "Học sâu, học rộng" giữ mọi quyền. Phông chữ Baloo 2 và Be Vietnam Pro dùng giấy phép SIL OFL, '
          f'tự host trên site.</p><p>Tài liệu của người khác chỉ được dịch hoặc chuyển thể khi giấy phép cho phép. '
          f'Còn lại, bài chỉ dẫn link. Nguồn của từng bài ghi ở cuối bài.</p>'
          f'<h2>Cho ứng dụng</h2><p>Danh sách bài đã đăng ở dạng máy đọc: <a href="/lessons.json">/lessons.json</a>.</p>',
          None, preview)
    da_co.add('/nguon-va-giay-phep/')

    trang(out, '/rieng-tu/', 'Quyền riêng tư', 'Site không thu thập dữ liệu.',
          '<h1>Quyền riêng tư</h1><p>Site không có tài khoản, không cookie, không quảng cáo, không công cụ theo dõi, '
          'không bình luận. Site không thu dữ liệu nào của bạn.</p><p>Site chạy trên Cloudflare Pages. Như mọi máy chủ '
          'web, Cloudflare có thể ghi nhật ký kỹ thuật (địa chỉ IP, thời điểm) để vận hành và chống tấn công.</p>',
          None, preview)
    da_co.add('/rieng-tu/')

    trang(out, '/404.html', 'Không tìm thấy trang', 'Trang không tồn tại.',
          '<h1>Không tìm thấy trang</h1><p>Trang này không có hoặc đã đổi địa chỉ.</p>'
          '<p><a class="btn primary" href="/">Về trang chủ</a></p>', None, preview)

    with open(os.path.join(out, '_headers'), 'w', encoding='utf-8') as f:
        f.write(HEADERS + ('  X-Robots-Tag: noindex, nofollow\n' if preview else ''))
    with open(os.path.join(out, 'robots.txt'), 'w', encoding='utf-8') as f:
        f.write('User-agent: *\nDisallow: /\n' if preview else f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
    homnay = dt.date.today().isoformat()
    with open(os.path.join(out, 'sitemap.xml'), 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                + ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{homnay}</lastmod></url>\n' for u in sorted(da_co))
                + '</urlset>\n')
    ghi_lessons_json(out, dang)
    return dang


def ghi_lessons_json(out, dang):
    """Định dạng chung v1 (file 06 mục D). Chỉ bài đã đăng; không xuất bài nhạy cảm chưa duyệt."""
    bai = []
    for b in sorted(dang, key=lambda x: (x.mach or '', x.meta.get('thu_tu', 999), x.id)):
        if not b.dang:
            continue
        m = b.meta
        bai.append(dict(id=f'{m["khoa"]}/{b.id}', khoa=m['khoa'], cap=m.get('cap'), tieu_de=b.title,
                        mo_ta=str(m.get('mo_ta', '')), muc_tieu=[str(x) for x in m.get('muc_tieu', [])],
                        tuoi=str(m.get('tuoi', '')), phut=m.get('phut'), url=SITE + b.url,
                        chua_day_thu=bool(m.get('chua_day_thu', True))))
    d = dict(phien_ban='v1', site=TEN, giay_phep=GIAY_PHEP[0], so_bai=len(bai), bai=bai)
    with open(os.path.join(out, 'lessons.json'), 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--preview', action='store_true')
    a = ap.parse_args()
    out = os.path.join(GOC, '_preview' if a.preview else 'public')
    try:
        dang = build(out, a.preview)
    except LoiNoiDung as err:
        print('DỪNG BUILD:', err, file=sys.stderr)
        sys.exit(1)
    print(f'Đã build {len(dang)} bài -> {out}')


if __name__ == '__main__':
    main()
