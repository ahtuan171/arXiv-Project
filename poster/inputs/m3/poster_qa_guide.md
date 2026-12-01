

---

## 3. Bộ Câu Hỏi Phòng Thủ Phần Milestone 2 (Nếu giảng viên hỏi lại Báo cáo Chương 2)

### Q9: Tại sao trong `book/02_m2_parsing.ipynb` nhóm dùng `display(HTML(fig.to_html(include_plotlyjs="cdn", full_html=False)))` thay vì gọi `fig.show()` của Plotly?
- **Trả lời ngắn gọn:**
  - Khi chạy `jupyter-book build book --warningiserror`, lệnh `fig.show()` mặc định xuất ra định dạng MIME `application/vnd.plotly.v1+json` khiến trình biên dịch Sphinx / MyST-NB cảnh báo `unknown_mime_type` và làm dừng lệnh build.
  - Vì vậy tụi em chuyển trực tiếp biểu đồ sang chuỗi HTML nhúng Plotly CDN thông qua `IPython.display.HTML`, vừa giữ nguyên tính tương tác (di chuột xem số liệu, phóng to, bật/tắt nhóm) vừa giúp quá trình build Jupyter Book sạch 100% không có cảnh báo.

### Q10: Tại sao Độ phủ phiên bản thực tế là `92.11%` trong khi tính trên các bản có TeX là `99.98%`? Và tại sao bài `2501.11091` có 12 phiên bản mà chỉ parse được 1?
- **Trả lời:**
  - Đề bài M2 yêu cầu các phiên bản không có mã nguồn TeX (chỉ có PDF từ M1) phải được ghi nhận là rỗng thay vì bỏ qua khỏi mẫu số thống kê. Khi tính đúng trên tổng số phiên bản thực tế từ M1 (`41,187` phiên bản), độ phủ đạt **`92.11%`** (`37,939` phiên bản parse thành công).
  - Riêng bài `2501.11091`, khi đối chiếu ngược lại file `versions_manifest.jsonl` ở M1 thì toàn bộ `v1`–`v11` tác giả chỉ nộp PDF (`pdf_only`), đến tận `v12` tác giả mới tải mã nguồn LaTeX lên arXiv — nên parser M2 parse đúng 1 phiên bản có TeX duy nhất đó.

### Q11: Tại sao `output_size_bytes` trong thống kê là `7.18 GB`, nhưng tổng dung lượng Parquet lưu trữ cuối cùng của 5 bạn chỉ có `2.64 GB`? Và tại sao `bibtex*.parquet` có `1,276,940` dòng còn CSV thống kê ghi `1,277,115`?
- **Trả lời:**
  - `output_size_bytes` (`7,185 MB`) là kích thước chuỗi **JSON UTF-8 chưa nén** đo ngay trong RAM sau khi khử trùng lặp (đã giảm gần một nửa so với `14,150 MB` mã nguồn TeX sạch đầu vào từ M1). Khi lưu xuống đĩa dưới định dạng cột **Parquet có nén**, dung lượng tiếp tục giảm thêm **~2.66 lần**, chỉ còn **`2.64 GB`**.
  - Khoảng chênh nhỏ `175` dòng giữa `m2_bib_stats.csv` (`1,277,115`) và 5 file `bibtex*.parquet` thực tế (`1,276,940`) là do bước xuất bảng Parquet cuối cùng lọc bỏ các mục trích dẫn rỗng khóa định danh để đảm bảo khóa chính `(arxiv_id, citation_key)` sạch tuyệt đối (`0` trùng lặp).
