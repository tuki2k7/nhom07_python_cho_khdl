from __future__ import annotations

from dataclasses import dataclass
import logging
from typing import Any

import numpy as np
import pandas as pd

try:
    from .cau_hinh import CauHinh
    from .lop_co_so import BangRongError, LoiDuAnError, ThieuCotError
except ImportError:
    CauHinh = Any  # type: ignore[misc,assignment]
    LoiDuAnError = Exception
    BangRongError = Exception
    ThieuCotError = Exception

logger = logging.getLogger(__name__)


class LoiLamSach(LoiDuAnError):
    """Ngoai le goc cua khau lam sach."""


class LoiDuLieuRong(BangRongError, LoiLamSach):
    """Ngoai le khi du lieu dau vao rong."""


class LoiThieuCot(ThieuCotError, LoiLamSach):
    """Ngoai le khi thieu cot bat buoc."""


class LoiCotToanThieu(LoiLamSach):
    """Ngoai le khi co cot chi toan gia tri thieu."""


class LoiKieuDuLieu(LoiLamSach):
    """Ngoai le khi du lieu khong ep kieu duoc."""


@dataclass
class BienBanLamSach:
    """Luu cac thong ke trong qua trinh lam sach."""

    so_dong_vao: int = 0
    so_dong_ra: int = 0
    gia_tri_thieu: int = 0
    kieu_sai: int = 0
    danh_muc_chuan_hoa: int = 0
    ban_ghi_trung: int = 0
    loai_ky_khong_phai_thang: int = 0

    def thong_ke_4_khoa(self) -> dict[str, int]:
        """Tra ve tu dien thong ke gom 4 khoa bat buoc."""
        return {
            "gia_tri_thieu": int(self.gia_tri_thieu),
            "ban_ghi_trung": int(self.ban_ghi_trung),
            "kieu_sai": int(self.kieu_sai),
            "danh_muc_chuan_hoa": int(self.danh_muc_chuan_hoa),
        }


MAC_DINH_LAM_SACH: dict[str, Any] = {
    "ky_hieu_thieu": "-",
    "khoa_trung": ["series_id", "year", "period"],
    "mau_ky_thang": r"^M(0[1-9]|1[0-2])$",
    "mau_tach_ten": r"^(.*?) in ",
    "doi_ten_cot": {"value": "gia_tri"},
    "cot_sau_lam_sach": [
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
    ],
}

COT_BAT_BUOC_16_COT: list[str] = [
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


class BoLamSach:
    """Lam sach va chuan hoa du lieu CPI."""

    COT_DAU_RA: list[str] = MAC_DINH_LAM_SACH["cot_sau_lam_sach"]

    def __init__(self, cau_hinh: CauHinh | dict[str, Any] | None = None) -> None:
        """Khoi tao tham so lam sach tu cau hinh."""
        self.cau_hinh = cau_hinh
        tham_so = self._lay_tham_so_lam_sach(cau_hinh)

        self.ky_hieu_thieu: str = str(tham_so.get("ky_hieu_thieu", "-"))
        self.khoa_trung: list[str] = list(
            tham_so.get("khoa_trung", ["series_id", "year", "period"])
        )
        self.mau_ky_thang: str = str(
            tham_so.get("mau_ky_thang", r"^M(0[1-9]|1[0-2])$")
        )
        self.mau_tach_ten: str = str(tham_so.get("mau_tach_ten", r"^(.*?) in "))
        self.doi_ten_cot: dict[str, str] = dict(
            tham_so.get("doi_ten_cot", {"value": "gia_tri"})
        )
        self.cot_sau_lam_sach: list[str] = list(
            tham_so.get("cot_sau_lam_sach", MAC_DINH_LAM_SACH["cot_sau_lam_sach"])
        )
        self.COT_DAU_RA = self.cot_sau_lam_sach

    @staticmethod
    def _lay_tham_so_lam_sach(
        cau_hinh: CauHinh | dict[str, Any] | None,
    ) -> dict[str, Any]:
        """Lay phan cau hinh lam_sach tu doi tuong cau hinh hoac dict."""
        if cau_hinh is None:
            return dict(MAC_DINH_LAM_SACH)
        if isinstance(cau_hinh, dict):
            phan = cau_hinh.get("lam_sach", cau_hinh)
            return dict(MAC_DINH_LAM_SACH) | dict(phan)
        if hasattr(cau_hinh, "get") and callable(cau_hinh.get):
            phan = cau_hinh.get("lam_sach", {}) or {}
            return dict(MAC_DINH_LAM_SACH) | dict(phan)
        if hasattr(cau_hinh, "du_lieu") and isinstance(cau_hinh.du_lieu, dict):
            phan = cau_hinh.du_lieu.get("lam_sach", {}) or {}
            return dict(MAC_DINH_LAM_SACH) | dict(phan)
        return dict(MAC_DINH_LAM_SACH)

    @staticmethod
    def _chuan_hoa_chuoi_so_sanh(chuoi: pd.Series) -> pd.Series:
        """Chuan hoa dau phay va khoang trang de so sanh ten."""
        return (
            chuoi.fillna("")
            .astype(str)
            .str.replace(r"\s*,\s*", ",", regex=True)
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
        )

    def _kiem_tra_dau_vao(self, df: pd.DataFrame) -> pd.DataFrame:
        """Kiem tra du lieu rong va cac cot bat buoc."""
        if df is None or not isinstance(df, pd.DataFrame) or df.empty:
            raise LoiDuLieuRong("Bang du lieu dau vao rong.")

        bang = df.copy()
        bang.columns = [str(cot).strip() for cot in bang.columns]
        thieu = [cot for cot in COT_BAT_BUOC_16_COT if cot not in bang.columns]
        if thieu:
            raise LoiThieuCot("Thieu cot bat buoc: " + ", ".join(thieu))
        return bang

    def _cat_khoang_trang_va_dem_thieu(
        self, bang: pd.DataFrame, bien_ban: BienBanLamSach
    ) -> pd.DataFrame:
        """Cat khoang trang, doi ky hieu thieu thanh NaN va dem."""
        tong_thieu = 0
        for ten_cot in bang.columns:
            cot = bang[ten_cot]
            if pd.api.types.is_object_dtype(cot) or pd.api.types.is_string_dtype(cot):
                cot = cot.astype("string").str.strip()

            la_thieu = (cot == self.ky_hieu_thieu).fillna(False)
            tong_thieu += int(la_thieu.sum())
            cot = cot.mask(la_thieu, np.nan)

            if cot.isna().all():
                raise LoiCotToanThieu(f"Cot '{ten_cot}' chi toan gia tri thieu.")
            bang[ten_cot] = cot

        bien_ban.gia_tri_thieu = tong_thieu
        return bang

    def _dem_kieu_sai_va_ep_so(
        self, bang: pd.DataFrame, bien_ban: BienBanLamSach
    ) -> pd.DataFrame:
        """Dem o kieu sai va ep cot value sang so."""
        so_series_id = int(bang["series_id"].notna().sum())
        value_sach = bang["value"].astype(str).str.strip()
        la_trong = bang["value"].isna() | (value_sach == "")
        gia_tri_so = pd.to_numeric(value_sach.where(~la_trong, np.nan), errors="coerce")

        if bool(((~la_trong) & gia_tri_so.isna()).any()):
            raise LoiKieuDuLieu("Co gia tri khong hop le trong cot 'value'.")

        bien_ban.kieu_sai = so_series_id + int(gia_tri_so.notna().sum())
        bang["gia_tri"] = gia_tri_so.astype(float)
        return bang

    def _chuan_hoa_ten_item_tu_series_title(
        self, bang: pd.DataFrame, bien_ban: BienBanLamSach
    ) -> pd.DataFrame:
        """Tach ten tu series_title va cap nhat item_name khi khac."""
        ten_tach = (
            bang["series_title"]
            .astype("string")
            .str.extract(self.mau_tach_ten, expand=False)
        )
        co_ten = ten_tach.notna() & (ten_tach.str.strip() != "")
        can_doi = co_ten & (
            self._chuan_hoa_chuoi_so_sanh(ten_tach)
            != self._chuan_hoa_chuoi_so_sanh(bang["item_name"])
        )
        bien_ban.danh_muc_chuan_hoa = int(can_doi.sum())
        bang["item_name"] = bang["item_name"].where(~can_doi, ten_tach.str.strip())
        return bang

    def _loai_trung(
        self, bang: pd.DataFrame, bien_ban: BienBanLamSach
    ) -> pd.DataFrame:
        """Loai ban ghi trung theo khoa_trung va giu ban ghi dau."""
        thieu = [cot for cot in self.khoa_trung if cot not in bang.columns]
        if thieu:
            raise LoiThieuCot("Thieu cot khoa trung: " + ", ".join(thieu))

        truoc = len(bang)
        bang_sach = bang.drop_duplicates(subset=self.khoa_trung, keep="first").reset_index(
            drop=True
        )
        bien_ban.ban_ghi_trung = truoc - len(bang_sach)
        return bang_sach

    def _tao_cot_ngay_va_loc_ky_thang(
        self, bang: pd.DataFrame, bien_ban: BienBanLamSach
    ) -> pd.DataFrame:
        """Loc ky thang hop le va tao cot ngay YYYY-MM-01."""
        la_thang = bang["period"].astype("string").str.match(self.mau_ky_thang, na=False)
        bien_ban.loai_ky_khong_phai_thang = int((~la_thang).sum())

        bang_thang = bang.loc[la_thang].copy()
        if bang_thang.empty:
            raise LoiDuLieuRong("Khong con dong thang hop le sau khi loc ky.")

        chuoi_ngay = (
            bang_thang["year"].astype("string").str.strip()
            + "-"
            + bang_thang["period"].astype("string").str.slice(1, 3)
            + "-01"
        )
        ngay = pd.to_datetime(chuoi_ngay, format="%Y-%m-%d", errors="coerce")
        if bool(ngay.isna().any()):
            raise LoiKieuDuLieu("Khong tao duoc cot 'ngay' hop le.")

        bang_thang["ngay"] = ngay
        return bang_thang

    def lam_sach_kem_bien_ban(
        self, df: pd.DataFrame
    ) -> tuple[pd.DataFrame, BienBanLamSach]:
        """Chay quy trinh lam sach va tra ve bang sach kem bien ban."""
        logger.info("Bat dau lam_sach du lieu CPI.")
        bang = self._kiem_tra_dau_vao(df)

        bien_ban = BienBanLamSach(so_dong_vao=len(bang))
        bang = self._cat_khoang_trang_va_dem_thieu(bang, bien_ban)
        bang = self._dem_kieu_sai_va_ep_so(bang, bien_ban)
        bang = self._chuan_hoa_ten_item_tu_series_title(bang, bien_ban)
        bang = self._loai_trung(bang, bien_ban)
        bang = self._tao_cot_ngay_va_loc_ky_thang(bang, bien_ban)
        bang = bang.reindex(columns=self.cot_sau_lam_sach).reset_index(drop=True)

        bien_ban.so_dong_ra = len(bang)
        logger.info(
            "Hoan tat lam_sach | vao=%d | ra=%d | bi_loai=%d (ky=%d, trung=%d)",
            bien_ban.so_dong_vao,
            bien_ban.so_dong_ra,
            bien_ban.so_dong_vao - bien_ban.so_dong_ra,
            bien_ban.loai_ky_khong_phai_thang,
            bien_ban.ban_ghi_trung,
        )
        return bang, bien_ban

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang du lieu va tra ve DataFrame 14 cot."""
        bang_sach, _ = self.lam_sach_kem_bien_ban(df)
        return bang_sach


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach du lieu CPI tu bang dau vao."""
    return BoLamSach().lam_sach(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Tra ve 4 thong ke lam sach tu bang truoc va sau."""
    _ = sau
    _, bien_ban = BoLamSach().lam_sach_kem_bien_ban(truoc)
    return bien_ban.thong_ke_4_khoa()