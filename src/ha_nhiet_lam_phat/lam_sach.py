"""Khau lam sach du lieu"""

import logging
from typing import Any

import numpy as np
import pandas as pd

try:
    from .cau_hinh import CauHinh
    from .lop_co_so import LoiCauHinhError, LoiDuAnError
except ImportError:
    try:
        from cau_hinh import CauHinh
        from lop_co_so import LoiCauHinhError, LoiDuAnError
    except ImportError:
        CauHinh = Any  # type: ignore[misc,assignment]
        LoiCauHinhError = KeyError  # type: ignore[misc,assignment]
        LoiDuAnError = Exception  # type: ignore[misc,assignment]

logger = logging.getLogger(__name__)

"""Các hằng số cấu hình và mẫu regex dùng cho nạp, kiểm tra và làm sạch dữ liệu."""
KY_HIEU_THIEU = ["-"]
KHOA_TRUNG = ["series_id", "year", "period"]
MAU_KY_THANG = r"^M(0[1-9]|1[0-2])$"
MAU_TACH_TEN = r"^(.*?) in "

"""Giải thích
- KY_HIEU_THIEU: Danh sách ký hiệu đại diện giá trị thiếu (vd: ["-"]) để quy đổi về
  NA/NaN/None trước khi ép kiểu hoặc tính toán.
- KHOA_TRUNG: Bộ cột khóa định danh (["series_id", "year", "period"]) để phát hiện
  bản ghi trùng lặp (phục vụ kiểm tra khóa trùng / ngoại lệ trùng dữ liệu).
- MAU_KY_THANG: Regex kiểm tra mã tháng hợp lệ từ M01 đến M12 (khớp toàn chuỗi).
- MAU_TACH_TEN: Regex lấy phần tên ngắn nhất đứng trước cụm " in " (vd: "A in B" -> "A");
  cần xử lý riêng trường hợp không khớp hoặc có nhiều cụm " in ".
"""

COT_BAT_BUOC = [
    "series_id",
    "year",
    "period",
    "value",
    "area_code",
    "item_code",
    "seasonal",
    "periodicity_code",
    "series_title",
    "begin_year",
    "begin_period",
    "end_year",
    "end_period",
    "item_name",
    "display_level",
    "area_name",
]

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


def lay_nhom_dict(cau_hinh: Any, ten_nhom: str) -> dict[str, Any]:
    if cau_hinh is None:
        return {}
    if isinstance(cau_hinh, dict):
        nhom = cau_hinh.get(ten_nhom)
        return nhom if isinstance(nhom, dict) else {}
    try:
        nhom = cau_hinh[ten_nhom]
        if isinstance(nhom, dict):
            return nhom
    except (KeyError, TypeError, LoiCauHinhError):
        pass
    nhom = getattr(cau_hinh, ten_nhom, None)
    return nhom if isinstance(nhom, dict) else {}


def lay_nhom_lam_sach(cau_hinh: Any) -> dict[str, Any]:
    return lay_nhom_dict(cau_hinh, "lam_sach")


def doc_gia_tri_cau_hinh(cau_hinh: Any, khoa: str, mac_dinh: Any) -> Any:
    nhom = lay_nhom_lam_sach(cau_hinh)
    if khoa in nhom and nhom[khoa] is not None:
        return nhom[khoa]
    if isinstance(cau_hinh, dict) and khoa in cau_hinh and cau_hinh[khoa] is not None:
        return cau_hinh[khoa]
    return mac_dinh


def chuan_hoa_ky_hieu_thieu(gia_tri: Any) -> list[str]:
    if gia_tri is None:
        return ["-"]
    if isinstance(gia_tri, str):
        chuoi = gia_tri.strip()
        return [chuoi] if chuoi else []
    if isinstance(gia_tri, (list, tuple, set)):
        return [
            str(x).strip()
            for x in gia_tri
            if x is not None and str(x).strip() != ""
        ]
    chuoi = str(gia_tri).strip()
    return [chuoi] if chuoi else []


def lay_danh_sach_cot_bat_buoc(cau_hinh: Any) -> list[str]:
    nhom_lam_sach = lay_nhom_lam_sach(cau_hinh)
    if "cot_bat_buoc" in nhom_lam_sach and nhom_lam_sach["cot_bat_buoc"] is not None:
        return list(nhom_lam_sach["cot_bat_buoc"])
    nhom_ghep = lay_nhom_dict(cau_hinh, "ghep")
    if "cot_sau_ghep" in nhom_ghep and nhom_ghep["cot_sau_ghep"] is not None:
        return list(nhom_ghep["cot_sau_ghep"])
    if isinstance(cau_hinh, dict) and cau_hinh.get("cot_bat_buoc") is not None:
        return list(cau_hinh["cot_bat_buoc"])
    return list(COT_BAT_BUOC)


def lay_danh_sach_cot_dau_ra(cau_hinh: Any) -> list[str]:
    nhom_lam_sach = lay_nhom_lam_sach(cau_hinh)
    for khoa in ("cot_sau_lam_sach", "cot_dau_ra"):
        if khoa in nhom_lam_sach and nhom_lam_sach[khoa] is not None:
            return list(nhom_lam_sach[khoa])
    if isinstance(cau_hinh, dict):
        for khoa in ("cot_sau_lam_sach", "cot_dau_ra"):
            if cau_hinh.get(khoa) is not None:
                return list(cau_hinh[khoa])
    return list(COT_DAU_RA)


#  Nhom ngoai le cua khau lam sach
class LoiLamSach(LoiDuAnError):
    """Ngoai le goc cua khau lam sach."""


class LoiDuLieuRong(LoiLamSach):
    """Du lieu dau vao rong (hoac rong sau khi loc ky thang)."""


class LoiThieuCot(LoiLamSach):
    """Thieu cot bat buoc."""


class LoiCotToanThieu(LoiLamSach):
    """Co cot chi toan gia tri thieu."""


class LoiKieuDuLieu(LoiLamSach):
    """Du lieu khong ep duoc sang kieu mong muon."""


#  Bien ban luu thong ke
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


#  Bo lam sach chinh
class BoLamSach:
    """Lam sach du lieu CPI: chuyen tu bang 16 cot sang bang 14 cot."""

    COT_DAU_RA = COT_DAU_RA

    def __init__(self, cau_hinh: Any = None) -> None:
        """Khoi tao BoLamSach va doc cac tham so tu CauHinh."""
        self.cau_hinh = cau_hinh
        gia_tri_thieu_cfg = doc_gia_tri_cau_hinh(
            cau_hinh, "ky_hieu_thieu", KY_HIEU_THIEU
        )
        self.ky_hieu_thieu_ds: list[str] = chuan_hoa_ky_hieu_thieu(gia_tri_thieu_cfg)
        self.ky_hieu_thieu: str = (
            self.ky_hieu_thieu_ds[0] if self.ky_hieu_thieu_ds else "-"
        )
        self.khoa_trung: list[str] = list(
            doc_gia_tri_cau_hinh(cau_hinh, "khoa_trung", KHOA_TRUNG)
        )
        self.mau_ky_thang: str = str(
            doc_gia_tri_cau_hinh(cau_hinh, "mau_ky_thang", MAU_KY_THANG)
        )
        self.mau_tach_ten: str = str(
            doc_gia_tri_cau_hinh(cau_hinh, "mau_tach_ten", MAU_TACH_TEN)
        )
        self.cot_bat_buoc: list[str] = lay_danh_sach_cot_bat_buoc(cau_hinh)
        self.cot_dau_ra: list[str] = lay_danh_sach_cot_dau_ra(cau_hinh)
        self.cot_sau_lam_sach: list[str] = list(self.cot_dau_ra)

    def kiem_tra_va_chuan_hoa_cot(self, df: pd.DataFrame) -> pd.DataFrame:
        """Kiem tra bang rong, lam gon ten cot va kiem tra du cot bat buoc."""
        if df is None or not isinstance(df, pd.DataFrame) or df.empty:
            logger.error("Du lieu dau vao rong hoac khong phai DataFrame.")
            raise LoiDuLieuRong("Bang du lieu dau vao rong.")

        bang_goc = df.copy()
        bang_goc.columns = [str(c).strip() for c in bang_goc.columns]

        cot_thieu = [c for c in self.cot_bat_buoc if c not in bang_goc.columns]
        if cot_thieu:
            logger.error("Thieu cot bat buoc: %s", ", ".join(cot_thieu))
            raise LoiThieuCot("Thieu cot bat buoc: " + ", ".join(cot_thieu))

        return bang_goc

    def xu_ly_thieu_va_khoang_trang(
        self, bang_goc: pd.DataFrame, bien_ban: BienBanLamSach
    ) -> pd.DataFrame:
        """Cat khoang trang, doi ky hieu thieu thanh NA va dem o thieu."""
        bang = (
            bang_goc[self.cot_bat_buoc]
            .astype("string")
            .apply(lambda cot: cot.str.strip())
        )

        if self.ky_hieu_thieu_ds:
            la_thieu = (
                bang.apply(lambda cot: cot.isin(self.ky_hieu_thieu_ds))
                .fillna(False)
                .astype(bool)
            )
        else:
            la_thieu = pd.DataFrame(False, index=bang.index, columns=bang.columns)

        bien_ban.gia_tri_thieu = int(la_thieu.to_numpy().sum())
        bang = bang.mask(la_thieu)

        cot_toan_thieu = [cot for cot in bang.columns if bang[cot].isna().all()]
        if cot_toan_thieu:
            logger.error("Co cot toan gia tri thieu: %s", ", ".join(cot_toan_thieu))
            raise LoiCotToanThieu("Cot toan gia tri thieu: " + ", ".join(cot_toan_thieu))

        logger.debug(
            "Da dem %d o thieu theo ky hieu %s.",
            bien_ban.gia_tri_thieu,
            self.ky_hieu_thieu_ds,
        )
        return bang

    @staticmethod
    def ep_gia_tri_so_va_dem_kieu_sai(
        bang: pd.DataFrame,
        bien_ban: BienBanLamSach,
        *,
        bat_loi: bool = True,
    ) -> pd.DataFrame:
        """Ep cot value sang so (gia_tri), dem kieu sai va tuy chon bao loi."""
        so = pd.to_numeric(bang["value"], errors="coerce")
        la_kieu_sai = bang["value"].notna() & so.isna()
        bien_ban.kieu_sai = int(la_kieu_sai.sum())

        if bien_ban.kieu_sai > 0:
            logger.warning(
                "Co %d gia tri khong hop le trong cot 'value'.", bien_ban.kieu_sai
            )
            if bat_loi:
                raise LoiKieuDuLieu("Co gia tri khong hop le trong cot 'value'.")

        bang = bang.copy()
        bang["gia_tri"] = so.to_numpy(dtype=float, na_value=np.nan)
        return bang

    def chuan_hoa_ten_danh_muc(
        self, bang: pd.DataFrame, bien_ban: BienBanLamSach
    ) -> pd.DataFrame:
        """So sanh ten tach tu series_title voi item_name chuan va giu ten chuan."""
        ten_tach = (
            bang["series_title"]
            .astype("string")
            .str.extract(self.mau_tach_ten, expand=False)
            .str.strip()
        )
        ten_chuan = bang["item_name"].astype("string").str.strip()

        co_ten_tach = ten_tach.notna() & (ten_tach != "")
        khac_ten_chuan = co_ten_tach & (ten_tach != ten_chuan.fillna(""))

        bien_ban.danh_muc_chuan_hoa = int(khac_ten_chuan.sum())

        bang_moi = bang.copy()
        bang_moi["item_name"] = ten_chuan
        thieu_ten_chuan = bang_moi["item_name"].isna() | (bang_moi["item_name"] == "")
        bang_moi.loc[thieu_ten_chuan, "item_name"] = ten_tach[thieu_ten_chuan]
        return bang_moi

    def loai_ban_ghi_trung(
        self, bang: pd.DataFrame, bien_ban: BienBanLamSach
    ) -> pd.DataFrame:
        """Loai bo ban ghi trung theo khoa_trung, giu lai dong dau tien."""
        so_dong_truoc = len(bang)
        bang_sach = bang.drop_duplicates(subset=self.khoa_trung, keep="first")
        bien_ban.ban_ghi_trung = int(so_dong_truoc - len(bang_sach))
        logger.debug("Da loai %d ban ghi trung.", bien_ban.ban_ghi_trung)
        return bang_sach

    def loc_ky_thang_va_tao_ngay(
        self, bang: pd.DataFrame, bien_ban: BienBanLamSach
    ) -> pd.DataFrame:
        """Loc dung ky thang theo mau_ky_thang va tao cot ngay dang YYYY-MM-01."""
        la_thang = bang["period"].str.match(self.mau_ky_thang, na=False)
        bien_ban.loai_ky_khong_phai_thang = int((~la_thang).sum())

        bang_thang = bang[la_thang].copy()
        if bang_thang.empty:
            logger.error("Khong con dong thang hop le sau khi loc ky.")
            raise LoiDuLieuRong("Khong con dong thang hop le sau khi loc ky.")

        nam_sach = bang_thang["year"].str.replace(r"\.0$", "", regex=True).str.strip()
        chuoi_ngay = nam_sach + "-" + bang_thang["period"].str.slice(1, 3) + "-01"
        ngay = pd.to_datetime(chuoi_ngay, format="%Y-%m-%d", errors="coerce")

        if ngay.isna().any():
            logger.error("Khong tao duoc cot 'ngay' hop le.")
            raise LoiKieuDuLieu("Khong tao duoc cot 'ngay' hop le.")

        bang_thang["ngay"] = ngay

        for cot in ("begin_year", "end_year", "display_level"):
            if cot in bang_thang.columns:
                bang_thang[cot] = pd.to_numeric(bang_thang[cot]).astype("Int64")

        return bang_thang

    def lam_sach_kem_bien_ban(
        self, df: pd.DataFrame, *, bat_loi: bool = True
    ) -> tuple[pd.DataFrame, BienBanLamSach]:
        """Thuc hien toan bo buoc lam sach va tra ve (bang sach, bien ban)."""
        logger.info("Bat dau quy trinh lam sach du lieu CPI.")
        bang_goc = self.kiem_tra_va_chuan_hoa_cot(df)

        bien_ban = BienBanLamSach()
        bien_ban.so_dong_vao = len(bang_goc)

        bang = self.xu_ly_thieu_va_khoang_trang(bang_goc, bien_ban)
        bang = self.ep_gia_tri_so_va_dem_kieu_sai(bang, bien_ban, bat_loi=bat_loi)
        bang = self.chuan_hoa_ten_danh_muc(bang, bien_ban)
        bang = self.loai_ban_ghi_trung(bang, bien_ban)
        bang = self.loc_ky_thang_va_tao_ngay(bang, bien_ban)

        bien_ban.so_dong_ra = len(bang)
        bien_ban.tong_hop_thong_ke()

        logger.info(
            "Hoan tat lam sach: vao=%d, ra=%d, thieu=%d, trung=%d, ky_loai=%d.",
            bien_ban.so_dong_vao,
            bien_ban.so_dong_ra,
            bien_ban.gia_tri_thieu,
            bien_ban.ban_ghi_trung,
            bien_ban.loai_ky_khong_phai_thang,
        )
        return bang[self.cot_dau_ra].reset_index(drop=True), bien_ban


#  Hai ham giao dien chinh cho cac thanh vien khac dung
def lam_sach(df: pd.DataFrame, cau_hinh: Any = None) -> pd.DataFrame:
    """Lam sach du lieu CPI va tra ve bang du lieu sach 14 cot.

    Tham so:
        df: Bang du lieu dau vao dang DataFrame (16 cot).
        cau_hinh: Doi tuong CauHinh hoac dict tham so lam sach (tuy chon).

    Tra ve:
        Bang du lieu sau khi lam sach gom 14 cot theo COT_DAU_RA.

    Ngoai le:
        LoiDuLieuRong: Khi du lieu dau vao rong hoac rong sau khi loc ky thang.
        LoiThieuCot: Khi thieu mot hoac nhieu cot bat buoc.
        LoiCotToanThieu: Khi co cot chi toan gia tri thieu.
        LoiKieuDuLieu: Khi gia tri khong ep duoc sang kieu hop le.
    """
    bang_sach, _ = BoLamSach(cau_hinh=cau_hinh).lam_sach_kem_bien_ban(df)
    return bang_sach


def thong_ke_lam_sach(
    truoc: pd.DataFrame, sau: pd.DataFrame, cau_hinh: Any = None
) -> dict[str, int]:
    """Tra ve 4 chi so thong ke lam sach tinh tren bang truoc khi lam sach.

    Tham so:
        truoc: Bang du lieu goc truoc khi lam sach.
        sau: Bang du lieu sau khi lam sach (giu de dung chu ky ham).
        cau_hinh: Doi tuong CauHinh hoac dict tham so lam sach (tuy chon).

    Tra ve:
        Tu dien gom 4 khoa: gia_tri_thieu, ban_ghi_trung, kieu_sai,
        danh_muc_chuan_hoa.

    Ngoai le:
        LoiDuLieuRong: Khi du lieu dau vao rong hoac rong sau khi loc ky thang.
        LoiThieuCot: Khi thieu mot hoac nhieu cot bat buoc.
        LoiCotToanThieu: Khi co cot chi toan gia tri thieu.
        LoiKieuDuLieu: Khi gia tri khong ep duoc sang kieu hop le.
    """
    _ = sau
    logger.debug("Tinh thong ke lam sach tren bang du lieu dau vao.")
    _, bien_ban = BoLamSach(cau_hinh=cau_hinh).lam_sach_kem_bien_ban(
        truoc, bat_loi=False
    )
    return bien_ban.tong_hop_thong_ke()