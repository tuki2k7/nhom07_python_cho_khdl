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
        du_lieu = self._bo_phan_tich.du_lieu_cot
        
        # Sap xep du lieu tang dan de bieu do cot hien thi dep hon
        du_lieu = du_lieu.sort_values(ascending=True)
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Tao danh sach mau: cac nhom = 0 se mau do (crimson), con lai mau xanh
        mau_sac = ['crimson' if val == 0 else '#1f77b4' for val in du_lieu.values]
        
        # "An gian" chieu dai: tao vet do (0.15) cho nhung cot 0 thang de hien thi duoc len hinh
        du_lieu_ve = du_lieu.replace(0, 0.15)
        
        # Ve bieu do bang du lieu tam (du_lieu_ve)
        bars = ax.barh(du_lieu.index, du_lieu_ve, color=mau_sac, edgecolor='black', alpha=0.8)
        
        # Ghi chu chu tren tung cot bang DU LIEU GOC de dam bao tinh chinh xac
        for bar, gia_tri_goc in zip(bars, du_lieu.values):
            width = bar.get_width()
            # Dua chu ra ngoai cot mot chut (khoang 0.2 don vi)
            label_x_pos = width + 0.2
            
            # Dung gia_tri_goc de quyet dinh the hien text nao
            nhan = f"{int(gia_tri_goc)} tháng" if gia_tri_goc > 0 else "Chưa hạ nhiệt"
            
            ax.text(
                label_x_pos, 
                bar.get_y() + bar.get_height() / 2, 
                nhan, 
                va='center', 
                ha='left',
                fontsize=10,
                color='black',
                fontweight='bold'
            )
            
        # Trang tri bieu do
        ax.set_title("Số tháng liên tiếp hạ nhiệt lạm phát theo nhóm hàng", fontsize=14, fontweight='bold', pad=15)
        ax.set_xlabel("Số tháng duy trì đà giảm", fontsize=11)
        ax.set_ylabel("Nhóm hàng", fontsize=11)
        
        # Mo rong truc x mot chut de chu ghi chú (text) khong bi cat mat
        max_val = du_lieu.max()
        ax.set_xlim(0, max_val + (max_val * 0.15 + 1.5)) 
        
        ax.grid(axis='x', linestyle='--', alpha=0.6)
        
        # Them chu thich (Legend) cho y nghia mau sac
        from matplotlib.patches import Patch
        legend_elements = [
            Patch(facecolor='#1f77b4', edgecolor='black', alpha=0.8, label='Đã hạ nhiệt'),
            Patch(facecolor='crimson', edgecolor='black', alpha=0.8, label='Chưa hạ nhiệt (0 tháng)')
        ]
        ax.legend(handles=legend_elements, loc='lower right')
        
        plt.tight_layout()
        
        # Luu hinh xuong thu muc
        duong_dan = self._thu_muc_xuat / "h2_so_thang_ha_nhiet.png"
        fig.savefig(duong_dan, dpi=self._dpi, bbox_inches='tight')
        plt.close(fig)

    def _ve_h3(self) -> None:
        """Ve heatmap (h3) de theo doi hien tuong tang lai tren 3% sau ha nhiet."""
        import pandas as pd
        du_lieu = self._bo_phan_tich.du_lieu_duong
        
        # Chuyen tu dien (dict) cac Series thanh ma tran DataFrame
        # Chuyen vi (.T) de Nhom hang nam o dong (index) va Thang nam o cot (columns)
        df_ma_tran = pd.DataFrame(du_lieu).T
        df_ma_tran.columns = df_ma_tran.columns.astype(str)
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Ve heatmap bang seaborn
        # - center=3.0: dung moc 3% lam trung tam. Tren 3% se chuyen sang do, duoi 3% la xanh
        # - annot=True: Hien thi con so cu the tren tung o
        sns.heatmap(
            df_ma_tran, 
            cmap="coolwarm", 
            center=3.0, 
            annot=True, 
            fmt=".1f", 
            linewidths=0.5, 
            ax=ax,
            cbar_kws={'label': 'Tỷ lệ lạm phát (%)'}
        )
        
        # Trang tri tieu de va nhan
        ax.set_title("Bản đồ nhiệt: Nhận diện lạm phát vượt mốc 3% theo tháng", fontsize=14, fontweight='bold', pad=15)
        ax.set_xlabel("Thời gian", fontsize=11)
        ax.set_ylabel("Nhóm hàng", fontsize=11)
        ax.tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        
        # Luu hinh xuong thu muc
        duong_dan = self._thu_muc_xuat / "h3_heatmap_lam_phat.png"
        fig.savefig(duong_dan, dpi=self._dpi, bbox_inches='tight')
        plt.close(fig)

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