"""Lop va ham phan tich toc do ha nhiet lam phat theo nhom hang."""

from __future__ import annotations

import pandas as pd

from .lop_co_so import LoiDuAnError


class LoiPhanTich(LoiDuAnError):
    """Loi goc cua khau phan tich."""


class KhongDuThangError(LoiPhanTich):
    """Chuoi khong co du thang co so lieu de tinh toan."""


class ThangTrungLapError(LoiPhanTich):
    """Mot nhom hang co nhieu gia tri cho cung mot thang."""


class ChuoiChiSo:
    """Chuoi chi so gia theo thang cua mot nhom hang, da dung du luoi thang.

    Tham so:
        ma_nhom: item_code cua nhom hang, vi du "SAF".
        ten_nhom: ten nhom hang, vi du "Food and beverages".
        gia_tri: chi so gia; chi muc la ngay, moi thang toi da mot gia tri.
        so_thang_cung_ky: so thang lui lai khi so sanh cung ky, thuong la 12.

    Ngoai le:
        KhongDuThangError: khi khong co thang nao co so lieu.
        ThangTrungLapError: khi mot thang xuat hien hon mot lan.
    """

    COT_MA = "item_code"
    COT_TEN = "item_name"
    COT_NGAY = "ngay"
    COT_GIA_TRI = "gia_tri"

    def __init__(
        self, ma_nhom: str, ten_nhom: str, gia_tri: pd.Series, so_thang_cung_ky: int = 12
    ) -> None:
        self._ma_nhom = ma_nhom
        self._ten_nhom = ten_nhom
        self._so_thang_cung_ky = so_thang_cung_ky
        self._gia_tri = self._dung_luoi_thang(gia_tri)

    @classmethod
    def tu_bang(
        cls, bang: pd.DataFrame, ma_nhom: str, so_thang_cung_ky: int = 12
    ) -> ChuoiChiSo:
        """Tao chuoi cua mot nhom hang tu bang da lam sach va da loc pham vi.

        Tham so:
            bang: bang co cac cot item_code, item_name, ngay, gia_tri.
            ma_nhom: item_code cua nhom can lay.
            so_thang_cung_ky: so thang lui lai khi so sanh cung ky.

        Tra ve:
            Doi tuong ChuoiChiSo cua nhom do.

        Ngoai le:
            KhongDuThangError: khi bang khong co dong nao cua ma_nhom.
            ThangTrungLapError: khi nhom co nhieu gia tri cho cung mot thang.
        """
        dong = bang.loc[bang[cls.COT_MA] == ma_nhom]
        if dong.empty:
            raise KhongDuThangError(f"Khong co dong nao cua nhom {ma_nhom}")
        gia_tri = pd.Series(dong[cls.COT_GIA_TRI].to_numpy(), index=dong[cls.COT_NGAY])
        return cls(ma_nhom, str(dong[cls.COT_TEN].iloc[0]), gia_tri, so_thang_cung_ky)

    def _dung_luoi_thang(self, gia_tri: pd.Series) -> pd.Series:
        thang = pd.to_datetime(gia_tri.index).to_period("M")
        trung = thang.duplicated()
        if trung.any():
            vi_du = [str(t) for t in thang[trung][:3]]
            raise ThangTrungLapError(
                f"Nhom {self._ma_nhom} co nhieu gia tri cho thang {vi_du}; "
                "kiem tra da loc vung, mua vu, ky chua"
            )
        chuoi = pd.Series(gia_tri.to_numpy(dtype=float), index=thang).sort_index()
        co_so_lieu = chuoi.dropna()
        if co_so_lieu.empty:
            raise KhongDuThangError(f"Nhom {self._ma_nhom} khong co thang nao co so lieu")
        luoi = pd.period_range(co_so_lieu.index.min(), co_so_lieu.index.max(), freq="M")
        return chuoi.reindex(luoi)

    @property
    def ma_nhom(self) -> str:
        """Ma nhom hang (item_code)."""
        return self._ma_nhom

    @property
    def ten_nhom(self) -> str:
        """Ten nhom hang."""
        return self._ten_nhom

    @property
    def gia_tri(self) -> pd.Series:
        """Ban sao chi so gia tren du luoi thang; thang khong co so lieu la NaN."""
        return self._gia_tri.copy()

    def __len__(self) -> int:
        return len(self._gia_tri)

    def __repr__(self) -> str:
        return (
            f"ChuoiChiSo(ma_nhom={self._ma_nhom!r}, ten_nhom={self._ten_nhom!r}, "
            f"tu={self._gia_tri.index[0]}, den={self._gia_tri.index[-1]}, so_thang={len(self)})"
        )
