"""Diem vao dong lenh dieu phoi quy trinh phan tich ha nhiet lam phat."""

from __future__ import annotations

import argparse
import json
import logging
import platform
import random
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import yaml

THU_MUC_SRC = Path(__file__).resolve().parent / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from ha_nhiet_lam_phat.bieu_do import BoVeBieuDo  # noqa: E402
from ha_nhiet_lam_phat.cau_hinh import CauHinh  # noqa: E402
from ha_nhiet_lam_phat.lam_sach import BoLamSach, LoiLamSach  # noqa: E402
from ha_nhiet_lam_phat.lop_co_so import LoiDuAnError, ThieuTepError  # noqa: E402
from ha_nhiet_lam_phat.nap import BangBlsChinh, BangBlsTraCuu, BoGhepBang  # noqa: E402
from ha_nhiet_lam_phat.phan_tich import BoPhanTichHaNhiet  # noqa: E402

logger = logging.getLogger("ha_nhiet_lam_phat.chay")

CAC_GIAI_DOAN = ("nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca")

KIEU_COT_SACH: dict[str, Any] = {
    "series_id": str,
    "area_code": str,
    "area_name": str,
    "item_code": str,
    "item_name": str,
    "display_level": str,
    "seasonal": str,
    "periodicity_code": str,
    "begin_year": str,
    "begin_period": str,
    "end_year": str,
    "end_period": str,
}


def cau_hinh_nhat_ky(duong_dan_log: Path, ghi_moi: bool = False) -> None:
    """Thiet lap ghi nhat ky chi tiet ra tep ket_qua/nhat_ky.log.

    Tham so:
        duong_dan_log: Duong dan tuong doi toi tep ghi nhat ky.
        ghi_moi: True de ghi de tep log (khi chay tat-ca), False de ghi noi.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        OSError: Khi khong the tao thu muc hoac mo tep ghi nhat ky.
    """
    duong_dan_log.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=duong_dan_log,
        filemode="w" if ghi_moi else "a",
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        encoding="utf-8",
        force=True,
    )
    logging.getLogger("matplotlib").setLevel(logging.WARNING)


def _co_dinh_seed(seed: int) -> None:
    """Co dinh hat giong ngau nhien cho thu vien chuan va numpy."""
    random.seed(seed)
    np.random.seed(seed)


def _ghi_json(duong_dan: Path, du_lieu: dict[str, Any]) -> None:
    """Ghi tu dien ra tep JSON ma hoa UTF-8."""
    duong_dan.parent.mkdir(parents=True, exist_ok=True)
    with duong_dan.open("w", encoding="utf-8") as tep:
        json.dump(du_lieu, tep, ensure_ascii=False, indent=2)


def _dem_dong_csv(duong_dan: Path) -> int:
    """Dem nhanh so dong du lieu (tru dong tieu de) cua mot tep CSV."""
    if not duong_dan.is_file():
        return 0
    with duong_dan.open("r", encoding="utf-8") as tep:
        so_dong = sum(1 for _ in tep)
    return max(0, so_dong - 1)


class QuyTrinh:
    """Dieu phoi bon giai doan nap -> lam-sach -> phan-tich -> bieu-do va ghi tom_tat.json.

    Tham so:
        cau_hinh: Doi tuong CauHinh doc tu tep cau_hinh.yaml.

    Tra ve:
        Khong tra ve gia tri khi khoi tao doi tuong.

    Ngoai le:
        LoiCauHinhError: Khi cau hinh thieu muc bat buoc.
    """

    def __init__(self, cau_hinh: CauHinh) -> None:
        self._cau_hinh = cau_hinh
        self._duong_dan = cau_hinh.duong_dan
        self._ten_tep = cau_hinh["ten_tep"]
        self._seed = int(cau_hinh["seed"])

        self._df_ghep: pd.DataFrame | None = None
        self._df_sach: pd.DataFrame | None = None
        self._so_dong_tho: int | None = None
        self._so_dong_sach: int | None = None
        self._thong_ke_ls: dict[str, int] | None = None
        self._bo_phan_tich: BoPhanTichHaNhiet | None = None
        self._ket_qua_pt: dict[str, Any] | None = None
        self._cac_tep_bang: list[Path] = []
        self._cac_tep_hinh: list[Path] = []

    @property
    def cau_hinh(self) -> CauHinh:
        """Doi tuong CauHinh dang duoc quy trinh su dung."""
        return self._cau_hinh

    def __repr__(self) -> str:
        return f"QuyTrinh(nhom={self._cau_hinh.nhom!r}, seed={self._seed})"

    def _tep_interim(self, khoa: str) -> Path:
        return Path(self._duong_dan["interim"]) / str(self._ten_tep[khoa])

    def _tep_processed(self, khoa: str) -> Path:
        return Path(self._duong_dan["processed"]) / str(self._ten_tep[khoa])

    def _tep_bang(self, khoa: str) -> Path:
        return Path(self._duong_dan["bang"]) / str(self._ten_tep[khoa])

    def _tep_hinh(self, khoa: str) -> Path:
        dinh_dang = str(self._cau_hinh["bieu_do"]["dinh_dang"])
        return Path(self._duong_dan["hinh"]) / f"{self._ten_tep[khoa]}.{dinh_dang}"

    def _doc_du_lieu_ghep(self) -> pd.DataFrame:
        if self._df_ghep is not None:
            return self._df_ghep
        tep = self._tep_interim("du_lieu_ghep")
        if not tep.is_file():
            raise ThieuTepError(
                f"Khong tim thay tep {tep}; can chay --giai-doan nap truoc"
            )
        self._df_ghep = pd.read_csv(tep, dtype=str)
        self._so_dong_tho = len(self._df_ghep)
        return self._df_ghep

    def _doc_du_lieu_sach(self) -> pd.DataFrame:
        if self._df_sach is not None:
            return self._df_sach
        tep = self._tep_processed("du_lieu_sach")
        if not tep.is_file():
            raise ThieuTepError(
                f"Khong tim thay tep {tep}; can chay --giai-doan lam-sach truoc"
            )
        self._df_sach = pd.read_csv(
            tep,
            dtype=KIEU_COT_SACH,
            parse_dates=["ngay"],
        )
        self._so_dong_sach = len(self._df_sach)
        return self._df_sach

    def chay_nap(self) -> Path:
        """Thuc thi giai doan nap va ghep 4 bang BLS ra thu muc interim.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Duong dan tuong doi toi tep du_lieu_ghep.csv da luu.

        Ngoai le:
            ThieuTepError: Khi thieu mot trong bon tep nguon BLS.
            BangRongError: Khi tep nguon rong.
            ThieuCotError: Khi tep nguon thieu cot bat buoc.
            KhoaTrungError: Khi bang tra cuu co khoa trung lap.
            LoiGhepBangError: Khi phep ghep lam thay doi so dong bang chinh.
        """
        thu_muc_tho = Path(self._duong_dan["du_lieu"])
        chinh = self._cau_hinh.nguon_chinh

        bang_chinh = BangBlsChinh(
            duong_dan=thu_muc_tho / chinh["tep"],
            cot_giu=chinh["cot_giu"],
            kich_thuoc_khoi=chinh.get("kich_thuoc_khoi"),
        )
        cac_bang_tra = [
            BangBlsTraCuu(
                duong_dan=thu_muc_tho / tt["tep"],
                khoa_ghep=tt["khoa"],
                cot_giu=tt["cot_giu"],
            )
            for tt in self._cau_hinh.cac_nguon_tra_cuu
        ]
        bo_ghep = BoGhepBang(
            bang_chinh=bang_chinh,
            cac_bang_tra_cuu=cac_bang_tra,
            cot_dau_ra=self._cau_hinh.cot_sau_ghep,
            cach_ghep=self._cau_hinh.cach_ghep,
        )
        self._df_ghep = bo_ghep.ghep()
        self._so_dong_tho = len(self._df_ghep)

        tep_ra = self._tep_interim("du_lieu_ghep")
        tep_ra.parent.mkdir(parents=True, exist_ok=True)
        self._df_ghep.to_csv(tep_ra, index=False, encoding="utf-8")

        so_vao = len(bang_chinh)
        so_ra = len(self._df_ghep)
        logger.info(
            "Giai doan nap: vao=%d dong, ra=%d dong, bi_loai=%d dong "
            "(ly do: ghep left giu nguyen so dong bang chinh); luu tai %s",
            so_vao,
            so_ra,
            so_vao - so_ra,
            tep_ra.as_posix(),
        )
        return tep_ra

    def chay_lam_sach(self) -> Path:
        """Thuc thi giai doan lam sach du lieu va luu bang sach kem thong ke JSON.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Duong dan tuong doi toi tep du_lieu_sach.csv da luu.

        Ngoai le:
            ThieuTepError: Khi chua co tep du_lieu_ghep.csv o thu muc interim.
            LoiLamSach: Khi du lieu rong, thieu cot bat buoc hoac sai kieu gia tri.
        """
        df_vao = self._doc_du_lieu_ghep()
        df_sach, bien_ban = BoLamSach(self._cau_hinh).lam_sach_kem_bien_ban(df_vao)
        self._df_sach = df_sach
        self._so_dong_tho = bien_ban.so_dong_vao
        self._so_dong_sach = bien_ban.so_dong_ra
        self._thong_ke_ls = bien_ban.tong_hop_thong_ke()

        tep_sach = self._tep_processed("du_lieu_sach")
        tep_sach.parent.mkdir(parents=True, exist_ok=True)
        df_sach.to_csv(tep_sach, index=False, encoding="utf-8")

        tep_tk = self._tep_interim("thong_ke_lam_sach")
        _ghi_json(tep_tk, self._thong_ke_ls)

        so_bi_loai = bien_ban.so_dong_vao - bien_ban.so_dong_ra
        logger.info(
            "Giai doan lam-sach: vao=%d dong, ra=%d dong, bi_loai=%d dong "
            "(ly do: %d ban ghi trung khoa, %d dong ky khong phai thang M01-M12); "
            "luu tai %s",
            bien_ban.so_dong_vao,
            bien_ban.so_dong_ra,
            so_bi_loai,
            bien_ban.ban_ghi_trung,
            bien_ban.loai_ky_khong_phai_thang,
            tep_sach.as_posix(),
        )
        return tep_sach

    def chay_phan_tich(self) -> list[Path]:
        """Thuc thi giai doan phan tich, luu 3 bang CSV b1-b3 va tinh ket qua tom tat.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Danh sach duong dan Path cua 3 tep bang CSV b1, b2, b3.

        Ngoai le:
            ThieuTepError: Khi chua co tep du_lieu_sach.csv o thu muc processed.
            LoiDuAnError: Khi du lieu rong, thieu cot hoac khong co nhom vuot nguong.
        """
        df_sach = self._doc_du_lieu_sach()
        self._bo_phan_tich = BoPhanTichHaNhiet(df_sach, self._cau_hinh)

        cac_bang = self._bo_phan_tich.tat_ca_bang()
        self._cac_tep_bang = []
        for khoa in ("b1", "b2", "b3"):
            df_bang = cac_bang[khoa]
            tep = self._tep_bang(khoa)
            tep.parent.mkdir(parents=True, exist_ok=True)
            df_bang.to_csv(tep, index=False, encoding="utf-8")
            self._cac_tep_bang.append(tep)

        self._ket_qua_pt = self._bo_phan_tich.tra_loi_cau_hoi()

        so_vao = len(df_sach)
        so_pham_vi = self._bo_phan_tich.so_dong_sau_loc_pham_vi
        so_ra = self._bo_phan_tich.so_dong_nhom_phan_tich
        logger.info(
            "Giai doan phan-tich: vao=%d dong, ra=%d dong (%d nhom), bi_loai=%d dong "
            "(ly do: %d dong ngoai pham vi vung/mua vu/ky, %d dong khong thuoc cap 0 "
            "hoac ma tong hop loai tru); luu 3 bang CSV",
            so_vao,
            so_ra,
            len(self._bo_phan_tich),
            so_vao - so_ra,
            so_vao - so_pham_vi,
            so_pham_vi - so_ra,
        )
        return list(self._cac_tep_bang)

    def chay_bieu_do(self) -> list[Path]:
        """Thuc thi giai doan ve 3 bieu do h1, h2, h3 va luu vao thu muc hinh.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Danh sach duong dan Path cua 3 tep hinh PNG da luu.

        Ngoai le:
            ThieuTepError: Khi chua co tep du_lieu_sach.csv o thu muc processed.
            LoiDuAnError: Khi du lieu khong hop le de phan tich va ve bieu do.
            OSError: Khi khong the ghi tep hinh anh.
        """
        if self._bo_phan_tich is None:
            df_sach = self._doc_du_lieu_sach()
            self._bo_phan_tich = BoPhanTichHaNhiet(df_sach, self._cau_hinh)

        thu_muc_hinh = Path(self._duong_dan["hinh"])
        bo_ve = BoVeBieuDo(self._bo_phan_tich, thu_muc_hinh)
        self._cac_tep_hinh = bo_ve.thuc_thi()

        so_dong_pt = self._bo_phan_tich.so_dong_nhom_phan_tich
        logger.info(
            "Giai doan bieu-do: vao=%d dong (%d nhom), ra=%d dong (%d hinh), "
            "bi_loai=0 dong (ly do: truc quan hoa tu ket qua phan tich)",
            so_dong_pt,
            len(self._bo_phan_tich),
            so_dong_pt,
            len(self._cac_tep_hinh),
        )
        return list(self._cac_tep_hinh)

    def _danh_sach_nguon_du_lieu(self) -> list[dict[str, str]]:
        """Tao danh sach nguon_du_lieu khop khuon Muc 5.4."""
        thu_muc_tho = Path(self._duong_dan["du_lieu"])
        return [
            {
                "ten": str(nguon["ten"]),
                "loai": str(nguon["loai"]),
                "duong_dan": (thu_muc_tho / str(nguon["tep"])).as_posix(),
            }
            for nguon in self._cau_hinh["nguon"]
        ]

    def _tai_thong_ke_lam_sach(self) -> dict[str, int]:
        """Lay tu dien 4 khoa thong ke lam sach tu bo nho hoac tep trung gian."""
        if self._thong_ke_ls is not None:
            return self._thong_ke_ls
        tep_tk = self._tep_interim("thong_ke_lam_sach")
        if tep_tk.is_file():
            with tep_tk.open("r", encoding="utf-8") as tep:
                return dict(json.load(tep))
        return {
            "gia_tri_thieu": 0,
            "ban_ghi_trung": 0,
            "kieu_sai": 0,
            "danh_muc_chuan_hoa": 0,
        }

    def _luu_tom_tat(self, thoi_gian_chay_giay: float) -> Path:
        """Ghi tep ket_qua/tom_tat.json voi dung 13 khoa cap ngoai cung theo Muc 5.4."""
        so_dong_tho = (
            self._so_dong_tho
            if self._so_dong_tho is not None
            else _dem_dong_csv(self._tep_interim("du_lieu_ghep"))
        )
        so_dong_sach = (
            self._so_dong_sach
            if self._so_dong_sach is not None
            else _dem_dong_csv(self._tep_processed("du_lieu_sach"))
        )

        ket_qua = self._ket_qua_pt
        if ket_qua is None and self._bo_phan_tich is not None:
            ket_qua = self._bo_phan_tich.tra_loi_cau_hoi()

        cac_bang = self._cac_tep_bang or [
            self._tep_bang(k) for k in ("b1", "b2", "b3") if self._tep_bang(k).is_file()
        ]
        cac_hinh = self._cac_tep_hinh or [
            self._tep_hinh(k) for k in ("h1", "h2", "h3") if self._tep_hinh(k).is_file()
        ]

        noi_dung: dict[str, Any] = {
            "nhom": self._cau_hinh.nhom,
            "thanh_vien": [str(ma) for ma in self._cau_hinh["thanh_vien"]],
            "cau_hoi": str(self._cau_hinh["cau_hoi"]),
            "nguon_du_lieu": self._danh_sach_nguon_du_lieu(),
            "so_dong_tho": int(so_dong_tho),
            "so_dong_sach": int(so_dong_sach),
            "thong_ke_lam_sach": self._tai_thong_ke_lam_sach(),
            "ket_qua": ket_qua or {},
            "hinh": [tep.as_posix() for tep in cac_hinh],
            "bang": [tep.as_posix() for tep in cac_bang],
            "seed": self._seed,
            "phien_ban_python": platform.python_version(),
            "thoi_gian_chay_giay": round(float(thoi_gian_chay_giay), 2),
        }
        tep_tom_tat = Path(self._duong_dan["tom_tat"])
        _ghi_json(tep_tom_tat, noi_dung)
        logger.info("Da ghi tom tat ket qua tai %s", tep_tom_tat.as_posix())
        return tep_tom_tat

    def chay(self, giai_doan: str = "tat-ca") -> None:
        """Chay mot giai doan cu specific hoac toan bo bon giai doan theo thu tu.

        Tham so:
            giai_doan: Mot trong {'nap', 'lam-sach', 'phan-tich', 'bieu-do', 'tat-ca'}.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            ValueError: Khi ten giai doan khong nam trong danh sach hop le.
        """
        _co_dinh_seed(self._seed)
        bat_dau_tong = time.perf_counter()

        cac_buoc = (
            ("nap", "lam-sach", "phan-tich", "bieu-do")
            if giai_doan == "tat-ca"
            else (giai_doan,)
        )
        anh_xa = {
            "nap": self.chay_nap,
            "lam-sach": self.chay_lam_sach,
            "phan-tich": self.chay_phan_tich,
            "bieu-do": self.chay_bieu_do,
        }
        for buoc in cac_buoc:
            if buoc not in anh_xa:
                raise ValueError(f"Giai doan khong hop le: {buoc}")
            bat_dau_buoc = time.perf_counter()
            logger.info("Bat dau giai doan: %s", buoc)
            anh_xa[buoc]()
            logger.info(
                "Ket thuc giai doan %s (%.2f giay)",
                buoc,
                time.perf_counter() - bat_dau_buoc,
            )
            print(f"[xong] {buoc}")

        if giai_doan in ("tat-ca", "phan-tich", "bieu-do"):
            tong_giay = time.perf_counter() - bat_dau_tong
            self._luu_tom_tat(tong_giay)


def tao_trinh_doc_tham_so() -> argparse.ArgumentParser:
    """Tao bo phan tich tham so dong lenh cho chay.py.

    Tham so:
        Khong co tham so bo sung.

    Tra ve:
        Doi tuong argparse.ArgumentParser ho tro --giai-doan va --cau-hinh.

    Ngoai le:
        Khong phat sinh ngoai le trong dieu kien thuong.
    """
    parser = argparse.ArgumentParser(
        description="Chay quy trinh phan tich ha nhiet lam phat theo nhom hang."
    )
    parser.add_argument(
        "--giai-doan",
        choices=CAC_GIAI_DOAN,
        default="tat-ca",
        help="Chon giai doan can chay (mac dinh: tat-ca).",
    )
    parser.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="Duong dan tep cau hinh YAML (mac dinh: cau_hinh.yaml).",
    )
    return parser


def main(tham_so: list[str] | None = None) -> int:
    """Ham chinh thuc thi chuong trinh dong lenh.

    Tham so:
        tham_so: Danh sach tham so dong lenh (None de doc tu sys.argv).

    Tra ve:
        Ma thoat 0 neu thanh cong, 1 neu xay ra loi.

    Ngoai le:
        Khong day ngoai le ra ngoai; bat gon loi va in thong bao ro rang ra stderr.
    """
    args = tao_trinh_doc_tham_so().parse_args(tham_so)
    da_mo_log = False
    try:
        cau_hinh = CauHinh.tu_tep(args.cau_hinh)
        cau_hinh_nhat_ky(
            Path(cau_hinh.duong_dan["nhat_ky"]),
            ghi_moi=(args.giai_doan == "tat-ca"),
        )
        da_mo_log = True
        quy_trinh = QuyTrinh(cau_hinh)
        quy_trinh.chay(args.giai_doan)
        return 0
    except (
        LoiDuAnError,
        LoiLamSach,
        yaml.YAMLError,
        OSError,
        KeyError,
        ValueError,
    ) as loi:
        if da_mo_log:
            logger.exception("Loi khi chay quy trinh: %s", loi)
        print(f"[loi] {loi}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())