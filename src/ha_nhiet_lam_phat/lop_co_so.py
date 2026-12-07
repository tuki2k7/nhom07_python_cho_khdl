"""Cac lop truu tuong va ngoai le dung chung cho du an."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

import pandas as pd


class LoiDuAnError(Exception):
    """Lop ngoai le goc cho moi loi do chuong trinh chu dong phat ra."""


class LoiCauHinhError(LoiDuAnError):
    """Phat ra khi tep cau_hinh.yaml thieu khoa hoac gia tri khong hop le."""


class ThieuTepError(LoiDuAnError):
    """Phat ra khi tep du lieu dau vao khong ton tai."""


class BangRongError(LoiDuAnError):
    """Phat ra khi bang du lieu khong co dong nao."""


class ThieuCotError(LoiDuAnError):
    """Phat ra khi bang thieu mot hoac nhieu cot bat buoc."""


class KhoaTrungError(LoiDuAnError):
    """Phat ra khi cot khoa cua bang tra cuu co gia tri bi trung lap."""


class LoiGhepBangError(LoiDuAnError):
    """Phat ra khi phep ghep lam thay doi so dong cua bang chinh."""


class NguonDuLieu(ABC):
    """Lop truu tuong dinh nghia giao dien chung cho moi nguon du lieu."""

    @abstractmethod
    def doc(self) -> pd.DataFrame:
        """Doc du lieu tu nguon va tra ve DataFrame.

        Tra ve:
            Bang du lieu dang pandas DataFrame.

        Ngoai le:
            ThieuTepError: Khi khong tim thay tep nguon.
            BangRongError: Khi nguon khong co dong du lieu nao.
            ThieuCotError: Khi nguon thieu cot bat buoc.
        """


class TieuChiHaNhiet(ABC):
    """Lop truu tuong dinh nghia giao dien chung cho cac tieu chi xac dinh moc ha nhiet."""

    @property
    @abstractmethod
    def ten(self) -> str:
        """Ten mo ta ngan gon cua tieu chi, dung cho bang do nhay."""

    @property
    @abstractmethod
    def so_thang_lien_tiep(self) -> int:
        """So thang lien tiep dat dieu kien de tinh la da ha nhiet."""

    @abstractmethod
    def vuot_nguong(self, dinh: Any) -> bool:
        """Kiem tra dinh cua nhom hang co vuot nguong de dua vao xep hang khong.

        Tham so:
            dinh: Dinh cua chuoi chi so (co thuoc tinh thang va muc_tang).

        Tra ve:
            True neu nhom can xep hang theo tieu chi nay, False neu khong xep hang.
        """

    @abstractmethod
    def thang_ha_nhiet(self, chuoi: Any, dinh: Any) -> pd.Period | None:
        """Tim thang dau tien cua chuoi thang lien tiep dat dieu kien ha nhiet sau dinh.

        Tham so:
            chuoi: Doi tuong ChuoiChiSo cua mot nhom hang.
            dinh: Dinh cua chuoi trong cua so khao sat.

        Tra ve:
            Thang dau tien (pd.Period tan suat 'M') cua chuoi thang lien tiep dat
            dieu kien ha nhiet, hoac None neu chua ha nhiet / khong xep hang.
        """

    @abstractmethod
    def co_tang_lai(
        self,
        chuoi: Any,
        dinh: Any,
        thang_ha_nhiet: pd.Period | None,
    ) -> pd.Period | None:
        """Kiem tra sau khi da ha nhiet, nhom hang co tang tro lai vuot moc hay khong.

        Tham so:
            chuoi: Doi tuong ChuoiChiSo cua mot nhom hang.
            dinh: Dinh cua chuoi trong cua so khao sat.
            thang_ha_nhiet: Thang bat dau chuoi ha nhiet (hoac None neu chua ha nhiet).

        Tra ve:
            Thang dau tien tang tro lai sau chuoi ha nhiet, hoac None neu khong tang lai.
        """

    @staticmethod
    def _tim_chuoi_lien_tiep(
        dat_dieu_kien: pd.Series,
        so_thang: int,
    ) -> pd.Period | None:
        """Tim thang dau tien cua chuoi lien tiep `so_thang` thang True trong Series.

        Series dau vao phai co chi muc PeriodIndex du luoi thang, xep tang dan;
        gia tri False (bao gom thang thieu NaN da doi thanh False) lam dut chuoi.
        """
        dem = 0
        for thang, dat in dat_dieu_kien.items():
            if bool(dat):
                dem += 1
                if dem == so_thang:
                    return thang - (so_thang - 1)
            else:
                dem = 0
        return None
