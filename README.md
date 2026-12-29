# hocsauhocrong.com – Học sâu, học rộng

Website tự học miễn phí của **Peter Tran**: bài học cùng con 20 phút, không màn hình (Toán, Khoa học, Hỏi nguồn, Đọc và P4C, Công dân nhỏ) và phần "Cách học, cách nghĩ" cho người lớn.

- Song ngữ: tiếng Việt ở `/`, tiếng Anh ở `/en/` (bản Việt là bản gốc). Bài Anh ở `content/en/<id>.md`.
- Nội dung: CC BY-NC-SA 4.0 (Peter duyệt 16/12/2026). Logo và tên "Học sâu, học rộng": giữ mọi quyền.
- Không cookie, không theo dõi, không quảng cáo, không tài khoản.

## Build

```
pip install markdown pyyaml cairosvg fonttools
python3 _build/build.py            # bản công khai -> public/
python3 _build/build.py --preview  # có cả nháp -> _preview/ (không commit)
python3 _build/art/logo_art.py     # sinh 3 phương án logo; --chot A để xuất bộ logo chính thức
```

Cloudflare Pages: build command để trống, output `public`. Push `main` là tự đăng, nhưng PHẢI chạy build rồi commit cả `public/` cùng bài; chỉ commit `content/` thì bài không lên trang.

## Cấu trúc

```
data/mach.yaml      6 mạch Học cùng con + 4 nhóm Cách học, cách nghĩ (danh sách bài dự kiến)
content/bai/*.md    bài (front matter theo file 04-MAU-BAI; URL = /<mạch>/<id>/)
content/nhap/       nháp nhạy cảm (.gitignore, không lên repo)
_build/build.py     sinh trang, sitemap.xml, lessons.json; dừng nếu bài vi phạm quy tắc
_build/art/         vẽ logo bằng mã
```

`public/lessons.json` (định dạng chung v1) để app tre.daynentang.com kiểm link.
