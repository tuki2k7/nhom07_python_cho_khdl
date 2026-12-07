"""Lop va ham phan tich toc do ha nhiet lam phat theo nhom hang."""

from __future__ import annotations

import logging

from typing import Any, NamedTuple

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    BangRongError,
    LoiCauHinhError,
    LoiDuAnError,
    ThieuCotError,
    TieuChiHaNhiet,
)

logger = logging.getLogger(__name__)

TRANG_THAI_DA_HA_NHIET = "da_ha_nhiet"
TRANG_THAI_CHUA_HA_NHIET = "chua_ha_nhiet"
TRANG_THAI_KHONG_XEP_HANG = "khong_xep_hang"


class LoiPhanTich(LoiDuAnError):
    """Loi goc cua khau phan tich."""


class KhongDuThangError(LoiPhanTich):
    """Chuoi khong co du thang co so lieu de tinh toan."""


class ThangTrungLapError(LoiPhanTich):
    """Mot nhom hang co nhieu gia tri cho cung mot thang."""


class CotToanThieuError(LoiPhanTich):
    """Mot cot bat buoc cua bang dau vao toan gia tri thieu."""


class KhongNhomNaoVuotNguongError(LoiPhanTich):
    """Khong co nhom hang nao vuot nguong ha nhiet de xep hang."""


class Dinh(NamedTuple):
    """Dinh cua muc tang so voi cung ky trong mot cua so thoi gian."""

    thang: pd.Period
    muc_tang: float  # phan tram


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
    def thang_cuoi(self) -> pd.Period:
        """Thang cuoi cung tinh duoc muc tang cung ky (hoac thang cuoi co chi so)."""
        co_muc_tang = self.muc_tang_cung_ky.dropna()
        if not co_muc_tang.empty:
            return co_muc_tang.index[-1]
        return self._gia_tri.index[-1]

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

    @property
    def muc_tang_cung_ky(self) -> pd.Series:
        """Muc tang so voi cung ky, tinh bang phan tram.

        Cong thuc: (gia tri thang t / gia tri thang t - so_thang_cung_ky - 1) * 100.

        Tra ve:
            Series cung chi muc voi `gia_tri` (du luoi thang). La NaN khi thang t
            hoac thang cung ky truoc do khong co gia tri.
        """
        cung_ky = self._gia_tri.shift(self._so_thang_cung_ky)
        return (self._gia_tri / cung_ky - 1.0) * 100.0

    def dinh(self, tu: str, den: str) -> Dinh:
        """Tim thang co muc tang so voi cung ky cao nhat trong cua so [tu, den], tinh ca hai dau.

        Tham so:
            tu: thang dau cua cua so, dang "YYYY-MM".
            den: thang cuoi cua cua so, dang "YYYY-MM".

        Tra ve:
            Dinh(thang, muc_tang). Nhieu thang cung bang muc cao nhat thi lay thang som nhat.

        Ngoai le:
            KhongDuThangError: khi trong cua so khong co thang nao tinh duoc muc tang.
        """
        thang_tu = pd.Period(tu, freq="M")
        thang_den = pd.Period(den, freq="M")
        muc_tang = self.muc_tang_cung_ky
        trong_cua_so = muc_tang.loc[
            (muc_tang.index >= thang_tu) & (muc_tang.index <= thang_den)
        ].dropna()
        if trong_cua_so.empty:
            raise KhongDuThangError(
                f"Nhom {self._ma_nhom} khong co muc tang trong cua so [{tu}, {den}]"
            )
        thang_dinh = trong_cua_so.idxmax()
        return Dinh(thang=thang_dinh, muc_tang=float(trong_cua_so.loc[thang_dinh]))

    def __len__(self) -> int:
        return len(self._gia_tri)

    def __repr__(self) -> str:
        return (
            f"ChuoiChiSo(ma_nhom={self._ma_nhom!r}, ten_nhom={self._ten_nhom!r}, "
            f"tu={self._gia_tri.index[0]}, den={self._gia_tri.index[-1]}, so_thang={len(self)})"
        )


class HaNhietTheoNguong(TieuChiHaNhiet):
    """Tieu chi ha nhiet chinh: muc tang duoi `nguong` (%) trong `so_thang_lien_tiep` thang.

    Tham so:
        nguong: nguong phan tram muc tang cung ky (vi du 3.0).
        so_thang_lien_tiep: so thang lien tiep duoi nguong (vi du 3).
    """

    def __init__(self, nguong: float, so_thang_lien_tiep: int) -> None:
        if so_thang_lien_tiep < 1:
            raise LoiCauHinhError(f"so_thang_lien_tiep phai >= 1, nhan {so_thang_lien_tiep}")
        self._nguong = float(nguong)
        self._so_thang_lien_tiep = int(so_thang_lien_tiep)

    @property
    def nguong(self) -> float:
        """Nguong ha nhiet (phan tram)."""
        return self._nguong

    @property
    def so_thang_lien_tiep(self) -> int:
        """So thang lien tiep dat dieu kien."""
        return self._so_thang_lien_tiep

    @property
    def ten(self) -> str:
        """Ten ngan gon cua tieu chi."""
        return f"< {self._nguong:g}% ({self._so_thang_lien_tiep} thang)"

    def vuot_nguong(self, dinh: Dinh) -> bool:
        """Chi xep hang nhom co muc tang dinh tu `nguong` tro len."""
        return dinh.muc_tang >= self._nguong

    def thang_ha_nhiet(self, chuoi: ChuoiChiSo, dinh: Dinh) -> pd.Period | None:
        """Tim thang dau tien cua chuoi thang lien tiep duoi `nguong` sau `dinh`."""
        if not self.vuot_nguong(dinh):
            return None
        muc_tang = chuoi.muc_tang_cung_ky
        sau_dinh = muc_tang.loc[muc_tang.index > dinh.thang]
        dat_dieu_kien = sau_dinh.notna() & (sau_dinh < self._nguong)
        return self._tim_chuoi_lien_tiep(dat_dieu_kien, self._so_thang_lien_tiep)

    def co_tang_lai(
        self,
        chuoi: ChuoiChiSo,
        dinh: Dinh,
        thang_ha_nhiet: pd.Period | None,
    ) -> pd.Period | None:
        """Tim thang dau tien muc tang >= `nguong` sau chuoi ha nhiet dau tien."""
        if thang_ha_nhiet is None:
            return None
        thang_ket_thuc = thang_ha_nhiet + (self._so_thang_lien_tiep - 1)
        muc_tang = chuoi.muc_tang_cung_ky
        sau_ha_nhiet = muc_tang.loc[muc_tang.index > thang_ket_thuc]
        tang_lai = sau_ha_nhiet.loc[
            sau_ha_nhiet.notna() & (sau_ha_nhiet >= self._nguong)
        ]
        if tang_lai.empty:
            return None
        return tang_lai.index[0]

    def __repr__(self) -> str:
        return (
            f"HaNhietTheoNguong(nguong={self._nguong}, "
            f"so_thang_lien_tiep={self._so_thang_lien_tiep})"
        )


class HaNhietTheoTyLeDinh(TieuChiHaNhiet):
    """Tieu chi do nhay: muc tang con <= `ty_le_dinh` * dinh trong `so_thang_lien_tiep` thang.

    Tham so:
        ty_le_dinh: ty le so voi muc tang dinh trong khoang (0, 1), vi du 0.5.
        so_thang_lien_tiep: so thang lien tiep dat dieu kien (vi du 3).
    """

    def __init__(self, ty_le_dinh: float, so_thang_lien_tiep: int) -> None:
        if not (0.0 < ty_le_dinh < 1.0):
            raise LoiCauHinhError(
                f"ty_le_dinh phai nam trong (0, 1), nhan {ty_le_dinh}"
            )
        if so_thang_lien_tiep < 1:
            raise LoiCauHinhError(
                f"so_thang_lien_tiep phai >= 1, nhan {so_thang_lien_tiep}"
            )
        self._ty_le_dinh = float(ty_le_dinh)
        self._so_thang_lien_tiep = int(so_thang_lien_tiep)

    @property
    def ty_le_dinh(self) -> float:
        """Ty le so voi muc tang dinh."""
        return self._ty_le_dinh

    @property
    def so_thang_lien_tiep(self) -> int:
        """So thang lien tiep dat dieu kien."""
        return self._so_thang_lien_tiep

    @property
    def ten(self) -> str:
        """Ten ngan gon cua tieu chi."""
        return f"<= {self._ty_le_dinh * 100:g}% dinh ({self._so_thang_lien_tiep} thang)"

    def vuot_nguong(self, dinh: Dinh) -> bool:
        """Ap dung cho moi nhom co muc tang dinh duong."""
        return dinh.muc_tang > 0.0

    def thang_ha_nhiet(self, chuoi: ChuoiChiSo, dinh: Dinh) -> pd.Period | None:
        """Tim thang dau tien cua chuoi thang lien tiep <= `ty_le_dinh * dinh.muc_tang`."""
        if not self.vuot_nguong(dinh):
            return None
        muc_muc_tieu = dinh.muc_tang * self._ty_le_dinh
        muc_tang = chuoi.muc_tang_cung_ky
        sau_dinh = muc_tang.loc[muc_tang.index > dinh.thang]
        dat_dieu_kien = sau_dinh.notna() & (sau_dinh <= muc_muc_tieu)
        return self._tim_chuoi_lien_tiep(dat_dieu_kien, self._so_thang_lien_tiep)

    def co_tang_lai(
        self,
        chuoi: ChuoiChiSo,
        dinh: Dinh,
        thang_ha_nhiet: pd.Period | None,
    ) -> pd.Period | None:
        """Tim thang dau tien muc tang vuot lai tren `ty_le_dinh * dinh.muc_tang`."""
        if thang_ha_nhiet is None:
            return None
        muc_muc_tieu = dinh.muc_tang * self._ty_le_dinh
        thang_ket_thuc = thang_ha_nhiet + (self._so_thang_lien_tiep - 1)
        muc_tang = chuoi.muc_tang_cung_ky
        sau_ha_nhiet = muc_tang.loc[muc_tang.index > thang_ket_thuc]
        tang_lai = sau_ha_nhiet.loc[
            sau_ha_nhiet.notna() & (sau_ha_nhiet > muc_muc_tieu)
        ]
        if tang_lai.empty:
            return None
        return tang_lai.index[0]

    def __repr__(self) -> str:
        return (
            f"HaNhietTheoTyLeDinh(ty_le_dinh={self._ty_le_dinh}, "
            f"so_thang_lien_tiep={self._so_thang_lien_tiep})"
        )


class BoPhanTichHaNhiet:
    """Loc pham vi phan tich, tinh muc tang cung ky, xep hang va do nhay ha nhiet.

    Tham so:
        bang_sach: DataFrame dau ra tu khau lam sach (14 cot).
        cau_hinh: Doi tuong CauHinh doc tu cau_hinh.yaml.
        tieu_chi: Tieu chi ha nhiet chinh; neu None thi tao HaNhietTheoNguong tu cau hinh.

    Ngoai le:
        BangRongError: Khi bang dau vao rong hoac khong con dong nao sau khi loc pham vi.
        ThieuCotError: Khi bang dau vao thieu cot bat buoc.
        CotToanThieuError: Khi cot `ngay` hoac `gia_tri` toan gia tri thieu.
    """

    COT_BAT_BUOC = (
        "area_code",
        "seasonal",
        "periodicity_code",
        "display_level",
        "item_code",
        "item_name",
        "ngay",
        "gia_tri",
    )

    def __init__(
        self,
        bang_sach: pd.DataFrame,
        cau_hinh: CauHinh,
        tieu_chi: TieuChiHaNhiet | None = None,
    ) -> None:
        self._cau_hinh = cau_hinh
        tham_so = cau_hinh["phan_tich"]
        self._tham_so = tham_so

        self._kiem_tra_dau_vao(bang_sach)
        self._bang_sach = bang_sach
        df_nhom = self._loc_pham_vi(bang_sach)

        so_thang_cung_ky = int(tham_so["so_thang_cung_ky"])
        cac_ma = sorted(df_nhom[ChuoiChiSo.COT_MA].unique())
        self._cac_chuoi: dict[str, ChuoiChiSo] = {
            ma: ChuoiChiSo.tu_bang(df_nhom, ma, so_thang_cung_ky=so_thang_cung_ky)
            for ma in cac_ma
        }

        if tieu_chi is None:
            self._tieu_chi: TieuChiHaNhiet = HaNhietTheoNguong(
                nguong=float(tham_so["nguong_ha_nhiet"]),
                so_thang_lien_tiep=int(tham_so["so_thang_lien_tiep"]),
            )
        else:
            self._tieu_chi = tieu_chi

        logger.info(
            "Hoan tat dung chuoi phan tich: vao=%d dong, pham_vi=%d dong, "
            "nhom_phan_tich=%d dong (%d nhom)",
            len(bang_sach),
            self._so_dong_sau_loc_pham_vi,
            self._so_dong_nhom_phan_tich,
            len(self._cac_chuoi),
        )

    def _kiem_tra_dau_vao(self, bang_sach: pd.DataFrame) -> None:
        if bang_sach.empty:
            raise BangRongError("Bang du lieu dau vao cho khau phan tich dang rong")
        cot_loc = tuple(self._tham_so["loc"].keys())
        cot_can = list(dict.fromkeys([*self.COT_BAT_BUOC, *cot_loc]))
        thieu = [c for c in cot_can if c not in bang_sach.columns]
        if thieu:
            raise ThieuCotError(f"Bang dau vao khau phan tich thieu cot bat buoc: {thieu}")
        for cot in (ChuoiChiSo.COT_NGAY, ChuoiChiSo.COT_GIA_TRI):
            if bang_sach[cot].isna().all():
                raise CotToanThieuError(f"Cot '{cot}' toan gia tri thieu")

    def _loc_pham_vi(self, bang_sach: pd.DataFrame) -> pd.DataFrame:
        loc: dict[str, Any] = self._tham_so["loc"]
        ma_loai_tru = {str(ma).strip() for ma in self._tham_so["ma_loai_tru"]}

        dieu_kien_chung = pd.Series(True, index=bang_sach.index)
        for cot, gia_tri in loc.items():
            if cot == "display_level":
                continue
            dieu_kien_chung &= bang_sach[cot].astype(str).str.strip() == str(gia_tri)

        df_pham_vi = bang_sach.loc[dieu_kien_chung]
        self._so_dong_sau_loc_pham_vi = len(df_pham_vi)

        if "display_level" in loc:
            cap_chon = str(loc["display_level"])
            df_cap = df_pham_vi.loc[
                df_pham_vi["display_level"].astype(str).str.strip() == cap_chon
            ]
        else:
            df_cap = df_pham_vi

        ma_sach = df_cap[ChuoiChiSo.COT_MA].astype(str).str.strip()
        df_nhom = df_cap.loc[~ma_sach.isin(ma_loai_tru)].copy()
        df_nhom[ChuoiChiSo.COT_MA] = df_nhom[ChuoiChiSo.COT_MA].astype(str).str.strip()
        df_nhom[ChuoiChiSo.COT_TEN] = df_nhom[ChuoiChiSo.COT_TEN].astype(str).str.strip()
        self._so_dong_nhom_phan_tich = len(df_nhom)

        if df_nhom.empty:
            raise BangRongError("Khong con dong nao sau khi loc pham vi phan tich")
        for cot in (ChuoiChiSo.COT_NGAY, ChuoiChiSo.COT_GIA_TRI):
            if df_nhom[cot].isna().all():
                raise CotToanThieuError(
                    f"Cot '{cot}' toan gia tri thieu sau khi loc pham vi phan tich"
                )
        return df_nhom

    @property
    def cau_hinh(self) -> CauHinh:
        """Cau hinh du an dang dung."""
        return self._cau_hinh

    @property
    def tieu_chi(self) -> TieuChiHaNhiet:
        """Tieu chi ha nhiet chinh dang dung."""
        return self._tieu_chi

    @property
    def cac_chuoi(self) -> dict[str, ChuoiChiSo]:
        """Ban sao tu dien {item_code: ChuoiChiSo} cua cac nhom hang phan tich."""
        return dict(self._cac_chuoi)

    @property
    def so_dong_sau_loc_pham_vi(self) -> int:
        """So dong con lai sau khi loc vung, mua vu va ky (truoc khi loc cap 0)."""
        return self._so_dong_sau_loc_pham_vi

    @property
    def so_dong_nhom_phan_tich(self) -> int:
        """So dong con lai cua cac nhom hang cap 0 da loai tru ma tong hop."""
        return self._so_dong_nhom_phan_tich

    @property
    def thang_cuoi_du_lieu(self) -> pd.Period:
        """Thang muon nhat co du lieu muc tang trong cac nhom dang phan tich."""
        return max(chuoi.thang_cuoi for chuoi in self._cac_chuoi.values())

    def _dinh_tung_nhom(self) -> dict[str, Dinh]:
        cua_so = self._tham_so["cua_so_dinh"]
        tu = str(cua_so["tu"])
        den = str(cua_so["den"])
        return {ma: chuoi.dinh(tu, den) for ma, chuoi in self._cac_chuoi.items()}

    def bang_xep_hang(self, tieu_chi: TieuChiHaNhiet | None = None) -> pd.DataFrame:
        """Tao bang b1_xep_hang_nhom: dinh, so thang ha nhiet, trang thai, tang lai.

        Tham so:
            tieu_chi: Tieu chi dung de xep hang; neu None thi dung tieu chi chinh.

        Tra ve:
            DataFrame gom mot dong cho moi nhom hang, xep: da ha nhiet tang dan theo
            so thang (dong hang xep theo item_code), sau do chua ha nhiet (xep theo
            item_code), cuoi cung khong xep hang (xep theo item_code).
        """
        tc = self._tieu_chi if tieu_chi is None else tieu_chi
        cac_dinh = self._dinh_tung_nhom()
        cac_dong: list[dict[str, Any]] = []

        for ma, chuoi in self._cac_chuoi.items():
            dinh = cac_dinh[ma]
            if not tc.vuot_nguong(dinh):
                cac_dong.append(
                    {
                        "item_code": ma,
                        "item_name": chuoi.ten_nhom,
                        "thang_dinh": str(dinh.thang),
                        "muc_tang_dinh": dinh.muc_tang,
                        "trang_thai": TRANG_THAI_KHONG_XEP_HANG,
                        "thang_ha_nhiet": None,
                        "so_thang_ha_nhiet": pd.NA,
                        "so_thang_toi_thieu": pd.NA,
                        "co_tang_lai": False,
                        "thang_tang_lai_dau": None,
                        "ghi_chu": "khong xep hang",
                        "_nhom_sap_xep": 2,
                        "_khoa_thang": 0,
                    }
                )
                continue

            thang_hn = tc.thang_ha_nhiet(chuoi, dinh)
            if thang_hn is not None:
                so_thang = int((thang_hn - dinh.thang).n)
                thang_tl = tc.co_tang_lai(chuoi, dinh, thang_hn)
                cac_dong.append(
                    {
                        "item_code": ma,
                        "item_name": chuoi.ten_nhom,
                        "thang_dinh": str(dinh.thang),
                        "muc_tang_dinh": dinh.muc_tang,
                        "trang_thai": TRANG_THAI_DA_HA_NHIET,
                        "thang_ha_nhiet": str(thang_hn),
                        "so_thang_ha_nhiet": so_thang,
                        "so_thang_toi_thieu": so_thang,
                        "co_tang_lai": thang_tl is not None,
                        "thang_tang_lai_dau": str(thang_tl) if thang_tl is not None else None,
                        "ghi_chu": f"{so_thang} thang",
                        "_nhom_sap_xep": 0,
                        "_khoa_thang": so_thang,
                    }
                )
            else:
                so_thang_toi_thieu = int((chuoi.thang_cuoi - dinh.thang).n)
                cac_dong.append(
                    {
                        "item_code": ma,
                        "item_name": chuoi.ten_nhom,
                        "thang_dinh": str(dinh.thang),
                        "muc_tang_dinh": dinh.muc_tang,
                        "trang_thai": TRANG_THAI_CHUA_HA_NHIET,
                        "thang_ha_nhiet": None,
                        "so_thang_ha_nhiet": pd.NA,
                        "so_thang_toi_thieu": so_thang_toi_thieu,
                        "co_tang_lai": False,
                        "thang_tang_lai_dau": None,
                        "ghi_chu": f"chua, >= {so_thang_toi_thieu} thang",
                        "_nhom_sap_xep": 1,
                        "_khoa_thang": 0,
                    }
                )

        bang = pd.DataFrame(cac_dong)
        bang = (
            bang.sort_values(
                by=["_nhom_sap_xep", "_khoa_thang", "item_code"],
                ascending=[True, True, True],
            )
            .drop(columns=["_nhom_sap_xep", "_khoa_thang"])
            .reset_index(drop=True)
        )
        bang["so_thang_ha_nhiet"] = bang["so_thang_ha_nhiet"].astype("Int64")
        bang["so_thang_toi_thieu"] = bang["so_thang_toi_thieu"].astype("Int64")
        return bang

    def bang_muc_tang_theo_thang(self) -> pd.DataFrame:
        """Tao bang b2_muc_tang_theo_thang: chi so gia va muc tang cung ky theo nhom x thang.

        Tra ve:
            DataFrame gom cac cot: item_code, item_name, thang, gia_tri, muc_tang_cung_ky.
            Giu du luoi thang cua tung nhom (thang thieu co gia_tri va muc_tang_cung_ky la NaN).
        """
        cac_bang: list[pd.DataFrame] = []
        for ma, chuoi in self._cac_chuoi.items():
            gia_tri = chuoi.gia_tri
            muc_tang = chuoi.muc_tang_cung_ky
            cac_bang.append(
                pd.DataFrame(
                    {
                        "item_code": ma,
                        "item_name": chuoi.ten_nhom,
                        "thang": gia_tri.index.astype(str),
                        "gia_tri": gia_tri.to_numpy(),
                        "muc_tang_cung_ky": muc_tang.to_numpy(),
                    }
                )
            )
        return pd.concat(cac_bang, ignore_index=True)

    def _tom_tat_tu_bang_xep_hang(self, bang_b1: pd.DataFrame) -> dict[str, Any]:
        noi = str(self._tham_so["noi_dong_hang"])
        xep_hang = bang_b1.loc[bang_b1["trang_thai"] != TRANG_THAI_KHONG_XEP_HANG]
        if xep_hang.empty:
            raise KhongNhomNaoVuotNguongError(
                "Khong co nhom hang nao vuot nguong ha nhiet de xep hang"
            )

        da_ha_nhiet = bang_b1.loc[bang_b1["trang_thai"] == TRANG_THAI_DA_HA_NHIET]
        chua_ha_nhiet = bang_b1.loc[bang_b1["trang_thai"] == TRANG_THAI_CHUA_HA_NHIET]

        if da_ha_nhiet.empty:
            nhom_nhanh_nhat: str | None = None
            so_thang_nhanh_nhat: int | None = None
            nhom_cham_nhat_da_hn: str | None = None
            so_thang_cham_nhat_da_hn: int | None = None
        else:
            thang_min = int(da_ha_nhiet["so_thang_ha_nhiet"].min())
            nhanh = da_ha_nhiet.loc[
                da_ha_nhiet["so_thang_ha_nhiet"] == thang_min
            ].sort_values("item_code")
            nhom_nhanh_nhat = noi.join(nhanh["item_name"].tolist())
            so_thang_nhanh_nhat = thang_min

            thang_max = int(da_ha_nhiet["so_thang_ha_nhiet"].max())
            cham_da_hn = da_ha_nhiet.loc[
                da_ha_nhiet["so_thang_ha_nhiet"] == thang_max
            ].sort_values("item_code")
            nhom_cham_nhat_da_hn = noi.join(cham_da_hn["item_name"].tolist())
            so_thang_cham_nhat_da_hn = thang_max

        if not chua_ha_nhiet.empty:
            chua_xep = chua_ha_nhiet.sort_values("item_code")
            nhom_cham_nhat = noi.join(chua_xep["item_name"].tolist())
            so_thang_toi_thieu_cham_nhat = int(chua_xep["so_thang_toi_thieu"].min())
        else:
            nhom_cham_nhat = str(nhom_cham_nhat_da_hn)
            so_thang_toi_thieu_cham_nhat = int(so_thang_cham_nhat_da_hn)  # type: ignore[arg-type]

        return {
            "nhom_nhanh_nhat": nhom_nhanh_nhat,
            "so_thang_nhanh_nhat": so_thang_nhanh_nhat,
            "nhom_cham_nhat": nhom_cham_nhat,
            "so_thang_toi_thieu_cham_nhat": so_thang_toi_thieu_cham_nhat,
            "nhom_cham_nhat_da_ha_nhiet": nhom_cham_nhat_da_hn,
            "so_thang_cham_nhat_da_ha_nhiet": so_thang_cham_nhat_da_hn,
            "so_nhom_xep_hang": int(len(xep_hang)),
            "so_nhom_chua_ha_nhiet": int(len(chua_ha_nhiet)),
            "so_nhom_tang_lai": int(da_ha_nhiet["co_tang_lai"].sum()),
            "thang_cuoi_du_lieu": str(self.thang_cuoi_du_lieu),
        }

    def tra_loi_cau_hoi(self, tieu_chi: TieuChiHaNhiet | None = None) -> dict[str, Any]:
        """Rut ra 10 con so ket luan cho muc `ket_qua` trong ket_qua/tom_tat.json.

        Tham so:
            tieu_chi: Tieu chi ap dung; neu None thi dung tieu chi chinh.

        Tra ve:
            Tu dien gom 10 khoa tra loi cau hoi phan tich.

        Ngoai le:
            KhongNhomNaoVuotNguongError: Khi khong co nhom nao vuot nguong de xep hang.
        """
        bang_b1 = self.bang_xep_hang(tieu_chi)
        return self._tom_tat_tu_bang_xep_hang(bang_b1)

    def bang_do_nhay(self) -> pd.DataFrame:
        """Tao bang b3_do_nhay: doi tung yeu to mot (nguong, so thang) va them ty_le_dinh.

        Tra ve:
            DataFrame moi dong la mot kich ban do nhay, gom thong tin kich ban,
            tom tat nhom nhanh nhat / cham nhat, va ket qua chi tiet cua tung ma nhom.
        """
        nguong_chinh = float(self._tham_so["nguong_ha_nhiet"])
        so_thang_chinh = int(self._tham_so["so_thang_lien_tiep"])
        ty_le_dinh = float(self._tham_so["ty_le_dinh"])
        do_nhay = self._tham_so["do_nhay"]

        cac_kich_ban: list[tuple[str, float, TieuChiHaNhiet, bool]] = []
        for nguong in do_nhay["nguong_ha_nhiet"]:
            nguong_f = float(nguong)
            cac_kich_ban.append(
                (
                    "nguong",
                    nguong_f,
                    HaNhietTheoNguong(nguong_f, so_thang_chinh),
                    nguong_f == nguong_chinh,
                )
            )
        for so_thang in do_nhay["so_thang_lien_tiep"]:
            so_thang_i = int(so_thang)
            if so_thang_i == so_thang_chinh:
                continue
            cac_kich_ban.append(
                ("nguong", nguong_chinh, HaNhietTheoNguong(nguong_chinh, so_thang_i), False)
            )
        cac_kich_ban.append(
            ("ty_le_dinh", ty_le_dinh, HaNhietTheoTyLeDinh(ty_le_dinh, so_thang_chinh), False)
        )

        cac_dong: list[dict[str, Any]] = []
        for loai, gia_tri_tham_so, tieu_chi, la_chinh in cac_kich_ban:
            bang_b1 = self.bang_xep_hang(tieu_chi)
            try:
                tom_tat = self._tom_tat_tu_bang_xep_hang(bang_b1)
            except KhongNhomNaoVuotNguongError:
                tom_tat = {
                    "nhom_nhanh_nhat": None,
                    "so_thang_nhanh_nhat": None,
                    "nhom_cham_nhat": None,
                    "so_thang_toi_thieu_cham_nhat": None,
                    "so_nhom_xep_hang": 0,
                    "so_nhom_chua_ha_nhiet": 0,
                }

            dong: dict[str, Any] = {
                "kich_ban": tieu_chi.ten,
                "loai_tieu_chi": loai,
                "tham_so": gia_tri_tham_so,
                "so_thang_lien_tiep": tieu_chi.so_thang_lien_tiep,
                "la_kich_ban_chinh": la_chinh,
                "nhom_nhanh_nhat": tom_tat["nhom_nhanh_nhat"],
                "so_thang_nhanh_nhat": tom_tat["so_thang_nhanh_nhat"],
                "nhom_cham_nhat": tom_tat["nhom_cham_nhat"],
                "so_thang_toi_thieu_cham_nhat": tom_tat["so_thang_toi_thieu_cham_nhat"],
                "so_nhom_xep_hang": tom_tat["so_nhom_xep_hang"],
                "so_nhom_chua_ha_nhiet": tom_tat["so_nhom_chua_ha_nhiet"],
            }
            for _, row in bang_b1.sort_values("item_code").iterrows():
                ma = str(row["item_code"])
                if row["trang_thai"] == TRANG_THAI_DA_HA_NHIET:
                    dong[ma] = str(int(row["so_thang_ha_nhiet"]))
                else:
                    dong[ma] = str(row["ghi_chu"])
            cac_dong.append(dong)

        bang = pd.DataFrame(cac_dong)
        bang["so_thang_nhanh_nhat"] = bang["so_thang_nhanh_nhat"].astype("Int64")
        bang["so_thang_toi_thieu_cham_nhat"] = bang["so_thang_toi_thieu_cham_nhat"].astype(
            "Int64"
        )
        return bang

    def tong_hop(self, theo: list[str]) -> pd.DataFrame:
        """Tong hop so lieu theo danh sach cot `theo`.

        Tham so:
            theo: Danh sach ten cot dung de nhom (vi du ["item_code"]).

        Tra ve:
            DataFrame moi dong la mot nhom. Neu `theo` chi gom `item_code`
            va/hoac `item_name` thi tra bang xep hang ha nhiet (b1); nguoc lai
            tinh thong ke mo ta cot `gia_tri` theo cac cot `theo`.

        Ngoai le:
            ThieuCotError: Khi `theo` rong hoac chua ten cot khong co trong bang.
        """
        if not theo:
            raise ThieuCotError("Danh sach cot nhom `theo` khong duoc rong")
        thieu = [c for c in theo if c not in self._bang_sach.columns]
        if thieu:
            raise ThieuCotError(f"Cot trong `theo` khong co trong bang: {thieu}")

        if set(theo).issubset({ChuoiChiSo.COT_MA, ChuoiChiSo.COT_TEN}):
            return self.bang_xep_hang()

        nhom = self._bang_sach.groupby(theo, dropna=False)[ChuoiChiSo.COT_GIA_TRI]
        bang = pd.DataFrame(
            {
                "so_quan_sat": nhom.count(),
                "so_thieu": nhom.apply(lambda s: int(s.isna().sum())),
                "trung_binh": nhom.mean(),
                "trung_vi": nhom.median(),
                "nho_nhat": nhom.min(),
                "lon_nhat": nhom.max(),
                "do_lech_chuan": nhom.std(),
            }
        ).reset_index()
        return bang.sort_values(by=theo).reset_index(drop=True)

    def tat_ca_bang(self) -> dict[str, pd.DataFrame]:
        """Sinh tron bo 3 bang phan tich: b1 (xep hang), b2 (theo thang), b3 (do nhay)."""
        return {
            "b1": self.bang_xep_hang(),
            "b2": self.bang_muc_tang_theo_thang(),
            "b3": self.bang_do_nhay(),
        }

    def __len__(self) -> int:
        return len(self._cac_chuoi)

    def __repr__(self) -> str:
        return f"BoPhanTichHaNhiet(so_nhom={len(self)}, tieu_chi={self._tieu_chi!r})"


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu phan tich theo cac cot duoc chi dinh.

    Tham so:
        df: Bang du lieu 14 cot da lam sach.
        theo: Danh sach ten cot dung de nhom (vi du ["item_code"]).

    Tra ve:
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta / xep hang.

    Ngoai le:
        BangRongError: Khi bang dau vao rong hoac khong con dong sau loc pham vi.
        ThieuCotError: Khi `df` thieu cot bat buoc hoac cot trong `theo` khong co trong `df`.
        CotToanThieuError: Khi cot `ngay` hoac `gia_tri` toan gia tri thieu.
    """
    bo_phan_tich = BoPhanTichHaNhiet(df, CauHinh.tu_tep())
    return bo_phan_tich.tong_hop(theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Rut ra cac con so ket luan tra loi cau hoi phan tich cho `ket_qua` trong tom_tat.json.

    Tham so:
        df: Bang du lieu 14 cot da lam sach.

    Tra ve:
        Tu dien 10 khoa tra loi cau hoi phan tich.

    Ngoai le:
        BangRongError: Khi bang dau vao rong hoac khong con dong sau loc pham vi.
        ThieuCotError: Khi bang thieu cot bat buoc.
        CotToanThieuError: Khi cot `ngay` hoac `gia_tri` toan gia tri thieu.
        KhongNhomNaoVuotNguongError: Khi khong co nhom hang nao vuot nguong xep hang.
    """
    bo_phan_tich = BoPhanTichHaNhiet(df, CauHinh.tu_tep())
    return bo_phan_tich.tra_loi_cau_hoi()
