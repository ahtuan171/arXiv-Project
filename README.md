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
book/           Jupyter Book (báo cáo M1 + M2 + M3); hình và bảng sinh ra lúc build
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

### Reproduce M2 EDA (PR #16)

Use Python 3.11 and a fresh environment. Install `book/requirements.txt`.
Place all five members' `m2_tree_stats*.csv`, `m2_bib_stats*.csv`,
`m2_dedup_stats*.csv`, `m2_system_benchmark*.csv`, `m1_discovery_stats*.csv`,
`m1_download_stats*.csv`, and the five `bibtex*.parquet` exports in a dedicated
input directory. Do not mix overlapping exports. Keep `book/_data/m1_summary.json`
for the assigned-target denominator. These are existing outputs; no crawling,
parsing or deduplication needs to run again.

```sh
python3.11 -m venv /tmp/arxiv-m2-eda
. /tmp/arxiv-m2-eda/bin/activate
python -m pip install -r book/requirements.txt
python -m ipykernel install --prefix "$VIRTUAL_ENV" --name arxiv-review
export M2_EDA_INPUT=/absolute/path/to/five-member-inputs
python -m nbconvert --to notebook --execute notebooks/02_eda_m2.ipynb \
  --ExecutePreprocessor.kernel_name=arxiv-review \
  --ExecutePreprocessor.timeout=1800 --output 02_eda_m2.executed.ipynb
python -m unittest discover -s book/tests -v
jupyter-book build book --warningiserror
```

EDA writes summaries and plots to `notebooks/data/eda_output/` (or the selected
input directory's sibling `eda_output/`) and updates `book/_data/`. Review those
files before committing. A Book build uses committed summaries and does not
independently reproduce the five-member raw-data audit.

To isolate the 175-entry bibliography discrepancy using existing outputs:

```sh
python -m src.scripts.audit_m2_bib_export \
  --stats /inputs/m2_dedup_stats_*.csv \
  --parquet /inputs/bibtex*.parquet --output /tmp/m2-reconciliation
```

Inspect per-publication deltas, missing statistics, duplicate keys, input hashes
and empty keys. Matching aggregate totals for one member do not resolve the
whole-group difference. Empty-key removal must not be claimed without before/
after records or export logs; the checked-in export code does not show that filter.
See `docs/pr16-review.md` for the review status and evidence.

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
The [M3 chapter](book/03_m3_matching.ipynb) builds from committed summaries.
See the [review report](docs/pr17-review.md) for evidence and provenance status.

## Nhóm

| Họ tên | MSSV | Vai trò |
|---|---|---|
| Phạm Đắc Anh | 24120259 | Nhóm trưởng |
| Phạm Anh Tuấn | 24120238 | Thành viên |
| Nguyễn Duy Hào | 24120306 | Thành viên |
| Lý Phương Toàn | 24120231 | Thành viên |
| Phạm Xuân Duy | 24120295 | Thành viên |


## Final Jupyter Book: storytelling and offline reproduction

The three Vietnamese chapters explain crawling, hierarchical parsing, and reference
matching. M3 consumes the canonical schema-3 evidence in
`docs/review-evidence/m3/five-member-run/`; report execution never fits a model.
Production M3 source is documented at revision `46fbf46`, not imported into main.
The independent poster branch/PR #18 is not merged by this work.

```sh
uv venv --python 3.11 /tmp/arxiv-book-env
uv pip install --python /tmp/arxiv-book-env/bin/python -r book/requirements.txt
PATH="/tmp/arxiv-book-env/bin:$PATH" python -m unittest discover -s book/tests -v
PATH="/tmp/arxiv-book-env/bin:$PATH" jupyter-book clean book --all
PATH="/tmp/arxiv-book-env/bin:$PATH" jupyter-book build book --all --warningiserror
```

Install dependencies first; book compilation then uses committed summaries only.
All notebooks execute afresh (`execute_notebooks: force`); no raw datasets, API calls,
or production training are required. Plotly is embedded for offline chart rendering;
the standard theme's MathJax renderer may require network access for mathematical typesetting.
Code is collapsed with a toggle, and wide tables scroll inside the article on mobile.
Build output remains ignored. See [implementation plan](docs/final-book-plan.md) and
[review evidence](docs/final-book-review.md) for comparison, validation and limitations.
The public Pages site changes only after a main-branch deployment succeeds.

Submission limitations remain explicit: independent manual-label curation is unresolved,
M2 has a 175-entry discrepancy across 14 publications, full HF dataset schema validation
is unperformed, and no public dataset URL has been verified. The official statement
also calls for a separate report repository; this book currently lives in the code repository.
