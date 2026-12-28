# Từ điển dữ liệu sau làm sạch (14 cột)

Mô tả 14 cột của bảng sạch `data/processed/du_lieu_sach.csv` được sinh ra bởi khâu làm sạch (`BoLamSach` / `lam_sach`) từ bảng ghép 16 cột của bộ dữ liệu BLS CPI-U (`cu`).
Cập nhật tài liệu này khi thay đổi lược đồ hoặc tham số trong `cau_hinh.yaml`.
Nguồn: Bureau of Labor Statistics (BLS), CPI-U, tải ngày 03/11/2026.

## Bảng dữ liệu sạch — `data/processed/du_lieu_sach.csv`

| STT | Tên cột | Kiểu dữ liệu | Đơn vị | Miền giá trị hợp lệ | Ý nghĩa & Cách xử lý khi thiếu |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `series_id` | Chuỗi (`string`) | — | Chuỗi không rỗng, đã cắt khoảng trắng hai đầu | Mã định danh chuỗi thời gian CPI; không được toàn bộ giá trị thiếu |
| 2 | `ngay` | Ngày (`datetime64`) | Ngày | Định dạng `YYYY-MM-01`, sinh từ `year` và kỳ tháng `M01`–`M12` | Mốc thời gian quan sát theo tháng; loại các kỳ không phải tháng (`M13`, `S01`–`S03`) |
| 3 | `gia_tri` | Số thực (`float64`) | Điểm chỉ số (1982–84 = 100) | Số thực hoặc `NaN` (đổi từ ký hiệu thiếu `"-"` và giữ nguyên dòng) | Giá trị chỉ số CPI ép từ cột `value`; giữ `NaN` để bảo toàn lưới thời gian |
| 4 | `area_code` | Chuỗi (`string`) | — | Mã khu vực đã cắt khoảng trắng (VD: `"0000"`) | Mã khu vực địa lý; đổi `"-"` thành `<NA>` nếu gặp |
| 5 | `area_name` | Chuỗi (`string`) | — | Tên khu vực đã cắt khoảng trắng | Tên khu vực địa lý từ danh mục `cu.area` |
| 6 | `item_code` | Chuỗi (`string`) | — | Mã nhóm/mặt hàng đã cắt khoảng trắng | Mã định danh nhóm hàng hoặc mặt hàng |
| 7 | `item_name` | Chuỗi (`string`) | — | Tên nhóm hàng đã cắt khoảng trắng, ưu tiên tên chuẩn (`item_name`) hoặc phần trước `" in "` trong `series_title` | Tên nhóm hàng/dịch vụ dùng cho phân tích và tổng hợp |
| 8 | `display_level` | Số nguyên (`Int64`) | Cấp bậc | Số nguyên cấp phân cấp (VD: `0` cho nhóm tổng hợp cấp 0) | Cấp độ phân cấp của nhóm hàng trong `cu.item`, ép từ chuỗi sang `Int64` |
| 9 | `seasonal` | Chuỗi (`string`) | — | Mã trạng thái mùa vụ sau cắt khoảng trắng (VD: `"U"`, `"S"`) | Trạng thái điều chỉnh yếu tố mùa vụ |
| 10 | `periodicity_code` | Chuỗi (`string`) | — | Mã tần suất công bố sau cắt khoảng trắng (VD: `"R"`, `"S"`) | Tần suất công bố chuỗi dữ liệu |
| 11 | `begin_year` | Số nguyên (`Int64`) | Năm | Năm 4 chữ số `YYYY` sau khi ép sang `Int64` | Năm bắt đầu ghi nhận của chuỗi |
| 12 | `begin_period` | Chuỗi (`string`) | Kỳ | Mã kỳ sau cắt khoảng trắng (VD: `M01`–`M12`, `M13`, `S01`–`S03`) | Kỳ bắt đầu ghi nhận của chuỗi |
| 13 | `end_year` | Số nguyên (`Int64`) | Năm | Năm 4 chữ số `YYYY` sau khi ép sang `Int64` | Năm kết thúc (mới nhất) của chuỗi |
| 14 | `end_period` | Chuỗi (`string`) | Kỳ | Mã kỳ sau cắt khoảng trắng (VD: `M01`–`M12`, `M13`, `S01`–`S03`) | Kỳ kết thúc (mới nhất) của chuỗi |