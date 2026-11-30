"""Mo-dun doc va kiem tra tep cau_hinh.yaml."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from .lop_co_so import LoiCauHinhError, ThieuTepError

DUONG_DAN_MAC_DINH = Path("cau_hinh.yaml")
MUC_BAT_BUOC = ("nhom", "duong_dan", "nguon", "ghep", "lam_sach", "phan_tich", "bieu_do")


class CauHinh:
    """Luu tru va cung cap truy cap an toan toi cac tham so trong cau_hinh.yaml.

    Tham so:
        du_lieu: Tu dien doc tu tep YAML.
        duong_dan_tep: Duong dan tep cau hinh da nap.
    """

    def __init__(
        self,
        du_lieu: dict[str, Any],
        duong_dan_tep: Path = DUONG_DAN_MAC_DINH,
    ) -> None:
        self._kiem_tra(du_lieu)
        self._du_lieu = du_lieu
        self._duong_dan_tep = duong_dan_tep

    @classmethod
    def tu_tep(cls, duong_dan: str | Path = DUONG_DAN_MAC_DINH) -> CauHinh:
        """Tao doi tuong CauHinh tu tep YAML.

        Tham so:
            duong_dan: Duong dan tuong doi toi tep cau_hinh.yaml.

        Tra ve:
            Doi tuong CauHinh da qua kiem tra hop le.

        Ngoai le:
            ThieuTepError: Khi tep cau hinh khong ton tai.
            LoiCauHinhError: Khi noi dung YAML rong hoac thieu muc bat buoc.
        """
        tep = Path(duong_dan)
        if not tep.is_file():
            raise ThieuTepError(f"Khong tim thay tep cau hinh: {tep}")

        with tep.open("r", encoding="utf-8") as f:
            du_lieu = yaml.safe_load(f)

        if not isinstance(du_lieu, dict):
            raise LoiCauHinhError(f"Noi dung tep cau hinh khong hop le: {tep}")

        return cls(du_lieu=du_lieu, duong_dan_tep=tep)

    @staticmethod
    def _kiem_tra(du_lieu: dict[str, Any]) -> None:
        """Kiem tra su ton tai cua cac muc va khoa chinh trong cau hinh."""
        thieu = [muc for muc in MUC_BAT_BUOC if muc not in du_lieu]
        if thieu:
            raise LoiCauHinhError(f"cau_hinh.yaml thieu muc bat buoc: {thieu}")

        cac_nguon = du_lieu.get("nguon")
        if not isinstance(cac_nguon, list) or not cac_nguon:
            raise LoiCauHinhError("Muc 'nguon' phai la danh sach khong rong")

        so_bang_chinh = sum(1 for n in cac_nguon if n.get("vai_tro") == "chinh")
        if so_bang_chinh != 1:
            raise LoiCauHinhError(
                f"Phai co dung 1 nguon vai_tro='chinh', hien co {so_bang_chinh}"
            )

        ghep = du_lieu.get("ghep", {})
        if "cach" not in ghep or not ghep.get("cot_sau_ghep"):
            raise LoiCauHinhError("Muc 'ghep' thieu 'cach' hoac 'cot_sau_ghep'")

    def __repr__(self) -> str:
        return f"CauHinh(tep='{self._duong_dan_tep}', nhom='{self.nhom}')"

    def __getitem__(self, khoa: str) -> Any:
        """Cho phep truy cap muc cau hinh theo cu phap cau_hinh['muc']."""
        if khoa not in self._du_lieu:
            raise LoiCauHinhError(f"Khong co muc '{khoa}' trong cau hinh")
        return self._du_lieu[khoa]

    @property
    def nhom(self) -> str:
        """Tra ve ma nhom."""
        return str(self._du_lieu["nhom"])

    @property
    def duong_dan(self) -> dict[str, str]:
        """Tra ve tu dien duong dan tuong doi cua du an."""
        return dict(self._du_lieu["duong_dan"])

    @property
    def nguon_chinh(self) -> dict[str, Any]:
        """Tra ve thong tin nguon du lieu chinh (vai_tro='chinh')."""
        for nguon in self._du_lieu["nguon"]:
            if nguon.get("vai_tro") == "chinh":
                return dict(nguon)
        raise LoiCauHinhError("Khong tim thay nguon vai_tro='chinh'")

    @property
    def cac_nguon_tra_cuu(self) -> list[dict[str, Any]]:
        """Tra ve danh sach cac nguon tra cuu (vai_tro='tra_cuu')."""
        return [
            dict(nguon)
            for nguon in self._du_lieu["nguon"]
            if nguon.get("vai_tro") == "tra_cuu"
        ]

    @property
    def cach_ghep(self) -> str:
        """Tra ve kieu ghep bang (vi du 'left')."""
        return str(self._du_lieu["ghep"]["cach"])

    @property
    def cot_sau_ghep(self) -> list[str]:
        """Tra ve thu tu 16 cot bat buoc sau khau nap."""
        return list(self._du_lieu["ghep"]["cot_sau_ghep"])