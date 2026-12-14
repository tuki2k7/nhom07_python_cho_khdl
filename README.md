# Phân tích tốc độ hạ nhiệt lạm phát theo nhóm hàng trong chỉ số giá tiêu dùng Mỹ sau cú sốc lạm phát 2021–2023

## Câu hỏi phân tích:

Sau đỉnh lạm phát giai đoạn 2021–2023, mỗi nhóm hàng trong chỉ số giá tiêu dùng Mỹ mất bao nhiêu tháng để mức tăng giá so với cùng kỳ xuống dưới 3% trong 3 tháng liên tiếp, và nhóm hàng nào hạ nhiệt nhanh nhất, chậm nhất?

## Nguồn dữ liệu:

Bộ dữ liệu sử dụng trong đồ án là chuỗi chỉ số giá tiêu dùng dành cho toàn bộ người tiêu dùng đô thị Mỹ (CPI-U — bộ chuỗi `cu`) do Cục Thống kê Lao động Hoa Kỳ (U.S. Bureau of Labor Statistics — BLS) công bố công khai. Dữ liệu thuộc phạm vi công cộng (Public Domain), cho phép sử dụng tự do cho mục đích học tập và nghiên cứu.

Dữ liệu thô được tải vào ngày **03/11/2026** (mốc số liệu mới nhất đến tháng **09/2026**), gồm 4 tệp văn bản phân cách bằng phím Tab (`\t`) đặt trong thư mục `data/raw/` (chỉ đọc, không chỉnh sửa thủ công):

| Tệp | Kích thước | Vai trò | Khóa ghép | Mô tả nội dung |
| :--- | :--- | :--- | :--- | :--- |
| `cu.data.0.Current` | 46,9 MB | Bảng số liệu chính | `series_id` | Lưu giá trị chỉ số giá theo từng chuỗi, năm (`year`) và kỳ (`period`), gồm 1.170.617 dòng dữ liệu thô |
| `cu.series` | 1,3 MB | Bảng danh mục chuỗi | `series_id` | Cung cấp mã vùng (`area_code`), mã mặt hàng (`item_code`), trạng thái điều chỉnh mùa vụ (`seasonal`), chu kỳ (`periodicity_code`), tiêu đề chuỗi và mốc thời gian |
| `cu.item` | 16 KB | Bảng danh mục nhóm hàng | `item_code` | Cung cấp tên chuẩn (`item_name`) và cấp phân loại (`display_level`) để xác định 8 nhóm hàng lớn cấp 0 |
| `cu.area` | 2 KB | Bảng danh mục khu vực | `area_code` | Cung cấp tên khu vực địa lý (`area_name`), dùng lọc toàn nước Mỹ (`0000`) |

**Tính đa nguồn:** Bốn tệp có lược đồ cột khác nhau và được hợp nhất theo chiều ngang (`merge` trái) qua ba khóa `series_id`, `item_code`, `area_code` mà không làm thay đổi số dòng gốc (1.170.617 dòng, 16 cột). Nếu loại bỏ bảng danh mục `cu.item`, bảng số liệu chỉ còn mã định danh và không thể xác định tên hay cấp của 8 nhóm hàng để trả lời câu hỏi phân tích.

**Nơi tải bản sao dữ liệu thô của nhóm:** [Thư mục Google Drive dữ liệu BLS (bản chốt 03/11/2026)](https://drive.google.com/drive/folders/1o_K3IMGoRYJ7bVe2MzHqnr0qGx8oNWX6?usp=sharing).

## Cách chạy:

Toàn bộ lệnh dưới đây được chạy từ thư mục gốc của kho mã (`nhom07_python_cho_khdl`) và không yêu cầu kết nối mạng sau khi đã cài đặt thư viện và đặt đủ dữ liệu thô.

### 1. Sao chép kho mã và tạo môi trường ảo:

**Trên Windows (PowerShell):**

```powershell
git clone https://github.com/tuki2k7/nhom07_python_cho_khdl.git
cd nhom07_python_cho_khdl
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

**Trên Linux / macOS (Bash / Zsh):**

```bash
git clone https://github.com/tuki2k7/nhom07_python_cho_khdl.git
cd nhom07_python_cho_khdl
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Chuẩn bị dữ liệu thô:

Tải đủ 4 tệp (`cu.data.0.Current`, `cu.series`, `cu.item`, `cu.area`) từ liên kết ở mục Nguon du lieu và đặt trực tiếp vào thư mục data/raw/:

```text 
data/raw/
├── cu.area
├── cu.data.0.Current
├── cu.item
└── cu.series
```

(Lưu ý: Không mở bằng Excel rồi lưu lại để tránh làm thay đổi định dạng gốc của tệp.)

### 3. Chạy kiểm thử tự động:

Bộ kiểm thử chạy độc lập trên dữ liệu mẫu trong `tests/du_lieu_mau/`, không cần kết nối mạng và không cần thư mục `data/`:

```powershell
pytest -q
```

### 4. Chạy chương trình phân tích:

Chạy toàn bộ 4 giai đoạn (nạp, làm sạch, phân tích, vẽ biểu đồ) từ đầu đến cuối:

```powershell
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```
Hoặc chạy riêng từng giai đoạn theo đúng thứ tự:

```powershell
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

### 5. Kết quả đầu ra:

Sau khi hoàn tất với mã thoát 0, toàn bộ đầu ra được tạo tại:

* Dữ liệu trung gian và dữ liệu sạch: `data/interim/du_lieu_ghep.csv, data/interim/thong_ke_lam_sach.json, data/processed/du_lieu_sach.csv`
* Bảng số liệu kết quả: `ket_qua/bang/b1_xep_hang_nhom.csv, ket_qua/bang/b2_muc_tang_theo_thang.csv, ket_qua/bang/b3_do_nhay.csv`
* Biểu đồ (PNG): `ket_qua/hinh/h1_muc_tang_tung_nhom.png, ket_qua/hinh/h2_so_thang_ha_nhiet.png, ket_qua/hinh/h3_ban_do_nhiet.png`
* Tổng hợp số liệu và nhật ký chạy: `ket_qua/tom_tat.json, ket_qua/nhat_ky.log`

## Cấu trúc thư mục:

```
nhom07_python_cho_khdl/
|-- README.md                          # mo ta du an, nguon du lieu, cach chay, ket qua chinh
|-- PHAN_CONG.md                       # bang phan cong 4 cot va so commit tung thanh vien
|-- requirements.txt                   # phu thuoc Python, ghim phien ban chinh xac (pip freeze)
|-- cau_hinh.yaml                      # moi duong dan va tham so phan tich, khong ghi trong ma
|-- chay.py                            # diem vao CLI duy nhat dieu phoi 4 giai doan (QuyTrinh)
|-- pytest.ini                         # cau hinh chay bo kiem thu pytest
|-- .gitignore                         # loai tru data/, ket_qua/, .venv/, __pycache__/
|-- data/                              # du lieu du an (khong commit len Git)
|   |-- raw/                           # du lieu goc BLS chi doc: cu.data.0.Current, cu.series, cu.item, cu.area
|   |-- external/                      # bang tra cuu tu nguon ngoai (de trong; 4 tep BLS dat tai raw/)
|   |-- interim/                       # du_lieu_ghep.csv, thong_ke_lam_sach.json (sinh ra tu ma)
|   `-- processed/                     # du_lieu_sach.csv (du lieu sach dung cho khau phan tich)
|-- src/
|   `-- ha_nhiet_lam_phat/             # goi ma nguon chinh cua du an
|       |-- __init__.py                # xuat 6 ham cong khai bat buoc (__all__)
|       |-- cau_hinh.py                # CauHinh (doc va kiem tra cau_hinh.yaml)
|       |-- lop_co_so.py               # NguonDuLieu (ABC), TieuChiHaNhiet (ABC), LoiDuAnError va cac lop ngoai le
|       |-- nap.py                     # BangBlsChinh, BangBlsTraCuu, BoGhepBang, nap_du_lieu
|       |-- lam_sach.py                # BoLamSach, BienBanLamSach, LoiLamSach, lam_sach, thong_ke_lam_sach
|       |-- phan_tich.py               # Dinh, ChuoiChiSo, HaNhietTheoNguong, HaNhietTheoTyLeDinh, BoPhanTichHaNhiet, tong_hop, tra_loi_cau_hoi
|       `-- bieu_do.py                 # BoVeBieuDo, ve_bieu_do
|-- tests/                             # bo kiem thu tu dong (khong can mang, khong can data/)
|   |-- du_lieu_mau/                   # 4 tep mau BLS (< 100 KB): cu.data.0.Current, cu.series, cu.item, cu.area
|   |-- conftest.py                    # fixture dung chung cho pytest
|   |-- test_nap.py                    # kiem thu nap du lieu
|   |-- test_lam_sach.py               # kiem thu lam sach du lieu
|   |-- test_phan_tich.py              # kiem thu phan tich va kiem tra do nhay
|   `-- test_bieu_do.py                # kiem thu ve bieu do
|-- notebooks/
|   `-- 1.0-khao-sat-ban-dau.ipynb     # so tay khao sat ban dau du lieu CPI
|-- ket_qua/                           # ket qua sinh ra tu ma (khong commit len Git)
|   |-- hinh/                          # h1_muc_tang_tung_nhom.png, h2_so_thang_ha_nhiet.png, h3_ban_do_nhiet.png
|   |-- bang/                          # b1_xep_hang_nhom.csv, b2_muc_tang_theo_thang.csv, b3_do_nhay.csv
|   |-- tom_tat.json                   # cac so lieu chinh (13 khoa)
|   `-- nhat_ky.log                    # nhat ky chi tiet lan chay gan nhat
`-- tai_lieu/
    |-- BAO_CAO.pdf                    # bao cao do an 
    |-- SLIDE.pdf                      # tep trinh chieu 
    `-- tu_dien_du_lieu.md             # y nghia, don vi, mien gia tri tung cot
```

## Danh sách lớp:

| Lop | Tep | Trach nhiem |
|---|---|---|
| `CauHinh` | `src/ha_nhiet_lam_phat/cau_hinh.py` | Đọc `cau_hinh.yaml`, kiểm tra khóa bắt buộc và giải đường dẫn tương đối. |
| `NguonDuLieu` | `src/ha_nhiet_lam_phat/lop_co_so.py` | Lớp trừu tượng (ABC): giao diện chung `doc()` cho mọi nguồn dữ liệu. |
| `TieuChiHaNhiet` | `src/ha_nhiet_lam_phat/lop_co_so.py` | Lớp trừu tượng (ABC): giao diện chung cho các tiêu chí xác định mốc hạ nhiệt. |
| `BangBlsChinh` | `src/ha_nhiet_lam_phat/nap.py` | Kế thừa `NguonDuLieu`: đọc tệp số liệu CPI chính (`cu.data.0.Current`) theo khối, giữ dạng chuỗi. |
| `BangBlsTraCuu` | `src/ha_nhiet_lam_phat/nap.py` | Kế thừa `NguonDuLieu`: đọc bảng danh mục BLS (`cu.series`, `cu.item`, `cu.area`) và kiểm tra khóa không trùng. |
| `BoGhepBang` | `src/ha_nhiet_lam_phat/nap.py` | Chứa các nguồn dữ liệu, ghép trái các bảng tra cứu vào bảng chính và kiểm soát không đổi số dòng. |
| `BienBanLamSach` | `src/ha_nhiet_lam_phat/lam_sach.py` | Lưu và tổng hợp số liệu thống kê khuyết tật (`gia_tri_thieu`, `ban_ghi_trung`, `kieu_sai`, `danh_muc_chuan_hoa`). |
| `BoLamSach` | `src/ha_nhiet_lam_phat/lam_sach.py` | Cắt khoảng trắng, xử lý thiếu, ép kiểu, chuẩn hóa tên, loại trùng, lọc kỳ tháng và dựng cột `ngay`. |
| `ChuoiChiSo` | `src/ha_nhiet_lam_phat/phan_tich.py` | Dựng lưới tháng liên tục cho một nhóm hàng, tính mức tăng cùng kỳ và tìm đỉnh trong cửa sổ 2021–2023. |
| `HaNhietTheoNguong` | `src/ha_nhiet_lam_phat/phan_tich.py` | Kế thừa `TieuChiHaNhiet`: xác định mốc hạ nhiệt theo ngưỡng % (`< 3%`) và độ nhạy. |
| `HaNhietTheoTyLeDinh` | `src/ha_nhiet_lam_phat/phan_tich.py` | Kế thừa `TieuChiHaNhiet`: xác định mốc hạ nhiệt theo tỷ lệ so với đỉnh (`<= 50%` đỉnh) để kiểm tra độ nhạy. |
| `BoPhanTichHaNhiet` | `src/ha_nhiet_lam_phat/phan_tich.py` | Lọc phạm vi (Mỹ, U, R, 8 nhóm cấp 0), chạy phân tích, xếp hạng `b1`, tạo `b2`, `b3` và rút ra 10 khóa `ket_qua`. |
| `BoVeBieuDo` | `src/ha_nhiet_lam_phat/bieu_do.py` | Vẽ và lưu 3 biểu đồ PNG (`h1`, `h2`, `h3`) từ kết quả của `BoPhanTichHaNhiet`. |
| `QuyTrinh` | `chay.py` | Điều phối 4 giai đoạn (`nap`, `lam-sach`, `phan-tich`, `bieu-do`), ghi `nhat_ky.log` và `tom_tat.json`. |
| `LoiDuAnError` và các lớp con | `src/ha_nhiet_lam_phat/lop_co_so.py`, `lam_sach.py`, `phan_tich.py` | Hệ thống ngoại lệ riêng của chương trình (`ThieuTepError`, `BangRongError`, `ThieuCotError`, `KhoaTrungError`, `LoiGhepBangError`, `LoiLamSach`, `LoiPhanTich`, ...). |

* **Kế thừa**: `BangBlsChinh`, `BangBlsTraCuu` kế thừa `NguonDuLieu`; `HaNhietTheoNguong`, `HaNhietTheoTyLeDinh` kế thừa `TieuChiHaNhiet`.
* **Quan hệ chứa**: `BoGhepBang` chứa các `NguonDuLieu`; `BoPhanTichHaNhiet` chứa `CauHinh`, các `ChuoiChiSo` và `TieuChiHaNhiet`; `BoVeBieuDo` nhận một `BoPhanTichHaNhiet`; `QuyTrinh` chứa một `CauHinh`.

## Quyết định làm sạch dữ liệu:

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
| :--- | :--- | :--- |
| Giá trị thiếu dạng ký hiệu `"-"` và khoảng trắng thừa ở đầu/cuối chuỗi | Cắt khoảng trắng hai đầu, đổi `"-"` thành `NA`/`NaN` và giữ nguyên dòng (không xóa dòng hay nội suy) | Giữ nguyên cấu trúc lưới tháng liên tục để tính chênh lệch cùng kỳ chính xác, tránh tạo số liệu giả |
| Sai kiểu dữ liệu (`value` ở dạng chuỗi; `year` và `period` tách rời) | Ép `value` sang `float64` (`gia_tri`), lọc kỳ tháng `^M(0[1-9]|1[0-2])$` và ghép năm + kỳ thành `ngay` (`YYYY-MM-01`) | Đảm bảo thực hiện đúng phép tính số học, sắp xếp theo thời gian và loại trừ kỳ không phải tháng (`M13`, `S01`–`S03`) |
| Tên nhóm hàng chưa đồng bộ với tiền tố trong `series_title` | Tách phần trước `" in "` từ `series_title`, đối chiếu chuẩn hóa khoảng trắng/dấu phẩy và giữ tên chuẩn (`item_name`) | Thống nhất tên nhóm hàng trên toàn bảng để tổng hợp và so sánh không bị lệch nhãn |
| Bản ghi trùng lặp theo khóa chuỗi và kỳ | Loại bỏ dòng trùng theo `["series_id", "year", "period"]`, giữ bản ghi đầu tiên (`keep="first"`) | Tránh đếm trùng bản ghi và giữ kết quả xử lý nhất quán, có tính lặp lại |
| Dư thừa cột sau bước ghép 16 cột và tạo cột mới | Chọn xuất đúng 14 cột theo `cot_sau_lam_sach` (`COT_DAU_RA`) vào `data/processed/du_lieu_sach.csv` | Giữ bảng dữ liệu đầu ra gọn gàng, đúng lược đồ cho khâu phân tích và vẽ biểu đồ |

Số liệu cụ thể: xem `thong_ke_lam_sach` trong `ket_qua/tom_tat.json`.

## Kết quả chính:

Các con số trong mục `ket_qua` của `ket_qua/tom_tat.json` (tiêu chuẩn chính: `< 3%` trong `3` tháng liên tiếp sau đỉnh `2021-01..2023-12`):

| Khoa | Gia tri |
|---|---|
| `nhom_nhanh_nhat` | `Medical care` |
| `so_thang_nhanh_nhat` | `5` |
| `nhom_cham_nhat` | `Other goods and services; Housing` |
| `so_thang_toi_thieu_cham_nhat` | `44` |
| `nhom_cham_nhat_da_ha_nhiet` | `Apparel` |
| `so_thang_cham_nhat_da_ha_nhiet` | `18` |
| `so_nhom_xep_hang` | `7` |
| `so_nhom_chua_ha_nhiet` | `2` |
| `so_nhom_tang_lai` | `5` |
| `thang_cuoi_du_lieu` | `2026-09` |

## Môi trường:

* Hệ điều hành đã chạy thử: Windows 11 (64-bit).
* Phiên bản Python: Python 3.14.0 (bộ thư viện trong `requirements.txt` tương thích với Python 3.11 – 3.14).
* Thư viện chính: `pandas`, `numpy`, `matplotlib`, `PyYAML`, `pytest` — toàn bộ phiên bản phụ thuộc được ghim chính xác bằng `==` trong tệp `requirements.txt` (sinh từ `pip freeze` trong `.venv`).
* Yêu cầu mạng và tính tái lập: Chương trình và bộ kiểm thử chạy hoàn toàn ngoại tuyến (offline) sau khi cài đặt `requirements.txt`, sử dụng đường dẫn tương đối tính từ thư mục gốc và `seed: 20262` cố định trong `cau_hinh.yaml`.
