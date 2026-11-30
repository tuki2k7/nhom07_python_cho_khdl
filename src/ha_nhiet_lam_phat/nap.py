"""Mo-dun nap va ghep bon bang du lieu BLS."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    BangRongError,
    KhoaTrungError,
    LoiGhepBangError,
    NguonDuLieu,
    ThieuCotError,
    ThieuTepError,
)

logger = logging.getLogger(__name__)


class BangBlsChinh(NguonDuLieu):
    """Doc bang so lieu chinh BLS (cu.data.0.Current) theo khoi o dang chuoi.

    Tham so:
        duong_dan: Duong dan toi tep so lieu chinh.
        cot_giu: Danh sach cot can giu lai tu tep chinh.
        kich_thuoc_khoi: So dong moi khoi khi doc tep lon (None de doc mot lan).
    """

    def __init__(
        self,
        duong_dan: str | Path,
        cot_giu: list[str],
        kich_thuoc_khoi: int | None = None,
    ) -> None:
        self._duong_dan = Path(duong_dan)
        self._cot_giu = list(cot_giu)
        self._kich_thuoc_khoi = kich_thuoc_khoi
        self._so_dong: int = 0

    @property
    def duong_dan(self) -> Path:
        """Tra ve duong dan tep nguon."""
        return self._duong_dan

    def __repr__(self) -> str:
        return (
            f"BangBlsChinh(tep='{self._duong_dan.name}', "
            f"khoi={self._kich_thuoc_khoi})"
        )

    def __len__(self) -> int:
        return self._so_dong

    def doc(self) -> pd.DataFrame:
        """Doc tep so lieu chinh o dang chuoi, giu nguyen khoang trang du lieu.

        Tra ve:
            DataFrame gom cac cot trong `cot_giu` (kieu chuoi).

        Ngoai le:
            ThieuTepError: Khi tep khong ton tai.
            BangRongError: Khi tep khong co dong du lieu nao.
            ThieuCotError: Khi tep thieu cot trong `cot_giu`.
        """
        if not self._duong_dan.is_file():
            raise ThieuTepError(f"Khong tim thay tep: {self._duong_dan}")

        if self._kich_thuoc_khoi and self._kich_thuoc_khoi > 0:
            cac_khoi: list[pd.DataFrame] = []
            trinh_doc = pd.read_csv(
                self._duong_dan,
                sep="\t",
                dtype=str,
                chunksize=self._kich_thuoc_khoi,
            )
            for khoi in trinh_doc:
                khoi.columns = khoi.columns.str.strip()
                thieu = [c for c in self._cot_giu if c not in khoi.columns]
                if thieu:
                    raise ThieuCotError(
                        f"Tep {self._duong_dan.name} thieu cot bat buoc: {thieu}"
                    )
                cac_khoi.append(khoi[self._cot_giu])

            if not cac_khoi:
                raise BangRongError(
                    f"Bang so lieu chinh rong: {self._duong_dan.name}"
                )
            df = pd.concat(cac_khoi, ignore_index=True)
            if not cac_khoi:
                raise BangRongError(
                    f"Bang so lieu chinh rong: {self._duong_dan.name}"
                )
            df = pd.concat(cac_khoi, ignore_index=True)
            if df.empty:
                raise BangRongError(
                    f"Bang so lieu chinh rong: {self._duong_dan.name}"
                )
        else:
            df = pd.read_csv(self._duong_dan, sep="\t", dtype=str)
            df.columns = df.columns.str.strip()
            if df.empty:
                raise BangRongError(
                    f"Bang so lieu chinh rong: {self._duong_dan.name}"
                )
            thieu = [c for c in self._cot_giu if c not in df.columns]
            if thieu:
                raise ThieuCotError(
                    f"Tep {self._duong_dan.name} thieu cot bat buoc: {thieu}"
                )
            df = df[self._cot_giu].copy()

        self._so_dong = len(df)
        logger.info("Da doc %s: %d dong", self._duong_dan.name, self._so_dong)
        return df


class BangBlsTraCuu(NguonDuLieu):
    """Doc bang tra cuu BLS (series, item, area) va kiem tra khoa duy nhat.

    Tham so:
        duong_dan: Duong dan toi tep tra cuu.
        khoa_ghep: Ten cot khoa dung de ghep voi bang chinh.
        cot_giu: Danh sach cot can giu lai tu bang tra cuu.
    """

    def __init__(
        self,
        duong_dan: str | Path,
        khoa_ghep: str,
        cot_giu: list[str],
    ) -> None:
        self._duong_dan = Path(duong_dan)
        self._khoa_ghep = khoa_ghep
        self._cot_giu = list(cot_giu)
        self._so_dong: int = 0

    @property
    def khoa_ghep(self) -> str:
        """Tra ve ten cot khoa dung de ghep bang."""
        return self._khoa_ghep

    def __repr__(self) -> str:
        return (
            f"BangBlsTraCuu(tep='{self._duong_dan.name}', "
            f"khoa='{self._khoa_ghep}')"
        )

    def __len__(self) -> int:
        return self._so_dong

    def doc(self) -> pd.DataFrame:
        """Doc bang tra cuu, chi giu cac cot chon va kiem tra trung khoa.

        Tra ve:
            DataFrame tra cuu chi gom cac cot trong `cot_giu` (kieu chuoi).

        Ngoai le:
            ThieuTepError: Khi tep khong ton tai.
            BangRongError: Khi tep khong co dong du lieu nao.
            ThieuCotError: Khi thieu khoa ghep hoac cot can giu.
            KhoaTrungError: Khi cot khoa co gia tri bi trung lap.
        """
        if not self._duong_dan.is_file():
            raise ThieuTepError(f"Khong tim thay tep: {self._duong_dan}")

        df = pd.read_csv(self._duong_dan, sep="\t", dtype=str)
        df.columns = df.columns.str.strip()

        if df.empty:
            raise BangRongError(f"Bang tra cuu rong: {self._duong_dan.name}")

        cot_can = list(dict.fromkeys([self._khoa_ghep, *self._cot_giu]))
        thieu = [c for c in cot_can if c not in df.columns]
        if thieu:
            raise ThieuCotError(
                f"Tep {self._duong_dan.name} thieu cot bat buoc: {thieu}"
            )

        khoa_sach = df[self._khoa_ghep].astype(str).str.strip()
        if khoa_sach.duplicated().any():
            raise KhoaTrungError(
                f"Bang {self._duong_dan.name} co khoa '{self._khoa_ghep}' bi trung"
            )

        df = df[cot_can].copy()
        self._so_dong = len(df)
        logger.info("Da doc %s: %d dong", self._duong_dan.name, self._so_dong)
        return df


class BoGhepBang:
    """Dieu phoi doc va ghep bang chinh voi cac bang tra cuu bang khoa tam.

    Tham so:
        bang_chinh: Doi tuong BangBlsChinh chua so lieu chinh.
        cac_bang_tra_cuu: Danh sach cac doi tuong BangBlsTraCuu theo thu tu ghep.
        cot_dau_ra: Thu tu 16 cot bat buoc cua bang sau khi ghep.
        cach_ghep: Kieu ghep bang trong pandas (mac dinh 'left').
    """

    def __init__(
        self,
        bang_chinh: BangBlsChinh,
        cac_bang_tra_cuu: list[BangBlsTraCuu],
        cot_dau_ra: list[str],
        cach_ghep: str = "left",
    ) -> None:
        self._bang_chinh = bang_chinh
        self._cac_bang_tra_cuu = list(cac_bang_tra_cuu)
        self._cot_dau_ra = list(cot_dau_ra)
        self._cach_ghep = cach_ghep

    def __repr__(self) -> str:
        return (
            f"BoGhepBang(chinh={self._bang_chinh!r}, "
            f"so_bang_tra_cuu={len(self._cac_bang_tra_cuu)})"
        )

    def _ghep_mot_bang(
        self,
        trai: pd.DataFrame,
        phai: pd.DataFrame,
        khoa: str,
    ) -> pd.DataFrame:
        """Ghep mot bang tra cuu bang khoa tam da cat khoang trang."""
        cot_tam = "__khoa_tam__"
        if khoa not in trai.columns:
            raise ThieuCotError(f"Bang dang ghep thieu cot khoa '{khoa}'")

        bang_trai = trai.copy()
        bang_trai[cot_tam] = bang_trai[khoa].astype(str).str.strip()

        bang_phai = phai.copy()
        bang_phai[cot_tam] = bang_phai[khoa].astype(str).str.strip()
        bang_phai = bang_phai.drop(columns=[khoa])

        ket_qua = bang_trai.merge(bang_phai, on=cot_tam, how=self._cach_ghep)
        ket_qua = ket_qua.drop(columns=[cot_tam])

        if len(ket_qua) != len(trai):
            raise LoiGhepBangError(
                f"Ghep theo '{khoa}' lam doi so dong: {len(trai)} -> {len(ket_qua)}"
            )
        return ket_qua

    def ghep(self) -> pd.DataFrame:
        """Doc toan bo nguon va ghep thanh bang 16 cot, giu nguyen so dong.

        Tra ve:
            DataFrame sau khi ghep 4 bang, tat ca cac cot o kieu chuoi.

        Ngoai le:
            LoiGhepBangError: Khi so dong thay doi sau phep ghep.
            ThieuCotError: Khi bang ket qua thieu cot nao trong danh sach dau ra.
        """
        logger.info("Bat dau nap va ghep du lieu BLS")
        ket_qua = self._bang_chinh.doc()
        so_dong_vao = len(ket_qua)

        for bang_tra in self._cac_bang_tra_cuu:
            df_tra = bang_tra.doc()
            ket_qua = self._ghep_mot_bang(ket_qua, df_tra, bang_tra.khoa_ghep)

        thieu = [c for c in self._cot_dau_ra if c not in ket_qua.columns]
        if thieu:
            raise ThieuCotError(f"Bang sau ghep thieu cot dau ra: {thieu}")

        ket_qua = ket_qua[self._cot_dau_ra]
        logger.info(
            "Hoan tat nap: vao=%d dong, ra=%d dong, bi_loai=0 dong",
            so_dong_vao,
            len(ket_qua),
        )
        return ket_qua


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap va ghep bon bang du lieu BLS tu thu muc dau vao.

    Tham so:
        duong_dan: Duong dan toi thu muc chua 4 tep BLS (data/raw hoac du_lieu_mau).

    Tra ve:
        DataFrame gom 16 cot dang chuoi, chua cat khoang trang du lieu.

    Ngoai le:
        ThieuTepError: Khi thieu mot trong bon tep BLS.
        BangRongError: Khi co tep khong chua dong du lieu nao.
        ThieuCotError: Khi tep thieu cot bat buoc.
        KhoaTrungError: Khi bang tra cuu co khoa bi trung.
        LoiGhepBangError: Khi phep ghep lam thay doi so dong goc.
    """
    thu_muc = Path(duong_dan)
    cau_hinh = CauHinh.tu_tep()
    chinh = cau_hinh.nguon_chinh

    bang_chinh = BangBlsChinh(
        duong_dan=thu_muc / chinh["tep"],
        cot_giu=chinh["cot_giu"],
        kich_thuoc_khoi=chinh.get("kich_thuoc_khoi"),
    )

    cac_bang_tra_cuu = [
        BangBlsTraCuu(
            duong_dan=thu_muc / thong_tin["tep"],
            khoa_ghep=thong_tin["khoa"],
            cot_giu=thong_tin["cot_giu"],
        )
        for thong_tin in cau_hinh.cac_nguon_tra_cuu
    ]

    bo_ghep = BoGhepBang(
        bang_chinh=bang_chinh,
        cac_bang_tra_cuu=cac_bang_tra_cuu,
        cot_dau_ra=cau_hinh.cot_sau_ghep,
        cach_ghep=cau_hinh.cach_ghep,
    )
    return bo_ghep.ghep()