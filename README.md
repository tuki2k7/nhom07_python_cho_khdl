# Phân tích tốc độ hạ nhiệt lạm phát theo nhóm hàng trong chỉ số giá tiêu dùng Mỹ sau cú sốc lạm phát 2021–2023

## Cau hoi phan tich

Sau đỉnh lạm phát giai đoạn 2021–2023, mỗi nhóm hàng trong chỉ số giá tiêu dùng Mỹ mất bao nhiêu tháng để mức tăng giá so với cùng kỳ xuống dưới 3% trong 3 tháng liên tiếp, và nhóm hàng nào hạ nhiệt nhanh nhất, chậm nhất?

## Nguon du lieu

| Ten | Loai | Tep trong kho | Duong dan tai | Giay phep | So dong | Kich thuoc |
|---|---|---|---|---|---|---|
| bang chinh | csv | `data/raw/bang_chinh.csv` | <URL> | <giay phep> | <n> | <MB> |
| bang tra cuu | json | `data/external/bang_tra_cuu.json` | <URL> | <giay phep> | <n> | <KB> |

Khoa ghep: `ma_doi_tuong` (ghep `left`, bang tra cuu duoc bo trung khoa truoc khi ghep;
cac dong khong khop khoa duoc giu lai va ghi vao nhat ky).

## Cach chay

```powershell
# 1. Tao moi truong ao va cai phu thuoc
python -m venv .venv
.\.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt

# 2. Dat du lieu tho: tai cac tep o muc "Nguon du lieu" ve, dat dung ten vao
#    data/raw/bang_chinh.csv va data/external/bang_tra_cuu.json

# 3. Kiem thu (khong can mang, khong can data/)
pytest -q

# 4. Chay toan bo
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml

# Hoac tung giai doan
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

Ket qua: `ket_qua/tom_tat.json`, `ket_qua/hinh/*.png`, `ket_qua/bang/*.csv`,
nhat ky chi tiet o `ket_qua/nhat_ky.log`.

## Cau truc thu muc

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
```#

## Danh sach lop

| Lop | Tep | Trach nhiem |
|---|---|---|
| CauHinh | `src/ten_goi/cau_hinh.py` | Doc `cau_hinh.yaml`, kiem tra khoa bat buoc va giai duong dan tuong doi. |
| NguonDuLieu | `src/ten_goi/lop_co_so.py` | Lop truu tuong: giao dien chung `doc()` cho moi loai nguon du lieu. |
| NguonCsv | `src/ten_goi/nap.py` | Doc mot tep CSV theo khoi, giu moi cot o dang chuoi. |
| NguonJson | `src/ten_goi/nap.py` | Doc tep JSON long nhau va lam phang thanh bang. |
| BoNapDuLieu | `src/ten_goi/nap.py` | Chua cac nguon, ghep bang tra cuu vao bang chinh theo khoa va kiem so dong. |
| BienBanLamSach | `src/ten_goi/lam_sach.py` | Ghi so o/dong da xu ly o tung buoc lam sach. |
| BoLamSach | `src/ten_goi/lam_sach.py` | Bo trung, ep kieu, chuan hoa danh muc, xu ly thieu, loc mien gia tri. |
| BoPhanTich | `src/ten_goi/phan_tich.py` | Tinh thong ke mo ta theo nhom va rut ra cac con so tra loi cau hoi. |
| BoVeBieuDo | `src/ten_goi/bieu_do.py` | Ve bieu do PNG tu ket qua cua mot BoPhanTich. |
| QuyTrinh | `chay.py` | Dieu phoi bon giai doan va ghi `tom_tat.json`. |
| LoiDuAn va cac lop con | `src/ten_goi/lop_co_so.py`, `lam_sach.py` | Ngoai le rieng cua chuong trinh (ThieuCotError, DuLieuRongError, ...). |

Ke thua: `NguonCsv`, `NguonJson` cai de `NguonDuLieu._doc_tep`.
Quan he chua: `BoNapDuLieu` nhan cac `NguonDuLieu`; `BoVeBieuDo` nhan mot `BoPhanTich`;
`BoLamSach`, `QuyTrinh` nhan mot `CauHinh`.

## Quyet dinh lam sach du lieu

| Khuyet tat | Cach xu ly | Ly do |
|---|---|---|
| Ban ghi trung | Bo dong trung theo `cot.khoa_trung`, giu dong dau | Dong nhap hai lan lam dem lap; giu dong dau de ket qua tat dinh. |
| Kieu du lieu sai | `to_numeric` / `to_datetime(errors="coerce")`, dem o khong doi duoc | Gia tri sai kieu khong dung duoc cho phep tinh; dem rieng de biet muc do. |
| Danh muc chua chuan hoa | Bo khoang trang thua, anh xa theo `lam_sach.chuan_hoa_danh_muc`, con lai viet hoa chu dau | Cung mot nhom viet nhieu kieu se bi tach thanh nhieu nhom khi groupby. |
| Gia tri thieu o cot bat buoc | Loai dong | Khong the dien gia tri hay ngay ma khong lam lech trung vi. |
| Gia tri thieu o cot danh muc (khoa khong khop bang tra cuu) | Dien "Khong ro", khong dua vao xep hang | Bo dong se lam mat du lieu am tham; giu lai de con dem duoc. |
| Gia tri ngoai mien (vd. am) | Loai dong theo `lam_sach.mien_gia_tri` | Gia tri am la loi do/nhap, khong co y nghia vat ly. |

So lieu cu the: xem `thong_ke_lam_sach` trong `ket_qua/tom_tat.json`.

## Ket qua chinh

<Chep cac con so trong muc `ket_qua` cua `ket_qua/tom_tat.json` sau lan chay cuoi.>

| Khoa | Gia tri |
|---|---|
| nhom_cao_nhat | |
| trung_vi_cao_nhat | |
| nhom_thap_nhat | |
| trung_vi_thap_nhat | |
| ty_so_cao_tren_thap | |

## Moi truong

- Python: <phien ban, vd. 3.14.2>
- He dieu hanh: <vd. Windows 11>
- Phu thuoc: `requirements.txt` (sinh bang `pip freeze` trong `.venv`)
