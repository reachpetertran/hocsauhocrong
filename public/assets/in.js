// Nút "In 1 trang A4". Không lưu, không gửi dữ liệu đi đâu.
document.addEventListener('click', function (ev) {
  if (ev.target.closest('[data-in]')) window.print();
});
