"""Mo-dun ve bieu do dien bien lam phat va xep hang nhom hang."""

from __future__ import annotations

from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns


class BoVeBieuDo:
    """Lop xu ly logic ve 3 loai bieu do (duong, thanh ngang, heatmap).
    
    Tham so:
        bo_phan_tich: Doi tuong BoPhanTich chua ket qua tu khau truoc.
        dpi (int): Do phan giai cua hinh anh xuat ra (mac dinh 300).
    """

    def __init__(self, bo_phan_tich, dpi: int = 300) -> None:
        self._bo_phan_tich = bo_phan_tich
        self._dpi = dpi
        self._thu_muc_xuat = Path("ket_qua/hinh")

    def _kiem_tra_thu_muc(self) -> None:
        """Kiem tra va tao thu muc ket_qua/hinh/ neu chua ton tai."""
        self._thu_muc_xuat.mkdir(parents=True, exist_ok=True)

    def _ve_h1(self) -> None:
        """Ve bieu do duong (h1) cho moi nhom hang voi vach 3% va diem dinh."""
        # TODO: Dung seaborn.FacetGrid hoac plt.subplots de ve dien bien 8 nhom
        pass

    def _ve_h2(self) -> None:
        """Ve bieu do cot ngang (h2) the hien so thang ha nhiet."""
        # TODO: To mau rieng cho cac nhom 'chua ha nhiet' va them ghi chu dong hang
        pass

    def _ve_h3(self) -> None:
        """Ve heatmap (h3) de theo doi hien tuong tang lai tren 3% sau ha nhiet."""
        # TODO: Chuyen du lieu thanh ma tran Nhom x Thang va ve heatmap
        pass

    def thuc_thi(self) -> None:
        """Dieu phoi qua trinh ve va luu toan bo 3 bieu do."""
        self._kiem_tra_thu_muc()
        self._ve_h1()
        self._ve_h2()
        self._ve_h3()


def ve_bieu_do(bo_phan_tich, dpi: int = 300) -> None:
    """Ham cong khai de ve va luu bieu do tu doi tuong BoPhanTich.
    
    Tham so:
        bo_phan_tich: Doi tuong BoPhanTich chua ket qua phan tich.
        dpi (int): Do phan giai hinh anh (lay tu cau_hinh.yaml).
    """
    bo_ve = BoVeBieuDo(bo_phan_tich, dpi)
    bo_ve.thuc_thi()