"""Sinh trang tĩnh hocsauhocrong.com, song ngữ: tiếng Việt ở /, tiếng Anh ở /en/.

    python3 _build/build.py            # bản công khai -> public/ (chỉ bài trang_thai: da_dang)
    python3 _build/build.py --preview  # bản xem thử -> _preview/ (có cả nháp, gắn noindex)

Bài: content/bai/<id>.md (Việt) và content/en/<id>.md (Anh, cùng id hoặc pair: <id>).
Build DỪNG (thoát mã 1) khi một bài định đăng vi phạm quy tắc dự án:
thiếu trường front matter, còn nhãn [Cần kiểm chứng], thiếu cờ chua_day_thu,
bài nhạy cảm chưa có ngày Peter duyệt (duyet_ngay), bài Việt chưa có bản Anh đã đăng.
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
GIAY_PHEP = ('CC BY-NC-SA 4.0', 'https://creativecommons.org/licenses/by-nc-sa/4.0/')  # Peter duyệt 16/12/2026

TRUONG_BAI = ['id', 'khoa', 'cap', 'tieu_de', 'mo_ta', 'tuoi', 'phut', 'muc_tieu', 'trang_thai', 'kiem_ngay']
NHAN_CAM = ['[Cần kiểm chứng]', '[To verify]']
NHAN = {'Đã xác nhận': 'xac-nhan', 'Verified': 'xac-nhan', 'Suy luận': 'suy-luan', 'Inference': 'suy-luan',
        'Cần kiểm chứng': 'can-kiem-chung', 'To verify': 'can-kiem-chung',
        'Ví dụ giả định': 'suy-luan', 'Hypothetical example': 'suy-luan'}
TIEN_TO = [('toan-', 'toan'), ('kh-', 'khoa-hoc'), ('su-', 'hoi-nguon'), ('n', 'hoi-nguon'),
           ('doc-', 'doc-p4c'), ('p', 'doc-p4c'), ('cd-', 'cong-dan'), ('ch-', 'cach-hoc-cach-nghi'),
           ('tr-', 'cach-hoc-cach-nghi'), ('tl-', 'cach-hoc-cach-nghi'), ('hh-', 'cach-hoc-cach-nghi'), ('ks-', 'cach-hoc-cach-nghi'), ('tv-', 'cach-hoc-cach-nghi'),
           ('ln-', 'cach-hoc-cach-nghi'), ('tt-', 'cach-hoc-cach-nghi'), ('ls-', 'cach-hoc-cach-nghi'), ('hs-', 'cach-hoc-cach-nghi'),
           ('nk-', 'nha-khoa-hoc')]
CHCN = 'cach-hoc-cach-nghi'  # phần "Cách học, cách nghĩ" cho người lớn: bài ch-NN, URL /cach-hoc-cach-nghi/<id>/ và /en/how-to-learn/<id>/

# Trang cố định: khoá -> (đường dẫn Việt, đường dẫn Anh)
P = {'home': ('/', '/en/'), 'hcc': ('/hoc-cung-con/', '/en/learn-with-your-child/'),
     'chcn': ('/cach-hoc-cach-nghi/', '/en/how-to-learn/'), 'gt': ('/gioi-thieu/', '/en/about/'),
     'ngp': ('/nguon-va-giay-phep/', '/en/sources-and-license/'), 'rt': ('/rieng-tu/', '/en/privacy/'),
     'lt': ('/lo-trinh/', '/en/roadmap/'), 'mon': ('/cac-mon/', '/en/subjects/'),
     'nl': ('/nguoi-lon/', '/en/adults/'), 'tk': ('/tim-kiem/', '/en/search/'), 'hs': ('/hoc-sau/', '/en/deep-dives/')}
# Trang "theo lớp": bậc -> (đường dẫn Việt, Anh, tên Việt, tên Anh)
THEO_LOP = {'b': ('/theo-lop/lop-1-3/', '/en/by-grade/grades-1-3/', 'Lớp 1–3 (bậc B, 6–8 tuổi)', 'Grades 1–3 (level B, ages 6–8)'),
            'c': ('/theo-lop/lop-4-5/', '/en/by-grade/grades-4-5/', 'Lớp 4–5 (bậc C, 9–11 tuổi)', 'Grades 4–5 (level C, ages 9–11)'),
            'd': ('/theo-lop/lop-6-9/', '/en/by-grade/grades-6-9/', 'Lớp 6–9 (bậc D, 12–15 tuổi)', 'Grades 6–9 (level D, ages 12–15)'),
            'e': ('/theo-lop/lop-10-12/', '/en/by-grade/grades-10-12/', 'Lớp 10–12 (bậc E, 16–18 tuổi)', 'Grades 10–12 (level E, ages 16–18)')}
# "Đi sâu": bài Cách học, cách nghĩ -> bài thư viện môn liên quan (cầu nối theo khung đã duyệt)
DI_SAU = {'ch-01': ['tl-06', 'hh-01'], 'ch-02': ['tl-06', 'tl-07'], 'ch-03': ['tr-04', 'tl-03'], 'ch-04': ['tl-03', 'tl-08'],
          'ch-05': ['tr-01', 'ks-01'], 'ch-06': ['ks-02', 'tl-04'], 'ch-07': ['tv-01', 'hh-01'], 'ch-08': ['tl-02', 'ks-13'],
          'ch-09': ['tr-02', 'tl-06'], 'ch-10': ['tl-06', 'tl-07'], 'ch-11': ['tl-09', 'tl-07'], 'ch-12': ['tl-07', 'hh-08'],
          'ch-13': ['tl-08', 'tr-05'], 'ch-14': ['tl-08', 'tr-03'], 'ch-15': ['tl-10', 'tr-01'], 'ch-16': ['tr-05', 'ks-02']}
NAV = {'vi': [('home', 'Trang chủ'), ('hcc', 'Học cùng con'), ('nl', 'Người lớn tự học'), ('lt', 'Lộ trình'), ('tk', 'Tìm bài'),
              ('gt', 'Giới thiệu')],
       'en': [('home', 'Home'), ('hcc', 'Learn with your child'), ('nl', 'Adults'), ('lt', 'Roadmap'), ('tk', 'Search'),
              ('gt', 'About')]}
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
import hashlib
PHIEN_BAN_CSS = hashlib.sha1(b''.join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', f), 'rb').read() for f in ('style.css', 'in.js'))).hexdigest()[:8]
NHANH = {}  # mục lục thả xuống: khoá -> [(đường dẫn vi, en, tên vi, tên en, thụt)], điền trong build()
MON_NAV = []  # [(đường dẫn vi, đường dẫn en, tên vi, tên en)] – nhánh "Các môn" trên mục lục, điền trong build()


class LoiNoiDung(Exception):
    pass


def mach_cua(ma):
    for t, m in TIEN_TO:
        if ma.startswith(t) and (len(t) > 1 or ma[len(t):].isdigit()):
            return m
    return None


class Bai:
    def __init__(self, path, lang, slug_en):
        raw = open(path, encoding='utf-8').read()
        m = re.match(r'^---\n(.*?)\n---\n(.*)$', raw, re.S)
        if not m:
            raise LoiNoiDung(f'{path}: thiếu front matter')
        self.meta = yaml.safe_load(m.group(1)) or {}
        self.md = m.group(2).lstrip('\n')
        self.path = os.path.relpath(path, GOC)
        self.lang = lang
        self.id = str(self.meta.get('pair') or self.meta.get('id') or '')
        self.mach = mach_cua(self.id)
        self.url = (f'/{self.mach}/{self.id}/' if lang == 'vi'
                    else f'/en/{slug_en.get(self.mach, "x")}/{self.id}/')
        self.title = str(self.meta.get('tieu_de', ''))
        self.cap = None

    @property
    def dang(self):
        return self.meta.get('trang_thai') == 'da_dang'


def doc_bai(slug_en):
    ds = []
    for lang, thu in (('vi', 'bai'), ('en', 'en')):
        d = os.path.join(GOC, 'content', thu)
        if os.path.isdir(d):
            ds += [Bai(os.path.join(d, f), lang, slug_en) for f in sorted(os.listdir(d)) if f.endswith('.md')]
    vi = {b.id: b for b in ds if b.lang == 'vi'}
    for b in ds:
        if b.lang == 'en' and b.id in vi:
            b.cap, vi[b.id].cap = vi[b.id], b
    return ds


def kiem_tra(b):
    loi = []
    if b.lang == 'vi':
        loi += [f'thiếu trường {k}' for k in TRUONG_BAI if b.meta.get(k) in (None, '', [])]
        if 'chua_day_thu' not in b.meta:
            loi.append('thiếu cờ chua_day_thu')
        if b.meta.get('nhay_cam') and not b.meta.get('duyet_ngay'):
            loi.append('bài nhạy cảm chưa có duyet_ngay (Peter duyệt từng bài)')
        if b.mach in ('hoi-nguon', 'cong-dan') and not b.meta.get('duyet_ngay'):
            loi.append('bài Hỏi nguồn / Công dân phải có duyet_ngay')
        if not b.cap or not b.cap.dang:
            loi.append('chưa có bản tiếng Anh đã đăng (content/en/<id>.md)')
    elif not b.cap:
        loi.append('bản Anh không khớp bài Việt nào')
    if not b.mach:
        loi.append('mã bài không thuộc mạch nào')
    for n in NHAN_CAM:
        if n in b.md:
            loi.append(f'còn nhãn {n}')
    return loi


def md_html(text):
    text = re.sub(r'^  (?=[-*] )', '    ', text, flags=re.M)  # danh sách lồng thụt 2 dấu cách -> 4
    out = markdown.markdown(text, extensions=['tables', 'attr_list', 'sane_lists'])
    out = out.replace('<table>', '<div class="table-wrap"><table>').replace('</table>', '</table></div>')
    # Giá tham khảo đồ cần mua (17/12/2026): hiện trên web, ẩn khi in để bài vẫn vừa 1 trang A4
    out = re.sub(r'<p>(<strong>(?:Giá tham khảo|Reference prices)</strong>)', r'<p class="small no-print">\1', out)

    def nhan(m):
        lop = NHAN.get(m.group(1))
        return f'<span class="nhan {lop}">{e(m.group(1))}</span>' if lop else m.group(0)
    return re.sub(r'\[([^\[\]]{3,40})\](?!\()', nhan, out)


def trang(out, path, title, desc, body, lang='vi', alt=None, current=None, preview=False, nhap=False, toan=False):
    en = lang == 'en'
    cur = ' aria-current="page"'
    def muc(k, t):
        if NHANH.get(k):
            dang_o = bool(current) and any(current.startswith(m[en]) for m in NHANH[k] if m[en] not in ('/', ''))
            con = ''.join((f'<span class="nav-nhan">{e(m[2 + en])}</span>' if m[4] == 'nhan' else
                           f'<a href="{m[en]}"{" class=thut" if m[4] else ""}{cur if m[en] == current else ""}>{e(m[2 + en])}</a>')
                          for m in NHANH[k])
            return (f'<details class="nav-nhanh"><summary{" class=dang-o" if dang_o else ""}>{t}</summary>'
                    f'<div class="nav-con">{con}</div></details>')
        return f'<a href="{P[k][en]}"{cur if P[k][en] == current else ""}>{t}</a>'
    nav = ''.join(muc(k, t) for k, t in NAV[lang])
    if en:
        nav += f'<a class="lang" href="{alt or "/"}" hreflang="vi" lang="vi">Tiếng Việt</a>'
    else:
        nav += f'<a class="lang" href="{alt or "/en/"}" hreflang="en" lang="en">English</a>'
    full = title if TEN in title else f'{title} – {TEN}'
    robots = '<meta name="robots" content="noindex, nofollow">\n' if preview else ''
    hreflang = ''
    if alt:
        vi_p, en_p = (alt, path) if en else (path, alt)
        hreflang = (f'<link rel="alternate" hreflang="vi" href="{SITE}{vi_p}">\n'
                    f'<link rel="alternate" hreflang="en" href="{SITE}{en_p}">\n'
                    f'<link rel="alternate" hreflang="x-default" href="{SITE}{vi_p}">\n')
    banner = ''
    if nhap:
        banner = ('<div class="nhap-banner"><div class="wrap"><p><strong>DRAFT</strong> – not published.</p></div></div>'
                  if en else '<div class="nhap-banner"><div class="wrap"><p><strong>BẢN NHÁP</strong> – chưa đăng '
                  'công khai.</p></div></div>')
    anh_em = ' · '.join(f'<a href="{u}">{t}</a>' for t, u in ANH_EM)
    if en:
        skip, nav_lab, brand = 'Skip to content', 'Main navigation', TEN
        foot = (f'<div><p><strong>{TEN}</strong> – Learn Deep, Learn Wide. 20-minute, screen-free lessons to do '
                f'with your child, and ways of learning and thinking for adults. Free.</p>'
                f'<p>No ads, no cookies, no tracking, no accounts.</p></div>'
                f'<div><p><a href="{P["gt"][1]}">About</a> · <a href="{P["ngp"][1]}">Sources and license</a> · '
                f'<a href="{P["rt"][1]}">Privacy</a></p>'
                f'<p>Content: <a href="{GIAY_PHEP[1]}" rel="license noopener">{GIAY_PHEP[0]}</a> · Peter Tran. '
                f'Logo and name: all rights reserved.</p></div>'
                f'<div><p>Sister sites: {anh_em}</p><p>The Vietnamese version is the original.</p></div>')
    else:
        skip, nav_lab, brand = 'Bỏ qua, đến nội dung', 'Điều hướng chính', TEN
        foot = (f'<div><p><strong>{TEN}</strong> – Học sâu, học rộng. Bài học cùng con 20 phút, không màn hình, '
                f'và cách học, cách nghĩ cho người lớn. Miễn phí.</p>'
                f'<p>Không quảng cáo, không cookie, không theo dõi, không tài khoản.</p></div>'
                f'<div><p><a href="{P["gt"][0]}">Giới thiệu</a> · <a href="{P["ngp"][0]}">Nguồn và giấy phép</a>'
                f' · <a href="{P["rt"][0]}">Quyền riêng tư</a></p>'
                f'<p>Nội dung: <a href="{GIAY_PHEP[1]}" rel="license noopener">{GIAY_PHEP[0]}</a> · Peter Tran. '
                f'Logo và tên giữ mọi quyền.</p></div>'
                f'<div><p>Trang anh em: {anh_em}</p></div>')
    doc = f'''<!doctype html>
<html lang="{lang}" data-site="hocsauhocrong" data-muc="giadinh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<meta name="author" content="Peter Tran">
{robots}<link rel="canonical" href="{SITE}{path}">
{hreflang}<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#1b2a41">
<meta property="og:title" content="{e(full)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/assets/logo/hocsauhocrong-logo-1024.png">
<link rel="stylesheet" href="/assets/style.css?v={PHIEN_BAN_CSS}">
<script src="/assets/in.js?v={PHIEN_BAN_CSS}" defer></script>
</head>
<body>
<a class="skip" href="#noi-dung">{skip}</a>
{banner}<header class="site-head">
  <div class="wrap">
    <a class="brand" href="{P["home"][en]}"><img src="/assets/logo/hocsauhocrong-icon.svg" alt="" width="40" height="40">{brand}</a>
    <nav class="nav" aria-label="{nav_lab}">{nav}</nav>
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


def khoi_hinh(ma, lang):
    """Dải hình minh họa của bài: assets/hinh/<mã>-<n>-<lang>.svg (SVG do thread viết bài vẽ, nguồn ở /mnt/project-files/dot1/hinh/)."""
    thu_muc = os.path.join(GOC, 'assets', 'hinh')
    if not os.path.isdir(thu_muc):
        return ''
    tep = sorted(f for f in os.listdir(thu_muc) if re.fullmatch(rf'{re.escape(ma)}-\d+-{lang}\.svg', f))
    out = ''
    for f in tep:
        noi = open(os.path.join(thu_muc, f), encoding='utf-8').read()
        t = re.search(r'<title[^>]*>(.*?)</title>', noi, re.S)
        d = re.search(r'<desc[^>]*>(.*?)</desc>', noi, re.S)
        tieu = html.unescape(t.group(1)).strip() if t else ''
        alt = html.unescape(d.group(1)).strip() if d else tieu
        out += (f'<figure><img src="/assets/hinh/{f}" alt="{e(alt)}" width="360" height="220" loading="lazy">'
                f'<figcaption>{e(tieu)}</figcaption></figure>')
    return f'<div class="figs">{out}</div>' if out else ''


def murl(m, en):
    return f'/en/{m["slug_en"]}/' if en else f'/{m["slug"]}/'


# ---------- Hình cây ở trang chủ: tán = 6 mạch, rễ (kiểu cây đa) = cách học, cách nghĩ ----------
def hinh_cay(mach, en):
    vi_tri = [(66, 232), (150, 140), (240, 74), (360, 74), (450, 140), (534, 232)]
    mau = {'m-toan': '#fff1c2', 'm-kh': '#dcedf5', 'm-su': '#efe3d6', 'm-doc': '#fde3e9', 'm-cd': '#e3e7f3', 'm-nk': '#e1f2e7'}
    ink, nau, G = '#1f2a48', '#8a6a4f', 290
    s = (f'<rect x="0" y="{G}" width="600" height="180" fill="#efe3d6"/>'
         f'<path d="M300 206 L170 140 M300 200 L430 140 M300 240 L90 230 M300 240 L510 230 M300 186 L250 100 M300 186 L350 100" '
         f'stroke="{nau}" stroke-width="9" stroke-linecap="round"/>'
         f'<g stroke="{nau}" stroke-width="4" stroke-linecap="round">'
         + ''.join(f'<path d="M{x} {y} V{G}"/>' for x, y in ((150, 232), (200, 234), (250, 238), (350, 238), (400, 234), (450, 232)))
         + f'</g><path d="M274 {G} C286 {G - 20} 290 {G - 60} 292 176 H308 C310 {G - 60} 314 {G - 20} 326 {G}Z" '
         f'fill="{nau}" stroke="{ink}" stroke-width="3"/>'
         f'<path d="M20 {G} H580" stroke="{ink}" stroke-width="3"/>')
    re_ = (f'<g stroke="{nau}" fill="none" stroke-linecap="round">'
           f'<path d="M286 {G + 4} C220 300 120 306 30 318" stroke-width="7"/>'
           f'<path d="M314 {G + 4} C380 300 480 306 570 318" stroke-width="7"/>'
           f'<path d="M290 {G + 8} C240 330 170 360 110 400" stroke-width="6"/>'
           f'<path d="M310 {G + 8} C360 330 430 360 490 400" stroke-width="6"/>'
           f'<path d="M296 {G + 10} C280 340 250 380 230 440" stroke-width="5"/>'
           f'<path d="M304 {G + 10} C320 340 350 380 370 440" stroke-width="5"/>'
           f'<path d="M160 303 C140 330 130 350 126 370" stroke-width="3.5"/>'
           f'<path d="M440 303 C460 330 470 350 474 370" stroke-width="3.5"/>'
           f'<path d="M80 313 C64 330 56 346 54 360" stroke-width="3"/>'
           f'<path d="M520 313 C536 330 544 346 546 360" stroke-width="3"/></g>')
    nhan = 'Roots: how to learn, how to think' if en else 'Rễ: Cách học, cách nghĩ'
    re_ += (f'<a href="{P["chcn"][en]}" aria-label="{e(nhan)}"><g class="k">'
            f'<rect x="120" y="392" width="360" height="56" rx="16" fill="#fff" stroke="{ink}" stroke-width="3"/>'
            f'<text x="300" y="427" text-anchor="middle" font-size="{20 if en else 22}">{e(nhan)}</text></g></a>')
    tan = ''
    for (x, y), m in zip(vi_tri, mach):
        ten = m['ten_en'] if en else m['ten']
        dong = ten.rsplit(' ', 1) if len(ten) > 9 else [ten]
        if en and ten.startswith('Asking'):
            dong = ['Asking about', 'sources']
        chu = ''.join(f'<text x="{x}" y="{y + 7 - 12 * (len(dong) - 1) + 24 * i}" text-anchor="middle" '
                      f'font-size="{15 if len(d) > 11 else (17 if len(d) > 9 else 19)}">{e(d)}</text>' for i, d in enumerate(dong))
        tan += (f'<a href="{murl(m, en)}" aria-label="{e(ten)}"><g class="k">'
                f'<circle cx="{x}" cy="{y}" r="54" fill="{mau[m["lop"]]}" stroke="{ink}" stroke-width="3"/>'
                f'{chu}</g></a>')
    lab = ('Learning tree: the crown is six strands to learn with your child; the roots are how to learn and think'
           if en else 'Cây học: tán là sáu mạch học cùng con, rễ là cách học, cách nghĩ')
    cap = ('Wide crown: six strands to learn with your child. Deep roots that spread like a banyan tree: how to '
           'learn, how to think. Tap any part.' if en else
           'Tán rộng: sáu mạch học cùng con. Rễ sâu, lan toả như cây đa: cách học, cách nghĩ. Bấm vào từng phần.')
    return (f'<figure class="cay"><svg viewBox="0 0 600 460" role="group" aria-label="{lab}">{s}{re_}{tan}</svg>'
            f'<figcaption>{cap}</figcaption></figure>')


def the_mach(m, so_dang, en):
    if en:
        tt = f'{so_dang} published' if so_dang else 'In preparation'
        return (f'<a class="card {m["lop"]}" href="{murl(m, en)}"><h3>{e(m["ten_en"])}</h3>'
                f'<p class="small">{e(m["mo_ta_en"])}</p><p class="small muted">Level {e(m["bac_en"])}</p>'
                f'<span class="tag soon">{tt}</span></a>')
    tt = f'{so_dang} bài đã đăng' if so_dang else 'Đang soạn'
    return (f'<a class="card {m["lop"]}" href="{murl(m, en)}"><h3>{e(m["ten"])}</h3>'
            f'<p class="small">{e(m["mo_ta"])}</p><p class="small muted">Bậc {e(m["bac"])}</p>'
            f'<span class="tag soon">{tt}</span></a>')


def build(out, preview):
    data = yaml.safe_load(open(os.path.join(GOC, 'data', 'mach.yaml'), encoding='utf-8'))
    mach, nhom = data['mach'], data['nhom_nguoi_lon']
    mon = data.get('mon_nguoi_lon', [])  # Thư viện môn: Triết học tr-, Tâm lý học tl-, Hoá học hh-, Khoa học ks-, Thiên văn tv-
    SLUG_MON = [('triet-hoc', 'philosophy'), ('tam-ly-hoc', 'psychology'), ('hoa-hoc', 'chemistry'),
                ('vat-li-sinh-hoc', 'physics-biology'), ('thien-van-hoc', 'astronomy'),
                ('lien-nganh', 'cross-subject'), ('toan-hoc', 'mathematics'), ('lich-su', 'history')]
    MON_NAV.clear()
    for n, (sv, se) in zip(mon, SLUG_MON):
        n['duong_dan'] = (P['mon'][0] + sv + '/', P['mon'][1] + se + '/')
        MON_NAV.append((n['duong_dan'][0], n['duong_dan'][1], n['ten'], n['ten_en']))
    hs = data.get('hoc_sau', [])  # Học sâu: các cụm kiến thức nền (bài hs-NN), trang /hoc-sau/<cụm>/
    for n in hs:
        n['duong_dan'] = (P['hs'][0] + n['slug'] + '/', P['hs'][1] + n['slug_en'] + '/')
    NHANH.clear()
    NHANH['hcc'] = [(P['hcc'][0], P['hcc'][1], 'Tất cả 6 mạch', 'All 6 strands', 0)] + \
        [(murl(mc, False), murl(mc, True), mc['ten'], mc['ten_en'], 0) for mc in mach] + \
        [('', '', 'Theo lớp', 'By grade', 'nhan')] + \
        [(v[0], v[1], v[2].split(' (')[0], v[3].split(' (')[0], 1) for v in THEO_LOP.values()]
    NHANH['nl'] = [(P['nl'][0], P['nl'][1], 'Tổng quan', 'Overview', 0),
                   (P['chcn'][0], P['chcn'][1], 'Cách học, cách nghĩ', 'How to learn, how to think', 0),
                   ('', '', 'Thư viện môn', 'Subject library', 'nhan'),
                   (P['mon'][0], P['mon'][1], 'Tất cả các môn', 'All subjects', 1)] + \
        [(a, b_, c, d, 1) for a, b_, c, d in MON_NAV]
    if hs:
        NHANH['nl'] += [('', '', 'Học sâu', 'Deep dives', 'nhan'), (P['hs'][0], P['hs'][1], 'Tất cả các cụm', 'All clusters', 1)] + \
            [(n['duong_dan'][0], n['duong_dan'][1], n['ten'], n['ten_en'], 1) for n in hs]
    slug_en = {m['slug']: m['slug_en'] for m in mach}
    slug_en[CHCN] = 'how-to-learn'
    ds = doc_bai(slug_en)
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

    theo_id = {(b.lang, b.id): b for b in dang}
    # Thứ tự bài trong từng mạch / nhóm / môn, dùng cho "Bài trước · Bài sau"
    chuoi = [[x[0] for c in mc.get('cap', []) for x in c['bai']] for mc in mach] + \
        [[x[0] for x in n.get('bai', [])] for n in nhom] + [[x[0] for x in n.get('bai', [])] for n in mon] + \
        [[x[0] for x in n.get('bai', [])] for n in hs]
    vi_tri = {ma: ch for ch in chuoi for ma in ch}

    def lien_ket_cuoi(b, en):
        lang = 'en' if en else 'vi'
        s = ''
        di = [theo_id.get((lang, x)) for x in DI_SAU.get(b.id, [])]
        di = [x for x in di if x and x.dang]
        if di:
            s += (f'<div class="box di-sau no-print"><p><strong>{"Go deeper" if en else "Đi sâu"}:</strong> '
                  + ' · '.join(f'<a href="{x.url}">{e(x.title)}</a>' for x in di) + '</p></div>')
        ch = [x for x in vi_tri.get(b.id, []) if theo_id.get((lang, x)) and theo_id[(lang, x)].dang]
        if b.id in ch:
            i = ch.index(b.id)
            truoc = theo_id[(lang, ch[i - 1])] if i > 0 else None
            sau = theo_id[(lang, ch[i + 1])] if i + 1 < len(ch) else None
            if truoc or sau:
                s += '<nav class="truoc-sau no-print" aria-label="' + ('Previous and next' if en else 'Bài trước, bài sau') + '">'
                if truoc:
                    s += f'<a href="{truoc.url}">← {e(truoc.title)}</a>'
                if sau:
                    s += f'<a class="sau" href="{sau.url}">{e(sau.title)} →</a>'
                s += '</nav>'
        return s
    da_co = set()

    def hai(key, t, d, b, cur=True, **kw):
        """Ghi một trang ở cả hai ngôn ngữ. t, d, b là cặp (Việt, Anh)."""
        vi_p, en_p = P[key] if isinstance(key, str) else key
        trang(out, vi_p, t[0], d[0], b[0], 'vi', en_p, vi_p if cur else None, preview, **kw)
        trang(out, en_p, t[1], d[1], b[1], 'en', vi_p, en_p if cur else None, preview, **kw)
        da_co.update([vi_p, en_p])

    # Trang bài. Nếu thân bài đã có tiêu đề "# ..." thì dùng luôn, không chèn tiêu đề và hộp mục tiêu lần nữa.
    for b in dang:
        m, en = b.meta, b.lang == 'en'
        gm = (b.cap.meta if en and b.cap else m)
        chua = gm.get('chua_day_thu', True)
        nl = b.mach == CHCN
        chua_txt = ("not yet field-tested" if en else "chưa thử áp dụng") if nl else ("not yet tried at home" if en else "chưa dạy thử")
        nhan_thu = (f'<span class="nhan can-kiem-chung">{chua_txt}</span>' if chua
                    else f'<span class="nhan xac-nhan">{"tried at home" if en else "đã dạy thử"}</span>')
        nut = (f'<div class="print-row"><button class="btn btn-in" type="button" data-in>'
               f'{"Print on 1 A4 page" if en else "In 1 trang A4"}</button> {nhan_thu}</div>')
        if b.md.startswith('# '):
            body = md_html(b.md).replace("</h1>", "</h1>" + nut, 1)
            hinh = khoi_hinh(b.id, b.lang)
            if hinh:
                moc = ('<p><strong>Practice (' if en else '<p><strong>Bài tập áp dụng (') if nl else ('<p><strong>Talk (' if en else '<p><strong>Nói (')
                body = body.replace(moc, hinh + moc, 1) if moc in body else body + hinh
            body = f'<article class="lesson">{body}</article>'
        else:
            muc_tieu = ''.join(f'<li>{e(str(x))}</li>' for x in (m.get('muc_tieu') or []))
            dau = (f'<div class="lesson-meta"><span>{e(str(gm.get("phut", 20)))} {"minutes" if en else "phút"}</span>'
                   f'<span>{"Ages" if en else "Tuổi"} {e(str(gm.get("tuoi", "")))}</span>'
                   f'<span>{"Author" if en else "Tác giả"}: Peter Tran</span></div>' + nut
                   + (f'<div class="box"><p><strong>{"Your child can:" if en else "Con làm được:"}</strong></p>'
                      f'<ul>{muc_tieu}</ul></div>' if muc_tieu else ''))
            body = f'<article class="lesson"><h1>{e(b.title)}</h1>{dau}{md_html(b.md)}</article>'
        mon_cua_bai = next((n for n in mon if any(x[0] == b.id for x in n.get('bai', []))), None)
        cum_cua_bai = next((n for n in hs if any(x[0] == b.id for x in n.get('bai', []))), None)
        if cum_cua_bai:
            body = (f'<p class="small no-print"><a href="{P["hs"][en]}">{"Deep dives" if en else "Học sâu"}</a> › '
                    f'<a href="{cum_cua_bai["duong_dan"][en]}">{e(cum_cua_bai["ten_en" if en else "ten"])}</a></p>' + body)
        if mon_cua_bai:  # đường dẫn ngược: Các môn › Tên môn (ẩn khi in)
            body = (f'<p class="small no-print"><a href="{P["mon"][en]}">{"Subject library" if en else "Thư viện môn"}</a> › '
                    f'<a href="{mon_cua_bai["duong_dan"][en]}">{e(mon_cua_bai["ten_en" if en else "ten"])}</a></p>' + body)
        if b.dang:
            body += lien_ket_cuoi(b, en)
        alt = b.cap.url if b.cap and b.cap in dang else None
        trang(out, b.url, b.title, str(m.get('mo_ta', b.title)), body, b.lang, alt, preview=preview, nhap=not b.dang)
        da_co.add(b.url)

    def ds_bai(mc, en, chi_da_dang=False):
        """Danh sách bài dự kiến của một mạch, bài đã đăng có link.
        chi_da_dang: chỉ liệt kê bài đã đăng (mạch nhạy cảm: tên bài chưa duyệt không lên trang mạch)."""
        s = ''
        for c in mc.get('cap', []):
            items = ''
            for ma, t_vi, l_vi, t_en, l_en in c['bai']:
                bb = theo_id.get(('en' if en else 'vi', ma))
                if chi_da_dang and not (bb and bb.dang):
                    continue
                t = e(t_en if en else t_vi)
                ten = f'<a href="{bb.url}">{t}</a>' if bb else t
                if bb and not bb.dang:
                    ten += f' <span class="tag soon">{"draft" if en else "nháp"}</span>'
                elif bb and (bb.cap.meta if en and bb.cap else bb.meta).get('chua_day_thu', True):
                    ten += f' <span class="nhan can-kiem-chung">{"not yet tried at home" if en else "chưa dạy thử"}</span>'
                items += (f'<li><span class="ma">{e(ma)}</span><span>{ten}<span class="lam">'
                          f'{"Your child can" if en else "Con làm được"}: {e(l_en if en else l_vi)}</span></span></li>')
            s += f'<h3 class="cap-h">{e(c["ten_en" if en else "ten"])}</h3><ul class="ds-bai">{items}</ul>'
        return s

    # Trang mạch
    for mc in mach:
        bodies = []
        for en in (False, True):
            def k(a, b_):
                return b_ if en else a
            s = (f'<p class="eyebrow"><a href="{P["hcc"][en]}">{k("Học cùng con", "Learn with your child")}</a> · '
                 f'{k("Bậc", "Level")} {e(mc[k("bac", "bac_en")])}</p>'
                 f'<h1>{e(mc[k("ten", "ten_en")])}</h1><p class="lead">{e(mc[k("gioi_thieu", "gioi_thieu_en")])}</p>')
            if mc.get('nhay_cam'):
                co_bai = any(b.mach == mc['slug'] and b.dang for b in dang)
                if co_bai:
                    s += ('<div class="box"><p>' + k('Mỗi bài trong mạch này được đọc duyệt riêng trước khi đăng. '
                                                      'Dưới đây là các bài đã đăng.',
                                                      'Each lesson in this strand is reviewed on its own before it is '
                                                      'published. Below are the published lessons.') + '</p></div>')
                    s += ds_bai(mc, en, chi_da_dang=True).replace('<h3 class="cap-h">', '<h2 class="cap-h">').replace('</h3><ul', '</h2><ul')
                else:
                    s += ('<div class="box"><p>' + k('Mạch này đang soạn. Mỗi bài được đọc duyệt riêng trước khi đăng.',
                                                      'This strand is in preparation. Each lesson is reviewed on its own '
                                                      'before it is published.') + '</p></div>')
            else:
                s += ('<p class="small muted">' + k('Danh sách dưới đây là <strong>dự kiến</strong> và có thể đổi. '
                                                   'Bài có link là bài đã đăng.',
                                                   'The list below is <strong>planned</strong> and may change. '
                                                   'Linked titles are published.') + '</p>')
                s += ds_bai(mc, en).replace('<h3 class="cap-h">', '<h2 class="cap-h">').replace('</h3><ul', '</h2><ul')
            if mc['slug'] == 'toan':
                s += ('<p class="small">' + k('Bài về tiền và đi chợ của trẻ: xem', 'For lessons on money and shopping, see')
                      + ' <a href="https://daynentang.com">daynentang.com</a>.</p>')
            bodies.append(s)
        hai((murl(mc, False), murl(mc, True)), (mc['ten'], mc['ten_en']), (mc['mo_ta'], mc['mo_ta_en']),
            bodies, cur=False)

    dem = {mc['slug']: sum(1 for b in dang if b.mach == mc['slug'] and b.dang and b.lang == 'vi') for mc in mach}

    def luoi(en):
        return '<div class="mach">' + ''.join(the_mach(mc, dem[mc['slug']], en) for mc in mach) + '</div>'

    def bat_dau(en):
        def k(a, b_):
            return b_ if en else a
        def bac_b(b):
            khoa = str(b.meta.get('khoa', ''))
            if len(khoa) > 2 and khoa[-2] == '-' and khoa[-1] in 'bcde':
                return khoa[-1]
            return 'b' if str(b.meta.get('tuoi', '')) == '6-8' else None
        tuoi = {'b': '6–8', 'c': '9–11', 'd': '12–15', 'e': '16–18'}
        o = [(v[en], (v[3] if en else v[2]).split(' (')[0],
              k(f'{tuoi[bc]} tuổi · {sum(1 for b in dang if b.lang == "vi" and b.dang and bac_b(b) == bc)} bài',
                f'ages {tuoi[bc]} · {sum(1 for b in dang if b.lang == "vi" and b.dang and bac_b(b) == bc)} lessons'))
             for bc, v in THEO_LOP.items()]
        o += [(P['nl'][en], k('Người lớn tự học', 'For adults'), k('Cách học, thư viện môn', 'Ways of learning, subject library')),
              (P['tk'][en], k('Tìm bài', 'Search'), k('Theo tên hoặc chủ đề', 'By title or topic'))]
        return ('<section class="band"><div class="rong"><h2>' + k('Bắt đầu từ đâu?', 'Where to start?') + '</h2>'
                '<div class="bat-dau">' + ''.join(f'<a class="card" href="{u}"><strong>{e(t)}</strong>'
                                                  f'<span class="small muted">{e(d)}</span></a>' for u, t, d in o)
                + '</div></div></section>')

    # Trang chủ
    chu_vi = (
        '<section class="band hero-cay"><div class="rong"><div>'
        '<p class="eyebrow">Tự học miễn phí · song ngữ</p><h1>Học sâu, học rộng</h1>'
        '<p class="lead">Mỗi tuần vài buổi 20 phút. Bố mẹ cầm một trang giấy là dạy được. '
        'Con hiểu sâu một ý, rồi nối được nó với thế giới rộng hơn.</p>'
        f'<div class="cta"><a class="btn primary" href="{P["hcc"][0]}">Học cùng con</a>'
        f'<a class="btn" href="{P["nl"][0]}">Người lớn tự học</a></div></div>'
        '<img class="hero-logo" src="/assets/logo/hocsauhocrong-logo.svg" alt="Logo Học sâu, học rộng" width="280" height="300">'
        '</div></section>'
        + bat_dau(False) +
        '<section class="band dai-cay"><div class="rong">' + hinh_cay(mach, False) + '</div></section>'
        '<section class="band"><div class="rong"><h2>Sáu mạch học cùng con</h2>' + luoi(False) +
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
    chu_en = (
        '<section class="band hero-cay"><div class="rong"><div>'
        '<p class="eyebrow">Free self-study · bilingual</p><h1>Learn Deep, Learn Wide</h1>'
        '<p class="lead">A few 20-minute sessions a week. One printed page is all a parent needs. '
        'Your child understands one idea deeply, then links it to the wider world.</p>'
        f'<div class="cta"><a class="btn primary" href="{P["hcc"][1]}">Learn with your child</a>'
        f'<a class="btn" href="{P["nl"][1]}">For adults</a></div></div>'
        '<img class="hero-logo" src="/assets/logo/hocsauhocrong-logo.svg" alt="Học sâu, học rộng logo" width="280" height="300">'
        '</div></section>'
        + bat_dau(True) +
        '<section class="band dai-cay"><div class="rong">' + hinh_cay(mach, True) + '</div></section>'
        '<section class="band"><div class="rong"><h2>Six strands to learn with your child</h2>' + luoi(True) +
        '<div class="two"><div class="card"><h3>What does a lesson look like?</h3><ul class="small">'
        '<li>Fits on one A4 page, 20–25 minutes, with a 10-minute short version.</li>'
        '<li>One measurable goal: what your child can do after the session.</li>'
        '<li>Questions for your child, with sample answers for parents.</li>'
        '<li>Materials you already have at home, with a Safety box.</li></ul></div>'
        '<div class="card"><h3>What this site does not do</h3><ul class="small">'
        '<li>It does not re-teach class lessons or solve textbook exercises.</li>'
        '<li>It does not promise higher marks.</li><li>No accounts, ads, cookies, tracking or reward points.</li>'
        '</ul></div></div>'
        '<p class="small muted">Lessons are written in small batches and tried at home before publishing. '
        'The site is written for Vietnamese families; the Vietnamese version is the original.</p>'
        '</div></section>')
    hai('home', ('Học sâu, học rộng – hocsauhocrong.com', 'Learn Deep, Learn Wide – hocsauhocrong.com'),
        ('Bài học cùng con 20 phút, không màn hình: Toán, Khoa học, Hỏi nguồn, Đọc và P4C, Công dân nhỏ. '
         'Và cách học, cách nghĩ cho người lớn. Miễn phí.',
         'Free 20-minute, screen-free lessons to do with your child: maths, science, asking about sources, '
         'reading and P4C, young citizens. Plus ways of learning and thinking for adults.'),
        (chu_vi, chu_en), toan=True)

    def bac(en):
        rows = (('A', '2–5', 'Preschool' if en else 'Mầm non'), ('B', '6–8', '1–3'), ('C', '9–11', '4–5'),
                ('D', '12–15', '6–9'), ('E', '16–18', '10–12'))
        hd = '<th>Level</th><th>Ages</th><th>Grades</th>' if en else '<th>Bậc</th><th>Tuổi</th><th>Lớp</th>'
        return ('<div class="table-wrap"><table><thead><tr>' + hd + '</tr></thead><tbody>'
                + ''.join(f'<tr><td>{a}</td><td>{b_}</td><td>{c}</td></tr>' for a, b_, c in rows)
                + '</tbody></table></div>')
    hai('hcc', ('Học cùng con', 'Learn with your child'),
        ('Sáu mạch học cùng con, mỗi bài 20 phút, không màn hình.',
         'Six strands to learn with your child, 20 minutes each, screen-free.'),
        ('<h1>Học cùng con</h1><p class="lead">Dành cho bố mẹ dạy con 6–18 tuổi tại nhà. Mỗi bài 20 phút, '
         'in vừa một trang A4. Bài bổ trợ cho trường, không thay bài trên lớp.</p>' + luoi(False) +
         '<h2>Bậc tuổi</h2>' + bac(False) +
         '<h2>Chủ đề ở trang anh em</h2><ul><li>Tiền, thói quen, giá trị: <a href="https://daynentang.com">daynentang.com</a></li>'
         '<li>Ăn uống, vận động, giấc ngủ: <a href="https://anuongvandong.com">anuongvandong.com</a></li>'
         '<li>Tiếng Anh: <a href="https://tienganhcanban.com">tienganhcanban.com</a></li></ul>',
         '<h1>Learn with your child</h1><p class="lead">For parents teaching children aged 6–18 at home. Each lesson '
         'takes 20 minutes and fits on one A4 page. It supports school; it does not replace class lessons.</p>'
         + luoi(True) + '<h2>Age levels</h2>' + bac(True) +
         '<p class="small muted">Grades follow the Vietnamese school system.</p>'
         '<h2>Topics on sister sites</h2><ul><li>Money, habits, values: <a href="https://daynentang.com">daynentang.com</a></li>'
         '<li>Eating, movement, sleep: <a href="https://anuongvandong.com">anuongvandong.com</a></li>'
         '<li>English: <a href="https://tienganhcanban.com">tienganhcanban.com</a></li></ul>'))

    def ds_nhom(n, en):
        """Danh sách bài của một nhóm người lớn, bài đã đăng có link."""
        items = ''
        for ma, t_vi, l_vi, t_en, l_en in n.get('bai', []):
            bb = theo_id.get(('en' if en else 'vi', ma))
            t = e(t_en if en else t_vi)
            ten = f'<a href="{bb.url}">{t}</a>' if bb else t
            if bb and not bb.dang:
                ten += f' <span class="tag soon">{"draft" if en else "nháp"}</span>'
            elif bb and (bb.cap.meta if en and bb.cap else bb.meta).get('chua_day_thu', True):
                ten += f' <span class="nhan can-kiem-chung">{"not yet field-tested" if en else "chưa thử áp dụng"}</span>'
            items += (f'<li><span class="ma">{e(ma)}</span><span>{ten}<span class="lam">'
                      f'{"You will be able to" if en else "Bạn làm được"}: {e(l_en if en else l_vi)}</span></span></li>')
        return f'<ul class="ds-bai">{items}</ul>'

    so_nl = sum(1 for b in dang if b.mach == CHCN and b.dang and b.lang == 'vi')

    def trang_chcn(en):
        def k(a, b_):
            return b_ if en else a
        s = (f'<h1>{k("Cách học, cách nghĩ", "How to learn, how to think")}</h1><p class="lead">'
             + k('Cho người lớn và học sinh từ lớp 10. Mười sáu bài nền về cách học sâu, học rộng, ghi chú, tự học và dùng '
                 'cách nghĩ đó trong đời sống, rồi thư viện "Đi sâu từng môn" để thấy mỗi ngành nghĩ theo cách riêng. '
                 'Bố mẹ học cách hỏi, cách nhớ, rồi dùng chính cách đó khi học cùng con.',
                 'For adults and students from grade 10. Sixteen core articles on learning deep and wide, taking notes, '
                 'studying on your own and using these ways of thinking in daily life, plus a "Go deeper by subject" library '
                 'showing how each field thinks in its own way. Parents learn how to ask and how to remember, then use the same '
                 'methods with their children.') + '</p>')
        s += ('<div class="box"><p><strong>' + k('Mỗi bài có gì', 'What each article has') + '</strong></p><ul>'
              + k('<li>10 phút đọc, 15 phút thực hành, in vừa một trang A4.</li>'
                  '<li>Một mục tiêu đo được: bạn làm được gì sau bài.</li>'
                  '<li>Bằng chứng có nhãn [Đã xác nhận] kèm nguồn, hoặc [Suy luận]; mục "Giới hạn của bằng chứng" nói rõ nghiên cứu chưa chứng minh điều gì.</li>'
                  '<li>Bài tập áp dụng, một câu tự kiểm tra, và cách dùng khi học cùng con.</li>'
                  '<li>Không hứa tăng điểm hay "học nhanh gấp mấy lần".</li>',
                  '<li>10 minutes to read, 15 minutes to practise, fits on one A4 page.</li>'
                  '<li>One measurable goal: what you can do afterwards.</li>'
                  '<li>Evidence labelled [Verified] with a source, or [Inference]; a "Limits of the evidence" note says what research has not shown.</li>'
                  '<li>A practice task, a self-check question, and how to use it with your child.</li>'
                  '<li>No promises of higher marks or "learning X times faster".</li>')
              + '</ul></div>')
        for i, n in enumerate(nhom, 1):
            s += (f'<h2 class="cap-h">{i}. {e(n["ten_en" if en else "ten"])}</h2>' + ds_nhom(n, en))
        if mon:
            s += ('<h2>' + k('Đi sâu từng môn', 'Go deeper by subject') + '</h2><p>'
                  + k('Mỗi môn mở bằng một bài cổng về cách nghĩ riêng của môn, rồi đến các ý lớn, viết dần theo đợt. '
                      'Tên bài chưa có link là bài dự kiến.',
                      'Each subject opens with a gateway article on how that field thinks, followed by its big ideas, written in '
                      'batches. Titles without a link are planned.') + '</p>')
            for i, n in enumerate(mon, 1):
                s += (f'<h3 class="cap-h">{e(n["ten_en" if en else "ten"])}</h3>'
                      f'<p class="small muted">{e(n["y_en" if en else "y"])}</p>' + ds_nhom(n, en))
        s += ('<h2>' + k('Chủ đề ở trang anh em', 'Topics on sister sites') + '</h2><ul>'
              + k('<li>Kỹ năng nghề, họp, làm việc nhóm: <a href="https://kynanglamviec.com">kynanglamviec.com</a></li>'
                  '<li>Căng thẳng, trì hoãn, sức khoẻ tinh thần: <a href="https://tamhonkhoe.com">tamhonkhoe.com</a></li>'
                  '<li>Tiếng Anh: <a href="https://tienganhcanban.com">tienganhcanban.com</a></li>'
                  '<li>Ăn uống, vận động, giấc ngủ: <a href="https://anuongvandong.com">anuongvandong.com</a></li>',
                  '<li>Work skills, meetings, teamwork: <a href="https://kynanglamviec.com">kynanglamviec.com</a></li>'
                  '<li>Stress, procrastination, mental health: <a href="https://tamhonkhoe.com">tamhonkhoe.com</a></li>'
                  '<li>English: <a href="https://tienganhcanban.com">tienganhcanban.com</a></li>'
                  '<li>Eating, movement, sleep: <a href="https://anuongvandong.com">anuongvandong.com</a></li>')
              + '</ul><p class="small muted">' + k('Bài chưa được thử áp dụng có ghi rõ. Nguồn của từng bài ghi ở cuối bài.',
                                                    'Articles not yet field-tested say so. Each article lists its sources at the end.') + '</p>')
        return s
    hai('chcn', ('Cách học, cách nghĩ', 'How to learn, how to think'),
        ('Bài ngắn về học sâu, học rộng, ghi chú, tự học suốt đời, áp dụng vào đời sống, và thư viện từng môn: Triết học, Tâm lý học, Hóa học, Vật lí, Sinh học, Thiên văn học.',
         'Short articles on learning deep and wide, note-taking, lifelong self-study and everyday use, plus a library by subject: philosophy, psychology, chemistry, physics, biology, astronomy.'),
        (trang_chcn(False), trang_chcn(True)))

    # Các môn: trang tổng + mỗi môn một trang (nhánh "Các môn" trên mục lục)
    def dem_mon(n, en):
        return sum(1 for x in n.get('bai', []) if theo_id.get(('en' if en else 'vi', x[0])))

    def trang_mon_tong(en):
        def k(a, b_):
            return b_ if en else a
        s = (f'<h1>{k("Thư viện môn", "Subject library")}</h1><p class="lead">'
             + k('Thư viện cho người lớn và học sinh từ lớp 10. Mỗi môn mở bằng một bài cổng về cách nghĩ riêng của môn, '
                 'rồi đến các ý lớn. Mỗi bài 10 phút đọc, 15 phút thực hành, in vừa một trang A4.',
                 'A library for adults and students from grade 10. Each subject opens with a gateway article on how the field thinks, '
                 'then its big ideas. Each article: 10 minutes to read, 15 to practise, one A4 page.') + '</p><ul class="ds-mon">')
        for n in mon:
            vi_p, en_p = n['duong_dan']
            s += (f'<li><a href="{en_p if en else vi_p}"><strong>{e(n["ten_en" if en else "ten"])}</strong></a>'
                  f'<span class="small muted"> · {dem_mon(n, en)}/{len(n["bai"])} {k("bài đã đăng", "published")}</span>'
                  f'<br><span class="small">{e(n["y_en" if en else "y"])}</span></li>')
        s += '</ul><p class="small muted">' + k('Mười sáu bài nền về cách học nằm ở ', 'The sixteen core articles on learning are in ') \
            + f'<a href="{P["chcn"][en]}">{k("Cách học, cách nghĩ", "How to learn, how to think")}</a>.</p>'
        return s

    def trang_mot_mon(n, en):
        def k(a, b_):
            return b_ if en else a
        return (f'<p class="small"><a href="{P["mon"][en]}">{k("Thư viện môn", "Subject library")}</a> ›</p>'
                f'<h1>{e(n["ten_en" if en else "ten"])}</h1><p class="lead">{e(n["y_en" if en else "y"])}</p>'
                f'<p class="small muted">{dem_mon(n, en)}/{len(n["bai"])} '
                + k('bài đã đăng. Bài đầu là bài cổng; tên chưa có link là bài dự kiến.',
                    'articles published. The first is the gateway article; titles without a link are planned.')
                + '</p>' + ds_nhom(n, en))

    if mon:
        hai('mon', ('Thư viện môn', 'Subject library'),
            ('Thư viện từng môn cho người lớn: Triết học, Tâm lý học, Hóa học, Vật lí và Sinh học, Thiên văn học.',
             'A library by subject for adults: philosophy, psychology, chemistry, physics and biology, astronomy.'),
            (trang_mon_tong(False), trang_mon_tong(True)))
        for n in mon:
            hai(tuple(n['duong_dan']), (n['ten'], n['ten_en']), (n['y'], n['y_en']),
                (trang_mot_mon(n, False), trang_mot_mon(n, True)))

    # Học sâu: trang tổng + mỗi cụm một trang
    def trang_hs_tong(en):
        def k(a, b_):
            return b_ if en else a
        s = (f'<h1>{k("Học sâu", "Deep dives")}</h1><p class="lead">'
             + k('Kiến thức nền mà nhiều nước phát triển coi là hiểu biết của người dân: chất lượng, an toàn, bền vững, năng lực số, '
                 'tài chính cá nhân, sơ cứu. Viết ở mức người dân cần biết, không phải tài liệu nghề. Mỗi cụm mở bằng một bài cổng.',
                 'Foundations many developed countries treat as everyday literacy: quality, safety, sustainability, digital skills, '
                 'personal finance, first aid. Written for citizens, not as professional training. Each cluster opens with a gateway article.')
             + '</p><ul class="ds-mon">')
        for n in hs:
            s += (f'<li><a href="{n["duong_dan"][en]}"><strong>{e(n["ten_en" if en else "ten"])}</strong></a>'
                  f'<span class="small muted"> · {dem_mon(n, en)}/{len(n["bai"])} {k("bài đã đăng", "published")}</span>'
                  f'<br><span class="small">{e(n["y_en" if en else "y"])}</span></li>')
        s += '</ul><p class="small muted">' + k('Phần nghề chuyên sâu (đánh giá, chứng nhận) không viết ở đây.',
                                                'Professional detail (audits, certification) is not covered here.') + '</p>'
        return s

    def trang_mot_cum(n, en):
        def k(a, b_):
            return b_ if en else a
        return (f'<p class="small"><a href="{P["hs"][en]}">{k("Học sâu", "Deep dives")}</a> ›</p>'
                f'<h1>{e(n["ten_en" if en else "ten"])}</h1><p class="lead">{e(n["y_en" if en else "y"])}</p>'
                f'<p class="small muted">{dem_mon(n, en)}/{len(n["bai"])} '
                + k('bài đã đăng. Bài đầu là bài cổng; tên chưa có link là bài dự kiến.',
                    'articles published. The first is the gateway article; titles without a link are planned.')
                + '</p>' + ds_nhom(n, en))

    if hs:
        hai('hs', ('Học sâu', 'Deep dives'),
            ('Kiến thức nền cho người lớn: chất lượng, an toàn, bền vững, năng lực số, tài chính cá nhân, sơ cứu.',
             'Foundations for adults: quality, safety, sustainability, digital skills, personal finance, first aid.'),
            (trang_hs_tong(False), trang_hs_tong(True)))
        for n in hs:
            hai(tuple(n['duong_dan']), (n['ten'], n['ten_en']), (n['y'], n['y_en']),
                (trang_mot_cum(n, False), trang_mot_cum(n, True)))
    so_hs = sum(dem_mon(n, False) for n in hs)

    # ---- Người lớn tự học (trang tổng), Theo lớp, Tìm bài ----
    so_mon = sum(1 for b in dang if b.lang == 'vi' and b.dang and any(b.id in vi_tri and b.id in [x[0] for x in n.get('bai', [])] for n in mon))

    def trang_nl(en):
        def k(a, b_):
            return b_ if en else a
        the = [(P['chcn'][en], k('Cách học, cách nghĩ', 'How to learn, how to think'),
                k(f'{so_nl} bài nền: học sâu, học rộng, ghi chú, tự học, áp dụng vào đời sống.',
                  f'{so_nl} core articles: learning deep and wide, notes, self-study, everyday use.')),
               (P['mon'][en], k('Thư viện môn', 'Subject library'),
                k(f'{so_mon} bài: Triết học, Tâm lý học, Hóa học, Vật lí và Sinh học, Thiên văn học, Câu hỏi liên ngành, Toán học và Lịch sử.',
                  f'{so_mon} articles: philosophy, psychology, chemistry, physics and biology, astronomy, cross-subject questions, mathematics and history.'))]
        s_ = (f'<h1>{k("Người lớn tự học", "For adults")}</h1><p class="lead">'
              + k('Cho bố mẹ, người đi làm và học sinh từ lớp 10. Mỗi bài 10 phút đọc, 15 phút thực hành, in vừa một trang A4, '
                  'có nguồn và nhãn mức chắc chắn.',
                  'For parents, working adults and students from grade 10. Each article: 10 minutes to read, 15 to practise, '
                  'one A4 page, with sources and confidence labels.') + '</p><div class="mach">')
        for u, t, d in the:
            s_ += f'<a class="card" href="{u}"><h3>{t}</h3><p class="small">{d}</p></a>'
        s_ += (f'<a class="card" href="{P["hs"][en]}"><h3>' + k('Học sâu', 'Deep dives') + '</h3><p class="small">'
               + k(f'{so_hs} bài: kiến thức nền của thế giới hiện đại: chất lượng, an toàn, bền vững, năng lực số, tài chính cá nhân, sơ cứu.',
                   f'{so_hs} articles: foundations of the modern world: quality, safety, sustainability, digital skills, personal finance, first aid.')
               + '</p></a></div>')
        return s_
    hai('nl', ('Người lớn tự học', 'For adults'),
        ('Cách học, cách nghĩ và thư viện môn cho người lớn. Miễn phí.', 'Ways of learning and a subject library for adults. Free.'),
        (trang_nl(False), trang_nl(True)))

    ten_nhom = {}
    for mc in mach:
        for c in mc.get('cap', []):
            for x in c['bai']:
                ten_nhom[x[0]] = (mc['ten'], mc['ten_en'])
    for n in nhom:
        for x in n.get('bai', []):
            ten_nhom[x[0]] = ('Cách học, cách nghĩ', 'How to learn')
    for n in mon + hs:
        for x in n.get('bai', []):
            ten_nhom[x[0]] = (n['ten'], n['ten_en'])

    def bac_cua(b):
        khoa = str(b.meta.get('khoa', ''))
        if len(khoa) > 2 and khoa[-2] == '-' and khoa[-1] in 'bcde':
            return khoa[-1]
        return 'b' if str(b.meta.get('tuoi', '')) == '6-8' else None

    vi_dang = [b for b in dang if b.lang == 'vi' and b.dang]
    dem_lop = {}
    thu = {ma: i for i, ma in enumerate(ma for ch in chuoi for ma in ch)}
    for bac_, (pv, pe, tv_, te_) in THEO_LOP.items():
        bodies = []
        for en in (False, True):
            def k(a, b_):
                return b_ if en else a
            ds = sorted((b for b in vi_dang if bac_cua(b) == bac_), key=lambda x: thu.get(x.id, 9999))
            s_ = (f'<p class="eyebrow"><a href="{P["hcc"][en]}">{k("Học cùng con", "Learn with your child")}</a></p>'
                  f'<h1>{e(te_ if en else tv_)}</h1><p class="lead">'
                  + k(f'{len(ds)} bài đã đăng cho độ tuổi này, xếp theo mạch. Mỗi bài 20 phút, in vừa một trang A4.',
                      f'{len(ds)} published lessons for this age, by strand. Each takes 20 minutes and fits one A4 page.') + '</p>')
            nhom_ht = None
            for b in ds:
                bb = b.cap if en else b
                if not bb or not bb.dang:
                    continue
                g = ten_nhom.get(b.id, ('', ''))[en]
                if g != nhom_ht:
                    s_ += ('</ul>' if nhom_ht is not None else '') + f'<h2 class="cap-h">{e(g)}</h2><ul class="ds-bai">'
                    nhom_ht = g
                s_ += f'<li><span class="ma">{e(b.id)}</span><span><a href="{bb.url}">{e(bb.title)}</a></span></li>'
                dem_lop[bac_] = dem_lop.get(bac_, 0) + (0 if en else 1)
            s_ += '</ul>' if nhom_ht is not None else ''
            bodies.append(s_)
        hai((pv, pe), (tv_, te_), (f'Bài học cùng con cho {tv_.lower()}.', f'Lessons to do with your child, {te_.lower()}.'),
            tuple(bodies), cur=False)

    # Tìm bài: chỉ mục JSON tĩnh, tìm ngay trên máy người đọc (không gửi gì đi đâu)
    for en in (False, True):
        lang = 'en' if en else 'vi'
        cm = [dict(t=b.title, d=str((b.cap.meta if en and b.cap else b.meta).get('mo_ta', '')), u=b.url,
                   g=ten_nhom.get(b.id, ('', ''))[en], m=b.id)
              for b in sorted((b for b in dang if b.lang == lang and b.dang), key=lambda x: thu.get(x.id, 9999))]
        dich = os.path.join(out, P['tk'][en].lstrip('/'), 'chi-muc.json')
        os.makedirs(os.path.dirname(dich), exist_ok=True)
        with open(dich, 'w', encoding='utf-8') as f:
            json.dump(cm, f, ensure_ascii=False, separators=(',', ':'))
    def trang_tk(en):
        def k(a, b_):
            return b_ if en else a
        return (f'<h1>{k("Tìm bài", "Search")}</h1><p class="lead">'
                + k('Gõ vài chữ trong tên bài hoặc chủ đề, có dấu hay không dấu đều được. Việc tìm chạy ngay trên máy bạn, không gửi gì đi đâu.',
                    'Type a few words from a title or topic. Search runs on your device; nothing is sent anywhere.')
                + f'</p><div id="tim" data-chi-muc="{P["tk"][en]}chi-muc.json" data-het="{k("Không thấy bài nào.", "No lessons found.")}" data-don-vi="{k("bài", "results")}">'
                f'<label for="o-tim" class="small">{k("Từ khóa", "Keywords")}</label>'
                f'<input id="o-tim" type="search" autocomplete="off" placeholder="{k("ví dụ: phân số, thiên kiến, mặt trăng", "e.g. fractions, bias, moon")}">'
                '<p class="small muted" id="kq-dem" aria-live="polite"></p><ul class="ds-bai" id="kq-tim"></ul></div>'
                '<noscript><p>' + k('Cần bật JavaScript để tìm. Có thể xem danh sách ở', 'Search needs JavaScript. Browse the lists at')
                + f' <a href="{P["hcc"][en]}">{k("Học cùng con", "Learn with your child")}</a> · '
                f'<a href="{P["nl"][en]}">{k("Người lớn tự học", "For adults")}</a>.</p></noscript>')
    hai('tk', ('Tìm bài', 'Search'), ('Tìm bài theo tên hoặc chủ đề.', 'Search lessons by title or topic.'),
        (trang_tk(False), trang_tk(True)))

    # Lộ trình: kế hoạch tổng thể (data/lo-trinh.yaml)
    lt = yaml.safe_load(open(os.path.join(GOC, 'data', 'lo-trinh.yaml'), encoding='utf-8'))
    theo_slug = {mc['slug']: mc for mc in mach}
    khung = {k['mach']: k for k in lt['khung']}

    def tong_bai(mc):
        return sum(len(c['bai']) for c in mc.get('cap', []))

    def khoi_khung(k, en):
        y = ''.join(f'<li>{e(x)}</li>' for x in k['y_en' if en else 'y'])
        ng = ', '.join(f'<a href="{e(u)}" rel="noopener">{e(t)}</a>' for t, u in k.get('nguon', []))
        return (f'<div class="box"><p><strong>{"Research basis" if en else "Cơ sở nghiên cứu"}</strong></p><ul>{y}</ul>'
                + (f'<p class="small">{"Sources" if en else "Nguồn"}: {ng}</p>' if ng else '') + '</div>')

    def lo_trinh(en):
        def k(a, b_):
            return b_ if en else a
        s = (f'<h1>{k("Lộ trình", "Roadmap")}</h1><p class="lead">'
             + k('Toàn bộ kế hoạch của site: viết gì, theo thứ tự nào, dựa trên nghiên cứu nào. '
                 'Bài có link là bài đã đăng. Phần còn lại là dự kiến và sẽ đổi sau mỗi đợt dạy thử.',
                 'The whole plan for the site: what we write, in what order, and on what research. '
                 'Linked titles are published. Everything else is planned and will change after each home trial.')
             + '</p>')
        s += (f'<h2>{k("Mỗi đợt đi thế nào", "How each batch works")}</h2><ol class="buoc">'
              + k('<li>Viết 4 bài theo mẫu: 1 trang A4, 20–25 phút, có bản 10 phút, có mục tiêu đo được.</li>'
                  '<li>Peter Tran đọc duyệt.</li>'
                  '<li>Gia đình dạy thử 4 tuần, mỗi tuần 2 buổi. Làm được ít nhất 6/8 buổi thì viết tiếp; '
                  'dưới 6/8 thì rút gọn bài trước khi viết thêm.</li>'
                  '<li>Sửa khuôn bài theo những gì học được, rồi mới viết đợt sau.</li>',
                  '<li>Write 4 lessons to the template: 1 A4 page, 20–25 minutes, a 10-minute version, a measurable goal.</li>'
                  '<li>Peter Tran reviews them.</li>'
                  '<li>The family tries them for 4 weeks, 2 sessions a week. At least 6 of 8 sessions done: write the '
                  'next batch. Fewer: shorten the lessons first.</li>'
                  '<li>Adjust the template from what we learned, then write the next batch.</li>')
              + '</ol>')
        rows = ''
        for g in lt['giai_doan']:
            mc = theo_slug.get(g.get('mach'))
            ten = e(g[k('ten', 'ten_en')])
            if g.get('mach') == CHCN:
                ten = f'<a href="{P["chcn"][en]}">{ten}</a>'
                tt = (f'{so_nl} {k("bài đã đăng", "published")}' if so_nl else k('Chưa đăng', 'Not yet'))
            elif mc:
                ten = f'<a href="{murl(mc, en)}">{ten}</a>'
                if 'dem_tu' in g or 'dem_den' in g:
                    tu, den = g.get('dem_tu', 0), g.get('dem_den', 10 ** 6)
                    n = sum(1 for b in dang if b.mach == mc['slug'] and b.dang and b.lang == 'vi'
                            and b.id.startswith(g.get('tien_to', ''))
                            and tu <= int(re.sub(r'\D', '', b.id) or 0) <= den)
                else:
                    n = dem[mc['slug']]
                tt = (f'{n} {k("bài đã đăng", "published")}' if n else k('Chưa đăng', 'Not yet'))
            else:
                tt = '–'
            rows += (f'<tr><td>{g["so"]}</td><td>{ten}</td><td>{e(g[k("bai", "bai_en")])}</td>'
                     f'<td>{e(g[k("moc", "moc_en")])}</td><td>{tt}</td></tr>')
        s += (f'<h2>{k("Thứ tự và mốc dự kiến", "Order and planned milestones")}</h2>'
              '<div class="table-wrap lt-bang"><table><thead><tr>'
              + k('<th>#</th><th>Phần</th><th>Khối lượng</th><th>Mốc dự kiến</th><th>Tiến độ</th>',
                  '<th>#</th><th>Part</th><th>Size</th><th>Planned</th><th>Progress</th>')
              + f'</tr></thead><tbody>{rows}</tbody></table></div>'
              + '<p class="small muted">' + k('Thứ tự và mốc là đề xuất, có thể đổi sau mỗi đợt dạy thử.',
                                              'Order and milestones are proposals and may change after each trial.')
              + '</p>')
        s += f'<h2>{k("Khung chung của cả site", "The framework for the whole site")}</h2>' + khoi_khung(khung['chung'], en)
        for g in lt['giai_doan']:
            mc = theo_slug.get(g.get('mach'))
            if not mc or 'dem_tu' in g:
                continue
            s += (f'<h2 class="lt-mach {mc["lop"]}"><span class="so">{g["so"]}</span> '
                  f'<a href="{murl(mc, en)}">{e(mc[k("ten", "ten_en")])}</a></h2>'
                  f'<p class="small muted">{k("Bậc", "Level")} {e(mc[k("bac", "bac_en")])} · '
                  + ' + '.join(e(x[k("bai", "bai_en")]) for x in lt['giai_doan'] if x.get('mach') == mc['slug']) + '</p>'
                  f'<p>{e(mc[k("gioi_thieu", "gioi_thieu_en")])}</p>')
            if mc['slug'] in khung:
                s += khoi_khung(khung[mc['slug']], en)
            if mc.get('nhay_cam') and not mc.get('hien_ten_lo_trinh'):
                s += ('<p class="small">' + k('Tên từng bài sẽ hiện ở đây khi bài đã được đọc duyệt riêng.',
                                              'Lesson titles will appear here once each lesson has been reviewed.')
                      + '</p>')
            else:
                n_ds = tong_bai(mc)
                s += ((f'<p class="small muted">' + k('Mỗi bài trong mạch này được đọc duyệt riêng trước khi đăng.', 'Each lesson in this strand is reviewed on its own before publishing.') + '</p>' if mc.get('nhay_cam') else '')
                      + f'<details class="lt-ds"{" open" if mc["slug"] == "toan" else ""}><summary>'
                      + k(f'Danh sách {n_ds} bài dự kiến', f'List of {n_ds} planned lessons')
                      + '</summary>' + ds_bai(mc, en) + '</details>')
        g6 = next((g for g in lt['giai_doan'] if g.get('mach') == CHCN), {})
        s += (f'<h2 class="lt-mach"><span class="so">{g6.get("so", 6)}</span> <a href="{P["chcn"][en]}">'
              f'{k("Cách học, cách nghĩ", "How to learn, how to think")}</a></h2>'
              f'<p class="small muted">{k("Người lớn, học sinh từ lớp 10", "Adults, students from grade 10")} · {e(g6.get(k("bai", "bai_en"), ""))}</p>'
              '<p>' + k('Phần cho người lớn: 16 bài nền (4 nhóm × 4 bài) và thư viện "Đi sâu từng môn" (Triết học, Tâm lý học, Hóa học, '
                        'Vật lí và Sinh học, Thiên văn học), mỗi môn một bài cổng và các ý lớn. Nghiên cứu riêng cho phần này làm ngày 16/12/2026.',
                        'The adult part: 16 core articles (4 groups × 4) and a "Go deeper by subject" library (philosophy, psychology, '
                        'chemistry, physics and biology, astronomy), each with a gateway article and its big ideas. Its own research was done on '
                        '16 December 2026.') + '</p>')
        if CHCN in khung:
            s += khoi_khung(khung[CHCN], en)
        s += ('<details class="lt-ds"><summary>' + k(f'Danh sách {sum(len(n.get("bai", [])) for n in nhom)} bài',
                                                    f'List of {sum(len(n.get("bai", [])) for n in nhom)} articles') + '</summary>'
              + ''.join(f'<h3 class="cap-h">{i}. {e(n["ten_en" if en else "ten"])}</h3>' + ds_nhom(n, en) for i, n in enumerate(nhom, 1))
              + '</details>')
        if mon:
            n_mon = sum(len(n.get('bai', [])) for n in mon)
            d_mon = sum(1 for n in mon for x in n.get('bai', []) if theo_id.get(('vi', x[0])))
            s += ('<details class="lt-ds"><summary>' + k(f'Đi sâu từng môn: {d_mon}/{n_mon} bài đã đăng',
                                                        f'Go deeper by subject: {d_mon} of {n_mon} articles published') + '</summary>'
                  + ''.join(f'<h3 class="cap-h">{e(n["ten_en" if en else "ten"])}</h3>' + ds_nhom(n, en) for n in mon)
                  + '</details>')
        s += (f'<h2 class="lt-mach"><span class="so">9–10</span> {k("Phần còn lại", "Still to plan")}</h2><ul>'
              + k('<li>Khoa học bậc D–E: đủ 24 bài (kh-13 đến kh-36) đã đăng, ghi ở mục 3, chưa dạy thử.</li>'
                  '<li>Lịch sử bậc D–E: đã đăng 20 bài (su-11 đến su-30), ghi ở mục 4. Chưa dạy thử.</li>',
                  '<li>Science levels D–E: all 24 lessons (kh-13 to kh-36) are published, listed in section 3, not yet tried at home.</li>'
                  '<li>History levels D–E: 20 lessons published (su-11 to su-30), see section 4. Not yet tried at home.</li>') + '</ul>')
        s += ('<p class="small muted">' + k('Cập nhật: 16/12/2026. Nguồn: báo cáo nghiên cứu và khung nội dung của dự án.',
                                            'Updated: 16 December 2026. Based on the project\'s research report and '
                                            'content framework.') + '</p>')
        return s
    hai('lt', ('Lộ trình', 'Roadmap'),
        ('Kế hoạch tổng thể của hocsauhocrong.com: thứ tự các mạch, mốc dự kiến, danh sách bài và cơ sở nghiên cứu.',
         'The overall plan for hocsauhocrong.com: order of strands, planned milestones, lesson lists and research basis.'),
        (lo_trinh(False), lo_trinh(True)))

    hai('gt', ('Giới thiệu', 'About'), ('Học sâu, học rộng là gì, ai viết, viết thế nào.',
                                        'What Learn Deep, Learn Wide is, who writes it and how.'),
        ('<h1>Giới thiệu</h1><p class="lead">Học sâu, học rộng là trang tự học miễn phí của Peter Tran, '
         'cùng nhóm với daynentang.com.</p><h2>Hai phần</h2><ul>'
         '<li><strong>Học cùng con</strong>: bài 20 phút để bố mẹ dạy con ở nhà. Làm trước.</li>'
         '<li><strong>Cách học, cách nghĩ</strong>: cho người lớn và học sinh lớn.</li></ul>'
         '<h2>Cách viết</h2><ul><li>Viết từng đợt 4 bài, dạy thử trong gia đình, sửa rồi mới viết tiếp. '
         'Bài chưa dạy thử ghi rõ "chưa dạy thử".</li>'
         '<li>Không bịa số liệu, nghiên cứu hay đường link. Thông tin trong bài có nhãn: Đã xác nhận (kèm nguồn), '
         'Suy luận.</li><li>Dùng đúng thuật ngữ sách giáo khoa; chỗ chưa đối chiếu không được đăng.</li>'
         '<li>An toàn trước: không điện lưới, pin lithium, nước sôi, lửa, hoá chất tẩy rửa.</li>'
         '<li>Mỗi bài có bản tiếng Việt và tiếng Anh; bản tiếng Việt là bản gốc.</li></ul>'
         '<h2>Có dùng AI</h2><p>Bài được soạn với sự hỗ trợ của công cụ AI. Peter Tran đọc duyệt và chịu trách nhiệm '
         'nội dung.</p>',
         '<h1>About</h1><p class="lead">Learn Deep, Learn Wide (Học sâu, học rộng) is a free self-study site by '
         'Peter Tran, a sister site of daynentang.com.</p><h2>Two parts</h2><ul>'
         '<li><strong>Learn with your child</strong>: 20-minute lessons for parents to do at home. Built first.</li>'
         '<li><strong>How to learn, how to think</strong>: for adults and older students.</li></ul>'
         '<h2>How lessons are written</h2><ul><li>Written in batches of 4, tried at home, revised, then the next '
         'batch. Lessons not yet tried say so.</li>'
         '<li>No made-up figures, studies or links. Claims carry labels: Verified (with source) or Inference.</li>'
         '<li>Terms follow Vietnamese textbooks; anything not yet checked is not published.</li>'
         '<li>Safety first: no mains electricity, lithium batteries, boiling water, flames or cleaning chemicals.</li>'
         '<li>Every lesson has a Vietnamese and an English version; the Vietnamese version is the original.</li></ul>'
         '<h2>Use of AI</h2><p>Lessons are drafted with the help of AI tools. Peter Tran reviews them and is '
         'responsible for the content.</p>'))

    hai('ngp', ('Nguồn và giấy phép', 'Sources and license'),
        ('Giấy phép nội dung và cách dùng lại bài.', 'Content license and how to reuse lessons.'),
        (f'<h1>Nguồn và giấy phép</h1><p>Nội dung bài viết dùng giấy phép <a href="{GIAY_PHEP[1]}" '
         f'rel="license noopener">{GIAY_PHEP[0]}</a>: được chia sẻ và chuyển thể, ghi tên Peter Tran và '
         f'hocsauhocrong.com, không dùng vào mục đích thương mại, giữ cùng giấy phép.</p>'
         f'<p>Logo và tên "Học sâu, học rộng" giữ mọi quyền. Phông chữ Baloo 2 và Be Vietnam Pro dùng giấy phép SIL OFL, '
         f'tự host trên site.</p><p>Tài liệu của người khác chỉ được dịch hoặc chuyển thể khi giấy phép cho phép. '
         f'Còn lại, bài chỉ dẫn link. Nguồn của từng bài ghi ở cuối bài.</p>'
         f'<h2>Cho ứng dụng</h2><p>Danh sách bài đã đăng ở dạng máy đọc: <a href="/lessons.json">/lessons.json</a>.</p>',
         f'<h1>Sources and license</h1><p>Lesson content is licensed under <a href="{GIAY_PHEP[1]}" '
         f'rel="license noopener">{GIAY_PHEP[0]}</a>: you may share and adapt it, credit Peter Tran and '
         f'hocsauhocrong.com, not use it commercially, and keep the same license.</p>'
         f'<p>The logo and the name "Học sâu, học rộng" are all rights reserved. The Baloo 2 and Be Vietnam Pro fonts '
         f'are under the SIL OFL and self-hosted.</p><p>Other people\'s material is translated or adapted only when '
         f'its license allows. Otherwise lessons only link to it. Each lesson lists its sources at the end.</p>'
         f'<h2>For apps</h2><p>Machine-readable list of published lessons: <a href="/lessons.json">/lessons.json</a>.</p>'),
        cur=False)

    hai('rt', ('Quyền riêng tư', 'Privacy'), ('Site không thu thập dữ liệu.', 'This site collects no data.'),
        ('<h1>Quyền riêng tư</h1><p>Site không có tài khoản, không cookie, không quảng cáo, không công cụ theo dõi, '
         'không bình luận. Site không thu dữ liệu nào của bạn.</p><p>Site chạy trên Cloudflare Pages. Như mọi máy chủ '
         'web, Cloudflare có thể ghi nhật ký kỹ thuật (địa chỉ IP, thời điểm) để vận hành và chống tấn công.</p>',
         '<h1>Privacy</h1><p>No accounts, cookies, ads, tracking tools or comments. The site collects none of your '
         'data.</p><p>The site runs on Cloudflare Pages. Like any web server, Cloudflare may keep technical logs '
         '(IP address, time) to operate the service and block attacks.</p>'), cur=False)

    trang(out, '/404.html', 'Không tìm thấy trang / Page not found', 'Trang không tồn tại.',
          '<h1>Không tìm thấy trang</h1><p>Trang này không có hoặc đã đổi địa chỉ.</p>'
          '<p><a class="btn primary" href="/">Về trang chủ</a></p><h2 lang="en">Page not found</h2>'
          '<p lang="en"><a class="btn" href="/en/">English home page</a></p>', 'vi', None, None, preview)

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
    """Định dạng chung v1 (file 06 mục D). Chỉ bài tiếng Việt đã đăng; không xuất bài nhạy cảm chưa duyệt."""
    bai = []
    for b in sorted(dang, key=lambda x: (x.mach or '', x.meta.get('thu_tu', 999), x.id)):
        if not b.dang or b.lang != 'vi':
            continue
        m = b.meta
        x = dict(id=f'{m["khoa"]}/{b.id}', khoa=m['khoa'], cap=m.get('cap'), tieu_de=b.title,
                 mo_ta=str(m.get('mo_ta', '')), muc_tieu=[str(v) for v in m.get('muc_tieu', [])],
                 tuoi=str(m.get('tuoi', '')), phut=m.get('phut'), url=SITE + b.url,
                 chua_day_thu=bool(m.get('chua_day_thu', True)))
        if b.cap and b.cap.dang:
            x['url_en'] = SITE + b.cap.url
        bai.append(x)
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
