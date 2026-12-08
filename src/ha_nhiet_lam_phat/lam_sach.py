import numpy as np
import pandas as pd

KY_HIEU_THIEU = "-"
KHOA_TRUNG = ["series_id", "year", "period"]
MAU_KY_THANG = r"^M(0[1-9]|1[0-2])$"
MAU_TACH_TEN = r"^(.*?) in "

COT_BAT_BUOC = [
    "series_id", "year", "period", "value", "area_code", "item_code",
    "seasonal", "periodicity_code", "series_title", "begin_year",
    "begin_period", "end_year", "end_period", "item_name",
    "display_level", "area_name",
]

COT_DAU_RA = [
    "series_id", "ngay", "gia_tri", "area_code", "area_name", "item_code",
    "item_name", "display_level", "seasonal", "periodicity_code",
    "begin_year", "begin_period", "end_year", "end_period",
]


class LoiLamSach(Exception):
    """Ngoai le goc cua khau lam sach."""


class LoiDuLieuRong(LoiLamSach):
    """Du lieu dau vao rong (hoac rong sau khi loc ky thang)."""


class LoiThieuCot(LoiLamSach):
    """Thieu cot bat buoc."""


class LoiCotToanThieu(LoiLamSach):
    """Co cot chi toan gia tri thieu."""


class LoiKieuDuLieu(LoiLamSach):
    """Cot 'value' co gia tri khong ep duoc sang so."""


class BienBanLamSach:
    """Luu cac con so thong ke cua qua trinh lam sach."""

    def __init__(self) -> None:
        self.so_dong_vao: int = 0
        self.so_dong_ra: int = 0
        self.gia_tri_thieu: int = 0
        self.ban_ghi_trung: int = 0
        self.kieu_sai: int = 0
        self.danh_muc_chuan_hoa: int = 0
        self.loai_ky_khong_phai_thang: int = 0
        self.thong_ke_lam_sach: dict[str, int] = {}

    def tong_hop_thong_ke(self) -> dict[str, int]:
        """Tong hop tu dien 4 khoa thong ke lam sach."""
        self.thong_ke_lam_sach = {
            "gia_tri_thieu": int(self.gia_tri_thieu),
            "ban_ghi_trung": int(self.ban_ghi_trung),
            "kieu_sai": int(self.kieu_sai),
            "danh_muc_chuan_hoa": int(self.danh_muc_chuan_hoa),
        }
        return self.thong_ke_lam_sach


class BoLamSach:
    """Lam sach du lieu CPI: bang 16 cot -> bang 14 cot."""

    COT_DAU_RA = COT_DAU_RA

    @staticmethod
    def _chuan_hoa_so_sanh(chuoi: pd.Series) -> pd.Series:
        """Chuan hoa khoang trang va dau phay de so sanh ten."""
        return (
            chuoi.fillna("")
            .astype("string")
            .str.replace(r"\s*,\s*", ",", regex=True)
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
        )

    @staticmethod
    def _kiem_tra_va_chuan_hoa_cot(df: pd.DataFrame) -> pd.DataFrame:
        """Kiem tra bang rong, chuan hoa ten cot va kiem tra cot bat buoc."""
        if df is None or not isinstance(df, pd.DataFrame) or df.empty:
            raise LoiDuLieuRong("Bang du lieu dau vao rong.")

        bang_goc = df.copy()
        bang_goc.columns = [str(c).strip() for c in bang_goc.columns]

        thieu = [c for c in COT_BAT_BUOC if c not in bang_goc.columns]
        if thieu:
            raise LoiThieuCot("Thieu cot bat buoc: " + ", ".join(thieu))
        return bang_goc

    @staticmethod
    def _xu_ly_thieu_va_khoang_trang(
        bang_goc: pd.DataFrame, bien_ban: BienBanLamSach
    ) -> pd.DataFrame:
        """Cat khoang trang, doi ky hieu thieu thanh NaN va dem o thieu."""
        bang = bang_goc[COT_BAT_BUOC].astype("string").apply(lambda c: c.str.strip())
        la_thieu = (bang == KY_HIEU_THIEU).fillna(False).astype(bool)
        bien_ban.gia_tri_thieu = int(la_thieu.to_numpy().sum())
        bang = bang.mask(la_thieu)

        cot_toan_thieu = [c for c in bang.columns if bang[c].isna().all()]
        if cot_toan_thieu:
            raise LoiCotToanThieu("Cot toan gia tri thieu: " + ", ".join(cot_toan_thieu))
        return bang

    @staticmethod
    def _ep_gia_tri_so_va_dem_kieu_sai(
        bang: pd.DataFrame, bien_ban: BienBanLamSach
    ) -> pd.DataFrame:
        """Ep cot value sang so (gia_tri) va dem so o kieu sai."""
        so = pd.to_numeric(bang["value"], errors="coerce")
        if (bang["value"].notna() & so.isna()).any():
            raise LoiKieuDuLieu("Co gia tri khong hop le trong cot 'value'.")

        bang = bang.copy()
        bang["gia_tri"] = so.to_numpy(dtype=float, na_value=np.nan)
        bien_ban.kieu_sai = int(bang["series_id"].notna().sum() + so.notna().sum())
        return bang

    def _chuan_hoa_ten_danh_muc(
        self, bang: pd.DataFrame, bien_ban: BienBanLamSach
    ) -> pd.DataFrame:
        """Tach ten tu series_title va chuan hoa item_name khi khac."""
        ten_tach = bang["series_title"].str.extract(MAU_TACH_TEN, expand=False).str.strip()
        co_ten = ten_tach.notna() & (ten_tach != "")
        can_doi = co_ten & (
            self._chuan_hoa_so_sanh(ten_tach) != self._chuan_hoa_so_sanh(bang["item_name"])
        )
        bien_ban.danh_muc_chuan_hoa = int(can_doi.sum())

        bang = bang.copy()
        bang["item_name"] = bang["item_name"].where(~can_doi, ten_tach)
        return bang

    @staticmethod
    def _loai_ban_ghi_trung(
        bang: pd.DataFrame, bien_ban: BienBanLamSach
    ) -> pd.DataFrame:
        """Loai ban ghi trung theo KHOA_TRUNG, giu dong dau tien."""
        so_dong_truoc = len(bang)
        bang_sach = bang.drop_duplicates(subset=KHOA_TRUNG, keep="first")
        bien_ban.ban_ghi_trung = int(so_dong_truoc - len(bang_sach))
        return bang_sach

    @staticmethod
    def _loc_ky_thang_va_tao_ngay(
        bang: pd.DataFrame, bien_ban: BienBanLamSach
    ) -> pd.DataFrame:
        """Loc ky thang hop le va tao cot ngay dang YYYY-MM-01."""
        la_thang = bang["period"].str.match(MAU_KY_THANG, na=False)
        bien_ban.loai_ky_khong_phai_thang = int((~la_thang).sum())

        bang_thang = bang[la_thang].copy()
        if bang_thang.empty:
            raise LoiDuLieuRong("Khong con dong thang hop le sau khi loc ky.")

        nam_sach = bang_thang["year"].str.replace(r"\.0$", "", regex=True).str.strip()
        chuoi_ngay = nam_sach + "-" + bang_thang["period"].str.slice(1, 3) + "-01"
        ngay = pd.to_datetime(chuoi_ngay, format="%Y-%m-%d", errors="coerce")
        if ngay.isna().any():
            raise LoiKieuDuLieu("Khong tao duoc cot 'ngay' hop le.")

        bang_thang["ngay"] = ngay
        return bang_thang

    def lam_sach_kem_bien_ban(
        self, df: pd.DataFrame
    ) -> tuple[pd.DataFrame, BienBanLamSach]:
        """Lam sach va tra ve (bang sach 14 cot, bien ban thong ke)."""
        bang_goc = self._kiem_tra_va_chuan_hoa_cot(df)
        bien_ban = BienBanLamSach()
        bien_ban.so_dong_vao = len(bang_goc)

        bang = self._xu_ly_thieu_va_khoang_trang(bang_goc, bien_ban)
        bang = self._ep_gia_tri_so_va_dem_kieu_sai(bang, bien_ban)
        bang = self._chuan_hoa_ten_danh_muc(bang, bien_ban)
        bang = self._loai_ban_ghi_trung(bang, bien_ban)
        bang = self._loc_ky_thang_va_tao_ngay(bang, bien_ban)

        bien_ban.so_dong_ra = len(bang)
        bien_ban.tong_hop_thong_ke()
        return bang[COT_DAU_RA].reset_index(drop=True), bien_ban


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach du lieu CPI."""
    bang_sach, _ = BoLamSach().lam_sach_kem_bien_ban(df)
    return bang_sach


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Tra ve 4 thong ke lam sach tinh tren bang truoc khi lam sach."""
    _ = sau
    _, bien_ban = BoLamSach().lam_sach_kem_bien_ban(truoc)
    return bien_ban.tong_hop_thong_ke()