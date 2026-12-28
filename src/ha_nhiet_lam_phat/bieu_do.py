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
from .phan_tich import (
    TRANG_THAI_CHUA_HA_NHIET,
    TRANG_THAI_KHONG_XEP_HANG,
    BoPhanTichHaNhiet,
)

logger = logging.getLogger(__name__)


class BoVeBieuDo:
    """Lop ve 3 bieu do h1 (duong), h2 (cot ngang) va h3 (heatmap).

    Tham so:
        bo_phan_tich: Doi tuong BoPhanTichHaNhiet chua ket qua phan tich.
        thu_muc_ra: Duong dan thu muc de luu cac tep hinh anh.

    Tra ve:
        Khong tra ve gia tri khi khoi tao doi tuong.

    Ngoai le:
        KeyError/LoiCauHinhError: Khi cau hinh thieu khoa bat buoc trong `bieu_do` hoac `phan_tich`.
    """

    def __init__(self, bo_phan_tich: BoPhanTichHaNhiet, thu_muc_ra: str | Path) -> None:
        self._bo_phan_tich = bo_phan_tich
        self._thu_muc_ra = Path(thu_muc_ra)

        ch = self._bo_phan_tich.cau_hinh
        self._dpi = int(ch["bieu_do"]["dpi"])
        self._dinh_dang = str(ch["bieu_do"]["dinh_dang"])
        self._ten_tep = ch["ten_tep"]

        tham_so_pt = ch["phan_tich"]
        self._nguong = float(tham_so_pt["nguong_ha_nhiet"])
        cua_so = tham_so_pt.get("cua_so_dinh")
        self._cua_so_tu = str(cua_so["tu"]) if cua_so and "tu" in cua_so else None
        self._cua_so_den = str(cua_so["den"]) if cua_so and "den" in cua_so else None

        self._bang_b1 = self._bo_phan_tich.bang_xep_hang()
        self._bang_b2 = self._bo_phan_tich.bang_muc_tang_theo_thang()
        self._cac_chuoi = self._bo_phan_tich.cac_chuoi

    @property
    def thu_muc_ra(self) -> Path:
        """Thu muc dau ra chua cac tep hinh anh."""
        return self._thu_muc_ra

    def _chuan_bi_ve(self) -> None:
        """Chuyen backend khong cua so va tao thu muc ra neu chua ton tai."""
        plt.switch_backend("Agg")
        self._thu_muc_ra.mkdir(parents=True, exist_ok=True)

    def _dinh_dang_nhan_h2(self, trang_thai: str, so_thang: object) -> str:
        """Tao nhan tieng Viet co dau cho tung thanh ngang cua bieu do h2."""
        gia_tri = int(so_thang) if pd.notna(so_thang) else 0
        if trang_thai == TRANG_THAI_CHUA_HA_NHIET:
            return f"Chưa, ≥ {gia_tri} tháng"
        return f"{gia_tri} tháng"

    @staticmethod
    def _tim_thang_khuyet(cac_thang: list[str], mang_gia_tri: np.ndarray) -> set[str]:
        """Tim cac thang bi khuyet (NaN) nam sau moc hop le dau tien cua chuoi."""
        chi_so_hop_le = np.flatnonzero(~np.isnan(mang_gia_tri))
        if len(chi_so_hop_le) == 0:
            return set()
        bat_dau = int(chi_so_hop_le[0])
        return {
            cac_thang[j]
            for j in range(bat_dau, len(cac_thang))
            if np.isnan(mang_gia_tri[j])
        }

    @staticmethod
    def _dinh_dang_ghi_chu_khuyet(
        thang_khuyet: set[str], mo_ta_ky_hieu: str
    ) -> str | None:
        """Tao chuoi ghi chu tieng Viet cho cac thang khuyet du lieu nguon."""
        if not thang_khuyet:
            return None
        ds = sorted(thang_khuyet)
        if len(ds) <= 5:
            chuoi_thang = ", ".join(ds)
        else:
            chuoi_thang = f"{', '.join(ds[:4])}, ... ({len(ds)} tháng)"
        return (
            f"Ghi chú: {mo_ta_ky_hieu} là tháng thiếu dữ liệu từ nguồn gốc "
            f"({chuoi_thang}), được để trống thay vì tự điền ước lượng."
        )

    def _ve_h1(self) -> Path:
        """Ve bieu do duong (h1) cho tung nhom hang kem vach nguong va diem dinh."""
        self._chuan_bi_ve()
        cac_ma = sorted(self._cac_chuoi.keys())
        so_nhom = len(cac_ma)
        so_cot = min(4, max(1, so_nhom))
        so_hang = max(1, (so_nhom + so_cot - 1) // so_cot)
        cao_hinh = 5.0 * so_hang

        fig, axes = plt.subplots(
            so_hang,
            so_cot,
            figsize=(4.8 * so_cot, cao_hinh),
            sharex=False,
        )
        axes_flat = np.array(axes).reshape(-1)

        nhan_dinh = (
            f"Đỉnh ({self._cua_so_tu}–{self._cua_so_den})"
            if self._cua_so_tu and self._cua_so_den
            else "Đỉnh lạm phát"
        )
        thang_khuyet_h1: set[str] = set()

        for idx, ma_nhom in enumerate(cac_ma):
            ax = axes_flat[idx]
            tt_nhom = self._bang_b1[self._bang_b1["item_code"] == ma_nhom].iloc[0]
            dinh_x = str(tt_nhom["thang_dinh"])
            dinh_y = tt_nhom["muc_tang_dinh"]

            df_chuoi = self._bang_b2[self._bang_b2["item_code"] == ma_nhom].copy()
            df_chuoi["thang"] = df_chuoi["thang"].astype(str)
            if self._cua_so_tu:
                df_loc = df_chuoi[df_chuoi["thang"] >= self._cua_so_tu]
                if not df_loc.empty:
                    df_chuoi = df_loc

            x = df_chuoi["thang"].reset_index(drop=True)
            y = df_chuoi["muc_tang_cung_ky"].to_numpy(dtype=float)
            thang_khuyet_h1.update(self._tim_thang_khuyet(x.tolist(), y))
            ky_hieu = "o" if len(x) <= 24 else None

            ax.plot(
                x,
                y,
                marker=ky_hieu,
                color="#1f77b4",
                linewidth=2.0,
                label="Lạm phát (%)",
            )
            if pd.notna(dinh_y) and dinh_x in set(x):
                ax.plot(
                    dinh_x,
                    float(dinh_y),
                    marker="*",
                    color="darkorange",
                    markersize=12,
                    linestyle="None",
                    label=nhan_dinh,
                )
            ax.axhline(
                y=self._nguong,
                color="crimson",
                linestyle="--",
                linewidth=1.6,
                label=f"Mốc {self._nguong:g}%",
            )

            buoc = max(1, len(x) // 6)
            vi_tri = np.arange(0, len(x), buoc)
            ax.set_xticks(vi_tri)
            ax.set_xticklabels(x.iloc[vi_tri], rotation=45, ha="right", fontsize=9.5)
            ax.tick_params(axis="y", labelsize=9.5)

            ax.set_title(
                f"Nhóm: {tt_nhom['item_name']}",
                fontsize=12,
                fontweight="bold",
                pad=8,
            )
            ax.set_xlabel("Tháng", fontsize=10)
            if idx % so_cot == 0:
                ax.set_ylabel("Tỷ lệ tăng so với cùng kỳ (%)", fontsize=10)
            ax.grid(True, linestyle="--", alpha=0.6)

        for idx in range(so_nhom, len(axes_flat)):
            axes_flat[idx].axis("off")

        tay_cam = []
        nhan: list[str] = []
        for ax_i in axes_flat[:so_nhom]:
            ds_h, ds_nhan = ax_i.get_legend_handles_labels()
            for h_i, nhan_i in zip(ds_h, ds_nhan):
                if nhan_i not in nhan:
                    tay_cam.append(h_i)
                    nhan.append(nhan_i)

        le_tren = max(0.88, 1.0 - 0.55 / cao_hinh) if tay_cam else 1.0
        ghi_chu = self._dinh_dang_ghi_chu_khuyet(thang_khuyet_h1, "Đoạn ngắt nét")
        le_duoi = min(0.08, 0.45 / cao_hinh) if ghi_chu else 0.0

        if tay_cam:
            fig.legend(
                tay_cam,
                nhan,
                loc="upper center",
                bbox_to_anchor=(0.5, 0.995),
                ncol=len(nhan),
                frameon=True,
                fontsize=11,
            )

        fig.tight_layout(rect=(0.0, le_duoi, 1.0, le_tren), w_pad=4.0, h_pad=4.0)
        if ghi_chu:
            fig.text(
                0.5,
                0.01,
                ghi_chu,
                ha="center",
                va="bottom",
                fontsize=10.5,
                style="italic",
                color="#444444",
            )

        duong_dan = self._thu_muc_ra / f"{self._ten_tep['h1']}.{self._dinh_dang}"
        fig.savefig(duong_dan, dpi=self._dpi, bbox_inches="tight")
        plt.close(fig)

        logger.info("Da ve hinh h1 (%d nhom) tai %s", so_nhom, duong_dan)
        return duong_dan

    def _ve_h2(self) -> Path:
        """Ve bieu do cot ngang (h2) the hien so thang ha nhiet tu bang xep hang."""
        self._chuan_bi_ve()
        b1_xh = self._bang_b1[
            self._bang_b1["trang_thai"] != TRANG_THAI_KHONG_XEP_HANG
        ].copy()

        fig, ax = plt.subplots(figsize=(10, 6))

        trang_thai = b1_xh["trang_thai"].to_numpy()
        mau = [
            "crimson" if tt == TRANG_THAI_CHUA_HA_NHIET else "#1f77b4"
            for tt in trang_thai
        ]

        gia_tri_goc = b1_xh["so_thang_toi_thieu"].to_numpy()
        dl_ve = [
            0.15 if tt == TRANG_THAI_CHUA_HA_NHIET else float(v)
            for tt, v in zip(trang_thai, gia_tri_goc)
        ]

        nhan_y = b1_xh["item_name"].to_numpy()
        bars = ax.barh(nhan_y, dl_ve, color=mau, edgecolor="black", alpha=0.85)

        for bar, tt, gt in zip(bars, trang_thai, gia_tri_goc):
            chu_hien = self._dinh_dang_nhan_h2(str(tt), gt)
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
        ax.set_xlabel("Số tháng hạ nhiệt kể từ đỉnh (tháng)")
        ax.set_ylabel("Nhóm hàng")

        max_ve = max((float(v) for v in dl_ve), default=1.0)
        ax.set_xlim(0, max(max_ve * 1.35 + 1.5, 5.0))
        ax.grid(axis="x", linestyle="--", alpha=0.6)

        legend_elements = [
            Patch(facecolor="#1f77b4", edgecolor="black", alpha=0.85, label="Đã hạ nhiệt"),
            Patch(
                facecolor="crimson",
                edgecolor="black",
                alpha=0.85,
                label="Chưa hạ nhiệt (các cột 'chưa' đồng hạng)",
            ),
        ]
        ax.legend(handles=legend_elements, loc="lower right")

        fig.tight_layout()
        duong_dan = self._thu_muc_ra / f"{self._ten_tep['h2']}.{self._dinh_dang}"
        fig.savefig(duong_dan, dpi=self._dpi, bbox_inches="tight")
        plt.close(fig)

        logger.info("Da ve hinh h2 (%d nhom xep hang) tai %s", len(b1_xh), duong_dan)
        return duong_dan

    def _ve_h3(self) -> Path:
        """Ve heatmap (h3) theo doi dien bien tang cung ky va hien tuong tang lai."""
        self._chuan_bi_ve()
        thu_tu_ma = [
            ma for ma in self._bang_b1["item_code"].tolist() if ma in self._cac_chuoi
        ]
        if not thu_tu_ma:
            thu_tu_ma = sorted(self._cac_chuoi.keys())

        du_lieu = {
            self._cac_chuoi[ma].ten_nhom: self._cac_chuoi[ma].muc_tang_cung_ky
            for ma in thu_tu_ma
        }
        df_ma_tran = pd.DataFrame(du_lieu).T
        df_ma_tran.columns = df_ma_tran.columns.astype(str)

        if self._cua_so_tu:
            cot_loc = [c for c in df_ma_tran.columns if c >= self._cua_so_tu]
            if cot_loc:
                df_ma_tran = df_ma_tran[cot_loc]

        fig, ax = plt.subplots(figsize=(12, 6))

        mang = df_ma_tran.to_numpy(dtype=float)
        cot_thang = df_ma_tran.columns.tolist()
        thang_khuyet_h3: set[str] = set()
        for i in range(mang.shape[0]):
            thang_khuyet_h3.update(self._tim_thang_khuyet(cot_thang, mang[i]))

        gt_hop_le = mang[~np.isnan(mang)]
        vmin = float(gt_hop_le.min()) if len(gt_hop_le) > 0 else 0.0
        vmax = float(gt_hop_le.max()) if len(gt_hop_le) > 0 else 10.0

        tran_mau = float(np.percentile(gt_hop_le, 95)) if len(gt_hop_le) > 0 else vmax
        vmax_chon = tran_mau if (vmax > tran_mau > self._nguong) else vmax
        vmin_norm = min(vmin, self._nguong - 1e-3)
        vmax_norm = max(vmax_chon, self._nguong + 1e-3)
        bi_cat_tren = vmax > vmax_norm
        norm = TwoSlopeNorm(vmin=vmin_norm, vcenter=self._nguong, vmax=vmax_norm)

        im = ax.imshow(mang, cmap="coolwarm", norm=norm, aspect="auto")

        so_cot = df_ma_tran.shape[1]
        if so_cot <= 24:
            for i in range(df_ma_tran.shape[0]):
                for j in range(so_cot):
                    val = mang[i, j]
                    if np.isnan(val):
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

        buoc = max(1, so_cot // 12)
        vi_tri_x = np.arange(0, so_cot, buoc)
        ax.set_xticks(vi_tri_x)
        ax.set_yticks(np.arange(len(df_ma_tran.index)))
        ax.set_xticklabels(
            df_ma_tran.columns[vi_tri_x], rotation=45, ha="right", fontsize=9
        )
        ax.set_yticklabels(df_ma_tran.index)

        cbar = fig.colorbar(im, ax=ax, extend="max" if bi_cat_tren else "neither")
        cbar.set_label("Tỷ lệ tăng so với cùng kỳ (%)")

        ax.set_title(
            f"Bản đồ nhiệt mức tăng cùng kỳ theo nhóm và tháng (tâm {self._nguong:g}%)",
            fontsize=13,
            fontweight="bold",
            pad=14,
        )
        ax.set_xlabel("Tháng")
        ax.set_ylabel("Nhóm hàng")

        ghi_chu = self._dinh_dang_ghi_chu_khuyet(thang_khuyet_h3, "Ô màu trắng")
        if ghi_chu:
            fig.tight_layout(rect=(0.0, 0.05, 1.0, 1.0))
            fig.text(
                0.5,
                0.01,
                ghi_chu,
                ha="center",
                va="bottom",
                fontsize=9.5,
                style="italic",
                color="#444444",
            )
        else:
            fig.tight_layout()

        duong_dan = self._thu_muc_ra / f"{self._ten_tep['h3']}.{self._dinh_dang}"
        fig.savefig(duong_dan, dpi=self._dpi, bbox_inches="tight")
        plt.close(fig)

        logger.info("Da ve hinh h3 (%d x %d) tai %s", df_ma_tran.shape[0], so_cot, duong_dan)
        return duong_dan

    def thuc_thi(self) -> list[Path]:
        """Thuc thi ve va luu du 3 bieu do h1, h2, h3.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Danh sach duong dan Path cua 3 tep bieu do da luu.

        Ngoai le:
            OSError: Khi khong the tao thu muc hoac ghi tep hinh anh.
        """
        logger.info("Bat dau ve bieu do cho %d nhom hang", len(self._cac_chuoi))
        ket_qua = [self._ve_h1(), self._ve_h2(), self._ve_h3()]
        logger.info("Hoan tat ve %d bieu do tai %s", len(ket_qua), self._thu_muc_ra)
        return ket_qua

    def __repr__(self) -> str:
        return (
            f"BoVeBieuDo(so_nhom={len(self._cac_chuoi)}, "
            f"thu_muc_ra={str(self._thu_muc_ra)!r}, dpi={self._dpi})"
        )


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve va luu cac bieu do tu bang du lieu da lam sach.

    Tham so:
        df: Bang du lieu 14 cot sau khau lam sach.
        thu_muc_ra: Duong dan thu muc luu cac tep bieu do.

    Tra ve:
        Danh sach duong dan Path cua cac tep bieu do da luu.

    Ngoai le:
        BangRongError: Khi bang dau vao rong hoac khong con dong sau loc pham vi.
        ThieuCotError: Khi bang thieu cot bat buoc.
        CotToanThieuError: Khi cot `ngay` hoac `gia_tri` toan gia tri thieu.
    """
    bo_phan_tich = BoPhanTichHaNhiet(df, CauHinh.tu_tep())
    bo_ve = BoVeBieuDo(bo_phan_tich, thu_muc_ra)
    return bo_ve.thuc_thi()