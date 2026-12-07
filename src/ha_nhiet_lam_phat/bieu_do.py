"""Mo-dun ve bieu do dien bien lam phat va xep hang nhom hang."""

from __future__ import annotations

import logging
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from .cau_hinh import CauHinh
from .phan_tich import BoPhanTichHaNhiet

import numpy as np
from matplotlib.colors import TwoSlopeNorm

logger = logging.getLogger(__name__)


class BoVeBieuDo:
    """Lop xu ly logic ve cac loai bieu do (duong, thanh ngang).
    
    Tham so:
        bo_phan_tich: Doi tuong BoPhanTichHaNhiet chua ket qua tu khau truoc.
        thu_muc_ra: Duong dan thu muc de luu cac tep hinh anh.
    """

    def __init__(self, bo_phan_tich: BoPhanTichHaNhiet, thu_muc_ra: str | Path) -> None:
        self._bo_phan_tich = bo_phan_tich
        self._thu_muc_ra = Path(thu_muc_ra)
        
        # Doc cau hinh du an de tranh hardcode
        ch = self._bo_phan_tich.cau_hinh
        self._dpi = int(ch["bieu_do"]["dpi"])
        self._dinh_dang = str(ch["bieu_do"]["dinh_dang"])
        self._ten_tep = ch["bieu_do"]["ten_tep"]
        self._nguong = float(ch["phan_tich"]["nguong_ha_nhiet"])
        
        # Lay du lieu da tinh toan san tu cac bang xep hang
        self._bang_b1 = self._bo_phan_tich.bang_xep_hang()
        self._bang_b2 = self._bo_phan_tich.bang_muc_tang_theo_thang()
        self._cac_chuoi = self._bo_phan_tich.cac_chuoi

    def _kiem_tra_thu_muc(self) -> None:
        """Kiem tra va tao thu muc dau ra neu chua ton tai."""
        self._thu_muc_ra.mkdir(parents=True, exist_ok=True)

    def _ve_h1(self) -> Path:
        """Ve bieu do duong (h1) cho moi nhom hang voi vach nguong va diem dinh."""
        fig, axes = plt.subplots(4, 2, figsize=(16, 20), sharex=True)
        axes = axes.flatten()
        
        cac_ma = sorted(self._cac_chuoi.keys())
        
        for i, ma_nhom in enumerate(cac_ma):
            ax = axes[i]
            
            # Lay diem dinh tu bang b1 de dam bao nam dung trong cua so 2021-2023
            tt_nhom = self._bang_b1[self._bang_b1["item_code"] == ma_nhom].iloc[0]
            dinh_x = str(tt_nhom["thang_dinh"])
            dinh_y = tt_nhom["muc_tang_dinh"]
            
            # Lay chuoi tang truong tu bang b2
            df_chuoi = self._bang_b2[self._bang_b2["item_code"] == ma_nhom]
            x = df_chuoi["thang"].astype(str)
            y = df_chuoi["muc_tang_cung_ky"].to_numpy()
            
            ax.plot(x, y, marker="o", color="#1f77b4", linewidth=2.5, label="Lạm phát")
            
            # Chi ve ngoi sao neu nhom co dinh hop le
            if pd.notna(dinh_y):
                ax.plot(
                    dinh_x, dinh_y, marker="*", color="darkorange", 
                    markersize=14, linestyle="None", label="Đỉnh lạm phát"
                )
                
            ax.axhline(
                y=self._nguong, color="crimson", linestyle="--", 
                linewidth=2, label=f"Mốc {self._nguong}%"
            )
            
            ten = tt_nhom["item_name"]
            ax.set_title(f"Nhóm: {ten}", fontsize=14, fontweight="bold", pad=10)
            ax.set_ylabel("Tỷ lệ (%)", fontsize=11)
            ax.tick_params(axis="x", rotation=45, labelsize=10)
            ax.grid(True, linestyle="--", alpha=0.6)
            ax.legend(loc="upper right")
            
        plt.tight_layout()
        
        ten_file = f"{self._ten_tep['h1']}.{self._dinh_dang}"
        duong_dan = self._thu_muc_ra / ten_file
        fig.savefig(duong_dan, dpi=self._dpi, bbox_inches="tight")
        plt.close(fig)
        
        logger.info("Da ve hinh h1 tai %s", duong_dan)
        return duong_dan

    def _ve_h2(self) -> Path:
        """Ve bieu do cot ngang (h2) the hien so thang ha nhiet tu bang xep hang."""
        # Loai nhom khong xep hang va xep tang dan theo so thang toi thieu
        b1_xh = self._bang_b1[self._bang_b1["trang_thai"] != "khong_xep_hang"].copy()
        b1_xh = b1_xh.sort_values(by="so_thang_toi_thieu", ascending=True)
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        trang_thai = b1_xh["trang_thai"].to_numpy()
        mau = ["crimson" if tt == "chua_ha_nhiet" else "#1f77b4" for tt in trang_thai]
        
        gia_tri_goc = b1_xh["so_thang_toi_thieu"].to_numpy()
        dl_ve = [0.15 if tt == "chua_ha_nhiet" else v for tt, v in zip(trang_thai, gia_tri_goc)]
        
        nhan_y = b1_xh["item_name"].to_numpy()
        bars = ax.barh(nhan_y, dl_ve, color=mau, edgecolor="black", alpha=0.8)
        
        ghi_chu = b1_xh["ghi_chu"].to_numpy()
        for bar, nhan in zip(bars, ghi_chu):
            chu_hien = str(nhan).capitalize() if str(nhan).startswith("chua") else str(nhan)
            ax.text(
                bar.get_width() + 0.2, bar.get_y() + bar.get_height() / 2, chu_hien, 
                va="center", ha="left", fontsize=10, color="black", fontweight="bold"
            )
            
        ax.set_title(
            "Số tháng liên tiếp hạ nhiệt lạm phát theo nhóm hàng", 
            fontsize=14, fontweight="bold", pad=15
        )
        ax.set_xlabel("Số tháng duy trì đà giảm", fontsize=11)
        ax.set_ylabel("Nhóm hàng", fontsize=11)
        
        max_val = max(gia_tri_goc) if len(gia_tri_goc) > 0 else 10
        ax.set_xlim(0, max_val + (max_val * 0.15 + 1.5)) 
        ax.grid(axis="x", linestyle="--", alpha=0.6)
        
        from matplotlib.patches import Patch
        legend_elements = [
            Patch(facecolor="#1f77b4", edgecolor="black", alpha=0.8, label="Đã hạ nhiệt"),
            Patch(facecolor="crimson", edgecolor="black", alpha=0.8, label="Chưa hạ nhiệt")
        ]
        ax.legend(handles=legend_elements, loc="lower right")
        
        plt.tight_layout()
        
        ten_file = f"{self._ten_tep['h2']}.{self._dinh_dang}"
        duong_dan = self._thu_muc_ra / ten_file
        fig.savefig(duong_dan, dpi=self._dpi, bbox_inches="tight")
        plt.close(fig)
        
        logger.info("Da ve hinh h2 tai %s", duong_dan)
        return duong_dan

    def _ve_h3(self) -> Path:
        """Ve heatmap (h3) de theo doi hien tuong tang lai tren nguong sau ha nhiet."""
        # Tao ma tran du lieu: hang la ten_nhom, cot la thang
        du_lieu = {c.ten_nhom: c.muc_tang_cung_ky for c in self._cac_chuoi.values()}
        df_ma_tran = pd.DataFrame(du_lieu).T
        df_ma_tran.columns = df_ma_tran.columns.astype(str)
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Loai bo NaN khi tim min/max de set thang mau
        gt_thuc = df_ma_tran.to_numpy().flatten()
        gt_thuc = gt_thuc[~np.isnan(gt_thuc)]
        vmin = gt_thuc.min() if len(gt_thuc) > 0 else 0.0
        vmax = gt_thuc.max() if len(gt_thuc) > 0 else 10.0
        
        # Thiet lap norm dong tu dong dua tren nguong cau hinh
        vmin_norm = vmin if vmin < self._nguong else self._nguong - 0.1
        vmax_norm = vmax if vmax > self._nguong else self._nguong + 0.1
        norm = TwoSlopeNorm(vmin=vmin_norm, vcenter=self._nguong, vmax=vmax_norm)
        
        im = ax.imshow(df_ma_tran, cmap="coolwarm", norm=norm, aspect="auto")
        
        # Ghi chu con so len tung o kem kiem tra NaN de tranh vang loi
        for i in range(df_ma_tran.shape[0]):
            for j in range(df_ma_tran.shape[1]):
                val = df_ma_tran.iloc[i, j]
                if pd.isna(val):
                    continue
                # Doi mau chu tuong phan
                mau_chu = "white" if (val < 1.0 or val > 5.5) else "black"
                ax.text(
                    j, i, f"{val:.1f}", ha="center", va="center", 
                    color=mau_chu, fontsize=10
                )
                
        # Thiet lap truc
        ax.set_xticks(np.arange(len(df_ma_tran.columns)))
        ax.set_yticks(np.arange(len(df_ma_tran.index)))
        ax.set_xticklabels(df_ma_tran.columns, rotation=45, ha="right")
        ax.set_yticklabels(df_ma_tran.index)
        
        cbar = fig.colorbar(im, ax=ax)
        cbar.set_label("Tỷ lệ lạm phát (%)")
        
        ax.set_title(
            f"Bản đồ nhiệt: Nhận diện lạm phát vượt mốc {self._nguong}% theo tháng", 
            fontsize=14, fontweight="bold", pad=15
        )
        ax.set_xlabel("Thời gian", fontsize=11)
        ax.set_ylabel("Nhóm hàng", fontsize=11)
        
        plt.tight_layout()
        
        ten_file = f"{self._ten_tep['h3']}.{self._dinh_dang}"
        duong_dan = self._thu_muc_ra / ten_file
        fig.savefig(duong_dan, dpi=self._dpi, bbox_inches="tight")
        plt.close(fig)
        
        logger.info("Da ve hinh h3 tai %s", duong_dan)
        return duong_dan

    def thuc_thi(self) -> list[Path]:
        """Dieu phoi viec ve va luu toan bo 3 bieu do, tra ve danh sach Path."""
        self._kiem_tra_thu_muc()
        return [self._ve_h1(), self._ve_h2(), self._ve_h3()]

def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ham cong khai de ve va luu bieu do tu bang du lieu da lam sach.
    
    Tham so:
        df: Bang du lieu DataFrame sau khau lam sach.
        thu_muc_ra: Duong dan thu muc luu cac tep hinh anh.
        
    Tra ve:
        Danh sach duong dan den cac tep hinh anh da duoc luu.
    """
    bo_phan_tich = BoPhanTichHaNhiet(df, CauHinh.tu_tep())
    bo_ve = BoVeBieuDo(bo_phan_tich, thu_muc_ra)
    return bo_ve.thuc_thi()