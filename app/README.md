# App Android – Học Sâu Học Rộng (hocsauhocrong.com)

Bọc trang tĩnh `public/` thành app bằng Capacitor 8 (cùng khuôn với app anuongvandong, trachnhiemxahoi).
Nội dung đóng gói sẵn, đọc được khi mất mạng. Không tài khoản, không quảng cáo, không theo dõi;
tiến độ, bài đã lưu, ghi chú chỉ nằm trên máy (localStorage `hshr.v1`, tắt sao lưu đám mây).

```
app/build_www.py            public/ → app/www/ (link tuyệt đối → tương đối, bỏ header web, chèn khung app,
                            sinh app/index.js (khóa học) + app/search.js (chỉ mục tìm, chỉ trang Tìm nạp))
app/shell/                  app.css, app.js – thanh trên (Tìm, Aa), 5 tab, tiến độ, ghi chú, tìm không dấu
app/capacitor.config.json   appId com.hocsauhocrong.app (KHÔNG đổi được sau lần tải lên Play đầu tiên – chờ Peter chốt)
app/android/                dự án Android (targetSdk 36, minSdk 24)
```

## 5 tab
Trang chủ · Cùng con (/hoc-cung-con/) · Sách (chỗ chừa sẵn) · Người lớn (/nguoi-lon/) · Của tôi.
Không có nút SOS: site này không giữ danh bạ khẩn cấp đã xác minh.

## Khóa học trong app
Lấy từ `data/mach.yaml`, cùng thứ tự với website:
- Học cùng con: mỗi cấp của mỗi mạch là một khóa (vd "Toán · Bậc B · Cấp 1 · Đo và ước lượng").
- Người lớn: 4 nhóm Cách học cách nghĩ, 8 môn Thư viện môn, 7 cụm Học sâu.
Bài chỉ vào app khi đã đăng (`trang_thai: da_dang`). Bài mới đăng lên web → build lại app là có.
Trang danh sách (có `ul.ds-bai`) tự có thanh tiến độ và nút "Học tiếp".

## Sách – chỗ chừa sẵn
Tab **Sách** đã có; hiện báo "Sách đang được viết". Khi sách xong:
1. Đặt dữ liệu sách (out/app/ của mã sách: `manifest.json` + `chapters/*.json`) vào `app/sach-data/`
   (đã .gitignore, không đưa lên GitHub công khai).
2. Thêm `app/build_book.py` có hàm `build(BOOK, WWW, HEAD_JS)` – chép khuôn từ nhánh `app` của repo trachnhiemxahoi.
3. Chạy lại `build_www.py`. Không phải sửa `app.js`.
4. Trước khi phát hành sách trong app công khai: hỏi NXB (Luật 17/2026/QH16, hiệu lực 01/3/2027 – đang đối chiếu).

## Build
```
python3 _build/build.py           # cập nhật public/ (nhánh main)
cd app && npm ci
python3 build_www.py && npx cap sync android
cd android && ./gradlew assembleDebug      # cần ANDROID_HOME / local.properties
```
Đẩy nhánh có app → GitHub Actions build APK bản thử (artifact `hocsauhocrong-app-debug`, giữ 30 ngày).
Trước mỗi bản app, `git merge main` để lấy `public/` mới nhất.
