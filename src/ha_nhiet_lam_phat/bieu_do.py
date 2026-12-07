"""Mo-dun ve bieu do dien bien lam phat va xep hang nhom hang."""

from __future__ import annotations

import logging
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import TwoSlopeNorm
from matplotlib.patches import Patch

from .cau_hinh import CauHinh
from .phan_tich import BoPhanTichHaNhiet

logger = logging.getLogger(__name__)


class BoVeBieuDo:
    """Lop xu ly logic ve 3 bieu do h1 (duong), h2 (cot ngang) va h3 (heatmap).

    Tham so:
        bo_phan_tich: Doi tuong BoPhanTichHaNhiet chua ket qua tu khau phan tich.
        thu_muc_ra: Duong dan thu muc de luu cac tep hinh anh.
    """

    def __init__(self, bo_phan_tich: BoPhanTichHaNhiet, thu_muc_ra: str | Path) -> None:
        self._bo_phan_tich = bo_phan_tich
        self._thu_muc_ra = Path(thu_muc_ra)

        ch = self._bo_phan_tich.cau_hinh
        self._dpi = int(ch["bieu_do"]["dpi"])
        self._dinh_dang = str(ch["bieu_do"]["dinh_dang"])
        self._ten_tep = ch["bieu_do"]["ten_tep"]
        self._nguong = float(ch["phan_tich"]["nguong_ha_nhiet"])

        self._bang_b1 = self._bo_phan_tich.bang_xep_hang()
        self._bang_b2 = self._bo_phan_tich.bang_muc_tang_theo_thang()
        self._cac_chuoi = self._bo_phan_tich.cac_chuoi

    def _kiem_tra_thu_muc(self) -> None:
        """Kiem tra va tao thu muc dau ra neu chua ton tai."""
        self._thu_muc_ra.mkdir(parents=True, exist_ok=True)

    def _ve_h1(self) -> Path:
        """Ve bieu do duong (h1) cho tung nhom hang kem vach nguong va diem dinh."""
        cac_ma = sorted(self._cac_chuoi.keys())
        so_nhom = len(cac_ma)
        so_hang = max(1, (so_nhom + 1) // 2)

        fig, axes = plt.subplots(so_hang, 2, figsize=(16, 5 * so_hang), sharex=False)
        axes_flat = np.array(axes).reshape(-1)

        for idx, ma_nhom in enumerate(cac_ma):
            ax = axes_flat[idx]
            tt_nhom = self._bang_b1[self._bang_b1["item_code"] == ma_nhom].iloc[0]
            dinh_x = str(tt_nhom["thang_dinh"])
            dinh_y = tt_nhom["muc_tang_dinh"]

            df_chuoi = self._bang_b2[self._bang_b2["item_code"] == ma_nhom]
            x = df_chuoi["thang"].astype(str)
            y = df_chuoi["muc_tang_cung_ky"].to_numpy()

            ax.plot(x, y, marker="o", color="#1f77b4", linewidth=2.0, label="Lạm phát (%)")
            if pd.notna(dinh_y):
                ax.plot(
                    dinh_x,
                    dinh_y,
                    marker="*",
                    color="darkorange",
                    markersize=13,
                    linestyle="None",
                    label="Đỉnh (01/2021–12/2023)",
                )
            ax.axhline(
                y=self._nguong,
                color="crimson",
                linestyle="--",
                linewidth=1.8,
                label=f"Mốc {self._nguong:g}%",
            )

            ax.set_title(
                f"Nhóm: {tt_nhom['item_name']}",
                fontsize=13,
                fontweight="bold",
                pad=8,
            )
            ax.set_xlabel("Tháng")
            ax.set_ylabel("Tỷ lệ tăng so với cùng kỳ (%)")
            ax.tick_params(axis="x", rotation=45, labelsize=9)
            ax.grid(True, linestyle="--", alpha=0.6)
            ax.legend(loc="upper right", fontsize=9)

        for idx in range(so_nhom, len(axes_flat)):
            axes_flat[idx].axis("off")

        fig.tight_layout()
        duong_dan = self._thu_muc_ra / f"{self._ten_tep['h1']}.{self._dinh_dang}"
        fig.savefig(duong_dan, dpi=self._dpi, bbox_inches="tight")
        plt.close(fig)

        logger.info("Da ve hinh h1 tai %s", duong_dan)
        return duong_dan

    def _ve_h2(self) -> Path:
        """Ve bieu do cot ngang (h2) the hien so thang ha nhiet tu bang xep hang."""
        b1_xh = self._bang_b1[self._bang_b1["trang_thai"] != "khong_xep_hang"].copy()
        b1_xh = b1_xh.sort_values(by="so_thang_toi_thieu", ascending=True)

        fig, ax = plt.subplots(figsize=(10, 6))

        trang_thai = b1_xh["trang_thai"].to_numpy()
        mau = ["crimson" if tt == "chua_ha_nhiet" else "#1f77b4" for tt in trang_thai]

        gia_tri_goc = b1_xh["so_thang_toi_thieu"].to_numpy()
        dl_ve = [0.15 if tt == "chua_ha_nhiet" else v for tt, v in zip(trang_thai, gia_tri_goc)]

        nhan_y = b1_xh["item_name"].to_numpy()
        bars = ax.barh(nhan_y, dl_ve, color=mau, edgecolor="black", alpha=0.85)

        ghi_chu = b1_xh["ghi_chu"].to_numpy()
        for bar, nhan in zip(bars, ghi_chu):
            chu_hien = str(nhan).capitalize() if str(nhan).startswith("chua") else str(nhan)
            ax.text(
                bar.get_width() + 0.2,
                bar.get_y() + bar.get_height() / 2,
                chu_hien,
                va="center",
                ha="left",
                fontsize=10,
                color="black",
                fontweight="bold",
            )

        ax.set_title(
            "Số tháng hạ nhiệt lạm phát theo nhóm hàng",
            fontsize=14,
            fontweight="bold",
            pad=14,
        )
        ax.set_xlabel("Số tháng duy trì đà giảm (tháng)")
        ax.set_ylabel("Nhóm hàng")

        max_val = max(gia_tri_goc) if len(gia_tri_goc) > 0 else 10
        ax.set_xlim(0, max_val + (max_val * 0.15 + 2.0))
        ax.grid(axis="x", linestyle="--", alpha=0.6)

        legend_elements = [
            Patch(facecolor="#1f77b4", edgecolor="black", alpha=0.85, label="Đã hạ nhiệt"),
            Patch(
                facecolor="crimson",
                edgecolor="black",
                alpha=0.85,
                label="Chưa hạ nhiệt (đồng hạng nếu nhiều nhóm)",
            ),
        ]
        ax.legend(handles=legend_elements, loc="lower right")

        fig.tight_layout()
        duong_dan = self._thu_muc_ra / f"{self._ten_tep['h2']}.{self._dinh_dang}"
        fig.savefig(duong_dan, dpi=self._dpi, bbox_inches="tight")
        plt.close(fig)

        logger.info("Da ve hinh h2 tai %s", duong_dan)
        return duong_dan

    def _ve_h3(self) -> Path:
        """Ve heatmap (h3) theo doi dien bien tang cung ky va hien tuong tang lai."""
        du_lieu = {c.ten_nhom: c.muc_tang_cung_ky for c in self._cac_chuoi.values()}
        df_ma_tran = pd.DataFrame(du_lieu).T
        df_ma_tran.columns = df_ma_tran.columns.astype(str)

        fig, ax = plt.subplots(figsize=(12, 6))

        gt_thuc = df_ma_tran.to_numpy(dtype=float).flatten()
        gt_hop_le = gt_thuc[~np.isnan(gt_thuc)]
        vmin = float(gt_hop_le.min()) if len(gt_hop_le) > 0 else 0.0
        vmax = float(gt_hop_le.max()) if len(gt_hop_le) > 0 else 10.0

        vmin_norm = min(vmin, self._nguong - 1e-3)
        vmax_norm = max(vmax, self._nguong + 1e-3)
        norm = TwoSlopeNorm(vmin=vmin_norm, vcenter=self._nguong, vmax=vmax_norm)

        im = ax.imshow(df_ma_tran.to_numpy(dtype=float), cmap="coolwarm", norm=norm, aspect="auto")

        for i in range(df_ma_tran.shape[0]):
            for j in range(df_ma_tran.shape[1]):
                val = df_ma_tran.iloc[i, j]
                if pd.isna(val):
                    continue
                mau_chu = "white" if (val < 1.0 or val > 5.5) else "black"
                ax.text(
                    j,
                    i,
                    f"{val:.1f}",
                    ha="center",
                    va="center",
                    color=mau_chu,
                    fontsize=9,
                )

        ax.set_xticks(np.arange(len(df_ma_tran.columns)))
        ax.set_yticks(np.arange(len(df_ma_tran.index)))
        ax.set_xticklabels(df_ma_tran.columns, rotation=45, ha="right")
        ax.set_yticklabels(df_ma_tran.index)

        cbar = fig.colorbar(im, ax=ax)
        cbar.set_label("Tỷ lệ tăng so với cùng kỳ (%)")

        ax.set_title(
            f"Bản đồ nhiệt tỷ lệ tăng so với cùng kỳ theo nhóm và tháng (tâm {self._nguong:g}%)",
            fontsize=14,
            fontweight="bold",
            pad=14,
        )
        ax.set_xlabel("Tháng")
        ax.set_ylabel("Nhóm hàng")

        fig.tight_layout()
        duong_dan = self._thu_muc_ra / f"{self._ten_tep['h3']}.{self._dinh_dang}"
        fig.savefig(duong_dan, dpi=self._dpi, bbox_inches="tight")
        plt.close(fig)

        logger.info("Da ve hinh h3 tai %s", duong_dan)
        return duong_dan

    def thuc_thi(self) -> list[Path]:
        """Thuc thi ve va luu du 3 bieu do h1, h2, h3.

        Tra ve:
            Danh sach duong dan Path cua 3 tep bieu do da luu.
        """
        self._kiem_tra_thu_muc()
        return [self._ve_h1(), self._ve_h2(), self._ve_h3()]


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve va luu cac bieu do tu bang du lieu da lam sach.

    Tham so:
        df: Bang du lieu 14 cot sau khau lam sach.
        thu_muc_ra: Duong dan thu muc luu cac tep bieu do.

    Tra ve:
        Danh sach duong dan Path cua cac tep bieu do da luu.
    """
    bo_phan_tich = BoPhanTichHaNhiet(df, CauHinh.tu_tep())
    bo_ve = BoVeBieuDo(bo_phan_tich, thu_muc_ra)
    return bo_ve.thuc_thi()