import pandas as pd

# Các lớp lỗi
class LoiLamSach(Exception):
    """Lỗi gốc của quá trình làm sạch dữ liệu."""

class LoiDuLieuRong(LoiLamSach):
    """Bảng dữ liệu đầu vào rỗng."""

class LoiThieuCot(LoiLamSach):
    """Bảng thiếu cột bắt buộc."""

class LoiCotToanThieu(LoiLamSach):
    """Có cột chỉ toàn giá trị thiếu."""

class LoiKieuDuLieu(LoiLamSach):
    """Dữ liệu không ép được sang kiểu hợp lệ."""

# Hàm phụ
def cat_khoang_trang(gia_tri):
    """Nếu là chuỗi thì cắt khoảng trắng hai đầu, ngược lại giữ nguyên."""
    if isinstance(gia_tri, str):
        return gia_tri.strip()
    return gia_tri

def lam_sach_ten_cot(bang):
    """Trả về bản sao của bảng với tên cột đã được cắt khoảng trắng."""
    bang_moi = bang.copy()
    ten_cot_moi = []
    for ten_cot in bang_moi.columns:
        ten_cot_moi.append(str(ten_cot).strip())
    bang_moi.columns = ten_cot_moi
    return bang_moi

def chuan_hoa_ten_item(ten):
    """Đưa tên mặt hàng về chữ thường, gộp khoảng trắng và bỏ khoảng trắng trước dấu phẩy."""
    ten = " ".join(str(ten).split())
    ten = ten.replace(" ,", ",")
    return ten.lower()

# Biên bản làm sạch
class BienBanLamSach:
    """Lưu các con số thống kê sau khi làm sạch."""

    def __init__(self):
        self.so_dong_vao = 0
        self.so_dong_ra = 0
        self.gia_tri_thieu = 0
        self.danh_muc_chuan_hoa = 0
        self.ban_ghi_trung = 0
        self.loai_ky_khong_phai_thang = 0
        self.thong_ke_lam_sach = {}

    def tong_hop_thong_ke(self):
        """Gom các con số thành một từ điển và trả về từ điển đó."""
        self.thong_ke_lam_sach = {
            "so_dong_vao": self.so_dong_vao,
            "so_dong_ra": self.so_dong_ra,
            "gia_tri_thieu": self.gia_tri_thieu,
            "danh_muc_chuan_hoa": self.danh_muc_chuan_hoa,
            "ban_ghi_trung": self.ban_ghi_trung,
            "loai_ky_khong_phai_thang": self.loai_ky_khong_phai_thang,
        }
        return self.thong_ke_lam_sach

# Bộ làm sạch

class BoLamSach:
    """Làm sạch bảng dữ liệu chỉ số giá tiêu dùng(CPI)."""
    COT_DAU_RA = [
        "series_id",
        "ngay",
        "gia_tri",
        "area_code",
        "area_name",
        "item_code",
        "item_name",
        "display_level",
        "seasonal",
        "periodicity_code",
        "begin_year",
        "begin_period",
        "end_year",
        "end_period",
    ]
    COT_TOI_THIEU = ["series_id", "year", "period", "value", "item_code"]
    DANH_SACH_THANG = [
        "M01", "M02", "M03", "M04", "M05", "M06",
        "M07", "M08", "M09", "M10", "M11", "M12",
    ]

    def _kiem_tra_dau_vao(self, df):
        """Kiểm tra bảng đầu vào (rỗng, thiếu cột bắt buộc)."""
        if df is None or df.empty:
            raise LoiDuLieuRong("Bang du lieu dau vao rong.")

        bang = lam_sach_ten_cot(df)

        cac_cot_thieu = []
        for ten_cot in self.COT_TOI_THIEU:
            if ten_cot not in bang.columns:
                cac_cot_thieu.append(ten_cot)
        if len(cac_cot_thieu) > 0:
            raise LoiThieuCot("Thieu cot bat buoc: " + ", ".join(cac_cot_thieu))

        return bang

    def _cat_khoang_trang_va_doi_gach_ngang(self, bang, bien_ban):
        """Cắt khoảng trắng, đổi '-' thành NaN, kiểm tra cột toàn thiếu."""
        cot_chuoi = list(bang.select_dtypes(include=["object", "string"]).columns)
        so_gach_ngang = 0
        cot_toan_thieu = []

        for ten_cot in list(bang.columns):
            cot = bang[ten_cot]

            if ten_cot in cot_chuoi:
                cot = cot.map(cat_khoang_trang)

            la_gach_ngang = cot == "-"
            so_gach_ngang = so_gach_ngang + int(la_gach_ngang.sum())
            cot = cot.mask(la_gach_ngang)  # chỗ là '-' sẽ thành NaN

            if cot.isna().all():
                cot_toan_thieu.append(ten_cot)
            bang[ten_cot] = cot

        if len(cot_toan_thieu) > 0:
            raise LoiCotToanThieu("Cot toan gia tri thieu: " + ", ".join(cot_toan_thieu))

        bien_ban.gia_tri_thieu = so_gach_ngang
        return bang

    def _ep_kieu_so_va_ngay(self, bang, bien_ban):
        """Ép cột value sang số, bỏ kỳ không phải tháng, tạo cột ngày."""
        # Ép kiểu số. Nếu xuất hiện thêm NaN nghĩa là có chuỗi không phải số.
        gia_tri_so = pd.to_numeric(bang["value"], errors="coerce")
        so_nan_truoc = bang["value"].isna().sum()
        so_nan_sau = gia_tri_so.isna().sum()
        if so_nan_sau > so_nan_truoc:
            raise LoiKieuDuLieu("Phat sinh NaN la khi ep kieu cot value.")
        bang["gia_tri"] = gia_tri_so.astype(float)

        # Chỉ giữ các kỳ tháng M01 đến M12 (bỏ M13, S01, Q01, ...)
        la_thang = bang["period"].isin(self.DANH_SACH_THANG)
        bien_ban.loai_ky_khong_phai_thang = len(bang) - int(la_thang.sum())
        bang = bang[la_thang].copy()

        # Tạo cột ngày dạng YYYY-MM-01
        thang = bang["period"].astype(str).str[1:3]
        chuoi_ngay = bang["year"].astype(str) + "-" + thang + "-01"
        ngay = pd.to_datetime(chuoi_ngay, format="%Y-%m-%d", errors="coerce")
        if ngay.isna().any():
            raise LoiKieuDuLieu("Khong dung duoc cot ngay hop le.")
        bang["ngay"] = ngay

        return bang

    def _chuan_hoa_danh_muc_item(self, bang, bang_item, bien_ban):
        """Bước 4: đổi tên mặt hàng theo bảng danh mục cu.item (nếu có)."""
        if bang_item is None or bang_item.empty:
            return bang

        item_df = lam_sach_ten_cot(bang_item)
        if "item_code" not in item_df.columns or "item_name" not in item_df.columns:
            return bang

        # Làm sạch bảng danh mục, đổi thành từ điển {mã: tên}
        item_df = item_df[["item_code", "item_name"]].dropna()
        item_df["item_code"] = item_df["item_code"].astype(str).str.strip()
        item_df["item_name"] = item_df["item_name"].astype(str).str.strip()
        item_df = item_df.drop_duplicates(subset="item_code")
        anh_xa = dict(zip(item_df["item_code"], item_df["item_name"]))

        # Tên cũ (bảng chưa có cột item_name thì coi như toàn thiếu)
        if "item_name" in bang.columns:
            ten_cu = bang["item_name"]
        else:
            ten_cu = pd.Series(float("nan"), index=bang.index)
            
        # Tên mới: lấy theo danh mục, mã nào không có thì giữ tên cũ
        ten_moi = bang["item_code"].map(anh_xa).fillna(ten_cu)

        # Đếm số dòng tên thật sự đổi (sau khi chuẩn hóa)
        ten_cu_chuan = ten_cu.fillna("").map(chuan_hoa_ten_item)
        ten_moi_chuan = ten_moi.fillna("").map(chuan_hoa_ten_item)
        bien_ban.danh_muc_chuan_hoa = int((ten_cu_chuan != ten_moi_chuan).sum())

        bang["item_name"] = ten_moi
        return bang

    def _loai_trung_va_chon_cot_dau_ra(self, bang, bien_ban):
        """Bỏ dòng trùng, giữ 14 cột đầu ra."""
        so_dong_truoc = len(bang)
        bang = bang.drop_duplicates().reset_index(drop=True)
        bien_ban.ban_ghi_trung = so_dong_truoc - len(bang)

        # giữ đúng thứ tự 14 cột, cột nào chưa có tạo mới toàn NaN
        return bang.reindex(columns=self.COT_DAU_RA)

    def lam_sach(self, df, bang_item=None):
        """Thử nghiệm"""
        bien_ban = BienBanLamSach()

        bang = self._kiem_tra_dau_vao(df)
        bien_ban.so_dong_vao = len(bang)

        bang = self._cat_khoang_trang_va_doi_gach_ngang(bang, bien_ban)
        bang = self._ep_kieu_so_va_ngay(bang, bien_ban)
        bang = self._chuan_hoa_danh_muc_item(bang, bang_item, bien_ban)
        bang = self._loai_trung_va_chon_cot_dau_ra(bang, bien_ban)

        bien_ban.so_dong_ra = len(bang)
        bien_ban.tong_hop_thong_ke()
        return bang, bien_ban