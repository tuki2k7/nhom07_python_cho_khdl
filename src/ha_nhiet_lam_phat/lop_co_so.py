"""Cac lop truu tuong va ngoai le dung chung cho du an."""

from __future__ import annotations

from abc import ABC, abstractmethod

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