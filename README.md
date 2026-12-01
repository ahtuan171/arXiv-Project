# arXiv Project

Đồ án *Nhập môn Khoa học dữ liệu* (HCMUS): thu thập (crawl), phân tích cấu trúc (parse) và ghép
trích dẫn (reference matching) cho các bài báo arXiv.

- **Jupyter Book (nội dung mới chỉ xuất bản sau khi nhánh `main` deploy thành công):** https://ahtuan171.github.io/arXiv-Project/
- **Đề bài:** https://hcmus-cs-ta.github.io/lab-book/intro-ds/statement/

Repository này là kho lưu trữ chung (Monorepo) của toàn bộ dự án, bao gồm mã nguồn
pipeline thu thập dữ liệu, các notebook phân tích EDA, và toàn bộ trang báo cáo Jupyter Book
tại thư mục `book/` (được cấu hình build/deploy qua GitHub Actions sau khi tích hợp lên `main`
tại https://ahtuan171.github.io/arXiv-Project/). Xem [hướng dẫn notebook 12 cell](src/README.md).

## Cấu trúc repo

```
src/            Mã nguồn pipeline (config.py, utils.py, các module crawl/parse/match)
notebooks/      Notebook khám phá, thử nghiệm
book/           Jupyter Book (báo cáo M1 + M2); hình và bảng sinh ra lúc build
tests/          Unit test (pytest)
ranges.yaml     Dải arXiv ID của từng thành viên
data/           Dữ liệu cục bộ — KHÔNG commit (đã .gitignore)
.github/        GitHub Actions: build và deploy book lên GitHub Pages
```

## Bắt đầu

```bash
git clone https://github.com/ahtuan171/arXiv-Project.git
cd arXiv-Project
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -q
```

Mỗi thành viên crawl **dải ID riêng** của mình:

1. Điền dải của bạn vào `ranges.yaml` (tìm theo MSSV trên sheet đăng ký, cột H–K).
2. Chọn dải bằng biến môi trường: `export ARXIV_MEMBER=member3`.
3. Dữ liệu ghi vào `data/raw/` (đổi thư mục bằng `ARXIV_DATA_DIR`).

Quy tắc dữ liệu chung:

- File trung gian và đầu ra dùng JSON Lines (`.jsonl`), UTF-8, một object mỗi dòng.
- Giá trị thiếu: chuỗi → `""`, danh sách → `[]`, số → `null`.
- Mọi arXiv ID trong dữ liệu và tên file đi qua `src.utils.clean_arxiv_id()`.
- Nghỉ tối thiểu 3 giây giữa hai lần gọi arXiv (`utils.RateLimiter`); scraper tiếp tục theo trạng thái mới nhất của từng ID (`src.recovery`), chỉ bỏ qua kết quả hoàn tất còn hợp lệ.
- Đo hiệu năng bằng `utils.measure` / `@utils.timed` (thời gian, RAM, disk); số liệu chính thức đo trên Google Colab chỉ CPU.

## Retry và phục hồi lỗi

Pipeline metadata, source và references dùng ledger riêng cho từng bước. Hết 5
lần gọi request vẫn là lỗi; chạy lại với `resume=True` sẽ thử lỗi tạm thời sau
thời gian chờ, không tải lại các ID thành công. Dùng `retry_errors=True` để thử
ngay hoặc sau khi sửa key/quyền. Hướng dẫn cấu hình notebook và đọc ledger xem
[Hướng dẫn pipeline](src/README.md#q3-các-id-từng-tải-lỗi-có-được-thử-lại-không);
crawler CLI theo member xem [Cào references](docs/crawl-references.md).

## Build báo cáo

```bash
pip install -r book/requirements.txt
jupyter-book build book          # kết quả: book/_build/html/index.html
```

Push lên `main` sẽ tự build và deploy lên GitHub Pages (Settings → Pages → Source = GitHub Actions).

## Quy trình làm việc

- Không commit trực tiếp lên `main`: tạo nhánh `ten-ban/ten-viec`, mở Pull Request, ít nhất một người review.
- Commit nhỏ, message rõ ràng; lịch sử commit thể hiện đóng góp của từng người.
- Chạy `python -m pytest -q` trước khi mở PR.
- Code có type hints và docstring.  

## Chạy notebook EDA

Cần Python 3.10 trở lên. Tạo môi trường và cài thư viện:

    python -m venv .venv
    .venv\Scripts\activate
    python -m pip install -r requirements.txt

Trên PowerShell, dòng kích hoạt là `.venv\Scripts\Activate.ps1`. Trên macOS/Linux là `source .venv/bin/activate`.

Các bước chạy:

1. Đặt các file CSV và `papers*.jsonl` vào `notebooks/data/eda_input/`.
2. Mở `notebooks/01_eda_m1.ipynb` trong VS Code, bấm Select Kernel và chọn `.venv`.
3. Chạy Run All. Bảng, JSON và hình sinh tự động nằm trong `notebooks/data/eda_output/`; đây là output phân tích, không phải báo cáo diễn giải.

### Reproduce M3 EDA (PR #17)

See [the M3 EDA guide](notebooks/README_m3.md) for the pinned CPython 3.11.17
lock, explicit five-member input manifest, clean-kernel runner, per-member quotas,
manual provenance checks, and train-only supplemental TF-IDF/ablation. Use a
fresh output directory and retain the audit/integrity status with exported
metrics. Predictions validation is not full Hugging Face dataset validation.
Review evidence and remaining blockers are recorded in `docs/pr17-review.md`.

## Nhóm

| Họ tên | MSSV | Vai trò |
|---|---|---|
| Phạm Đắc Anh | 24120259 | Nhóm trưởng |
| Phạm Anh Tuấn | 24120238 | Thành viên |
| Nguyễn Duy Hào | 24120306 | Thành viên |
| Lý Phương Toàn | 24120231 | Thành viên |
| Phạm Xuân Duy | 24120295 | Thành viên |
