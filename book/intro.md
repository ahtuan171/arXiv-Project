# arXiv Project

Báo cáo Milestone 1–3 của đồ án *Nhập môn Khoa học dữ liệu*: xây dựng tập dữ liệu và
hệ thống xử lý bài báo khoa học từ arXiv.

**Bảng 0.1.** Vai trò các chương.

| Chương | Nội dung |
|---|---|
| 1. Thu thập dữ liệu | Khám phá bài báo, tải mã nguồn TeX, thông tin tài liệu tham khảo, phân tích corpus thô |
| 2. Phân tích cấu trúc và chuẩn hóa | Cây phân cấp, chuẩn hóa, BibTeX, khử trùng lặp, phân tích dữ liệu sau xử lý |
| 3. Đối sánh tài liệu tham khảo | Xây dựng nhãn, xếp hạng ứng viên, đánh giá MRR và phân tích ablation |

## Từ dữ liệu thô đến bằng chứng đối sánh

Câu hỏi xuyên suốt là làm thế nào biến tài liệu khoa học không đồng nhất thành
các bản ghi có thể liên kết và đánh giá. Mỗi tầng giữ cả kết quả và những trường
hợp chưa xử lý được, để tỷ lệ thành công không che mất phạm vi dữ liệu.

```{raw} html
<div class="pipeline-overview" role="img" aria-label="M1 thu thập → M2 chuẩn hóa → M3 xếp hạng và đánh giá">
  <div><strong>M1 · Thu thập</strong>Metadata, phiên bản TeX/Bib và references.<br>Đầu ra: nguồn thô và manifest trạng thái.</div>
  <div><strong>M2 · Chuẩn hóa</strong>Cây nội dung và bibliography; khử trùng lặp xuyên phiên bản.<br>Đầu ra: elements, hierarchy, bibtex.</div>
  <div><strong>M3 · Đối sánh</strong>Tạo ứng viên, tính feature và xếp hạng top 5.<br>Đầu ra: predictions và đánh giá có phạm vi rõ.</div>
</div>
```

**Hình 0.1.** Đóng góp của ba milestone; các mũi tên biểu thị phụ thuộc dữ liệu,
không ngụ ý mọi bản ghi đều thành công hoặc được xác minh ngữ nghĩa.

## Cách đọc và tái lập

Đi từ câu hỏi, phương pháp tới hình/bảng, diễn giải và giới hạn trong từng chương.
Các hình và bảng được sinh từ dữ liệu tổng hợp đã commit khi build, không cần
raw Parquet, API hay huấn luyện lại. Mã hiển thị được thu gọn mặc định; dùng
“Show code” để xem. Các biểu đồ M2 có thể tương tác; JavaScript Plotly được nhúng
để không cần CDN khi mở chúng. Bảng và biểu đồ rộng cuộn trong khung riêng trên điện thoại để giữ nhãn dễ đọc.

Production M3 được mô tả theo revision riêng `46fbf46`, chưa nằm trên main.
Thí nghiệm bổ sung 14-feature và benchmark production 16-feature được phân biệt.
Một số giới hạn còn mở: bằng chứng duyệt nhãn độc lập, phạm vi kiểm tra dataset,
và sai lệch 175 mục thư mục M2. Đây là báo cáo kết quả quan sát, chưa phải chứng
nhận mọi yêu cầu nộp bài đã hoàn tất.

Đối chiếu [yêu cầu chính thức](https://hcmus-cs-ta.github.io/lab-book/intro-ds/statement/)
và [hướng dẫn tái lập](https://github.com/ahtuan171/arXiv-Project#readme).
Đề yêu cầu repository báo cáo riêng và dataset Hugging Face; trang hiện nằm
trong repository mã nguồn. Chưa có URL dataset công khai được xác minh trong
bằng chứng dùng cho bản báo cáo này, nên không đặt liên kết giả.

## Thành viên

**Bảng 0.2.** Thành viên nhóm.

| Họ tên | MSSV | Vai trò |
|---|---|---|
| Phạm Đắc Anh | 24120259 | Nhóm trưởng |
| Phạm Anh Tuấn | 24120238 | Thành viên |
| Nguyễn Duy Hào | 24120306 | Thành viên |
| Lý Phương Toàn | 24120231 | Thành viên |
| Phạm Xuân Duy | 24120295 | Thành viên |

Mã nguồn: <https://github.com/ahtuan171/arXiv-Project>
