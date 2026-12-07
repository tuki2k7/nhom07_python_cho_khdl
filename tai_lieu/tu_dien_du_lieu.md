# Tu dien du lieu

Mo ta tung cot cua bang sach `data/processed/du_lieu_sach.csv` va nguon goc cua no.
Cap nhat bang nay khi doi luoc do trong `cau_hinh.yaml`.
Nguon: Bureau of Labor Statistics (BLS), CPI-U, tai ngay 03/11/2026.
## Bang chinh — `data/raw/bang_chinh.csv`

| Cot | Kieu | Don vi | Mien gia tri | Y nghia | Thieu thi xu ly the nao |
|---|---|---|---|---|---|
| ma_ban_ghi | chuoi | — | duy nhat sau khi bo trung | Dinh danh moi ban ghi | Loai dong |
| ngay | ngay (YYYY-MM-DD) | — | <tu ngay> den <den ngay> | Thoi diem phat sinh ban ghi | Loai dong |
| ma_doi_tuong | chuoi, viet hoa | — | khop `bang_tra_cuu.ma_doi_tuong` | Khoa ghep voi bang tra cuu | Loai dong |
| gia_tri | so thuc | <don vi> | >= 0 | Dai luong can phan tich | Loai dong |

## Bang tra cuu — `data/external/bang_tra_cuu.json`

| Cot | Kieu | Don vi | Mien gia tri | Y nghia | Thieu thi xu ly the nao |
|---|---|---|---|---|---|
| ma_doi_tuong | chuoi, viet hoa | — | duy nhat (bo trung truoc khi ghep) | Khoa ghep | — |
| nhom | chuoi danh muc | — | danh sach nhom sau chuan hoa | Nhom dung de so sanh | Dien "Khong ro" |

## Cot sinh ra trong khau phan tich

| Cot | Kieu | Don vi | Mien gia tri | Y nghia |
|---|---|---|---|---|
| thang | chuoi `YYYY-MM` | — | theo cot `ngay` | Thang cua ban ghi, dung de tong hop theo thoi gian |
