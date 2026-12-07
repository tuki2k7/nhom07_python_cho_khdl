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
        du_lieu = self._bo_phan_tich.du_lieu_duong
        
        # Tao luoi do thi 4 hang 2 cot (cho 8 nhom hang)
        fig, axes = plt.subplots(4, 2, figsize=(16, 20), sharex=True)
        axes = axes.flatten()
        
        # Lap qua 8 nhom hang de ve tung o
        for ax, (nhom, chuoi) in zip(axes, du_lieu.items()):
            # Chuyen PeriodIndex thanh chuoi de truc x hien thi dep hon
            x = chuoi.index.astype(str)
            y = chuoi.values
            
            # Ve duong xu huong lam phat
            sns.lineplot(
                x=x, y=y, ax=ax, marker='o', 
                color='#1f77b4', linewidth=2.5, label="Lạm phát"
            )
            
            # Tim va danh dau diem Dinh (Peak) bang ngoi sao cam
            dinh_y = chuoi.max()
            dinh_x = str(chuoi.idxmax())
            ax.plot(
                dinh_x, dinh_y, marker='*', color='darkorange', 
                markersize=14, linestyle='None', label="Đỉnh lạm phát"
            )
            
            # Ve vach muc tieu 3% mau do
            ax.axhline(
                y=3.0, color='crimson', linestyle='--', 
                linewidth=2, label="Mốc 3%"
            )
            
            # Trang tri title, grid, legend cho tung subplot
            ax.set_title(f"Nhóm: {nhom}", fontsize=14, fontweight='bold', pad=10)
            ax.set_ylabel("Tỷ lệ (%)", fontsize=11)
            ax.tick_params(axis='x', rotation=45, labelsize=10)
            ax.grid(True, linestyle='--', alpha=0.6)
            ax.legend(loc='upper right')
            
        plt.tight_layout()
        
        # Luu hinh xuong thu muc ket_qua/hinh
        duong_dan = self._thu_muc_xuat / "h1_dien_bien_lam_phat.png"
        fig.savefig(duong_dan, dpi=self._dpi, bbox_inches='tight')
        plt.close(fig)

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