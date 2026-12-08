"""Kiem thu don vi va tich hop cho mo-dun bieu_do."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import pytest

from ha_nhiet_lam_phat.bieu_do import BoVeBieuDo, ve_bieu_do
from ha_nhiet_lam_phat.cau_hinh import CauHinh
from ha_nhiet_lam_phat.lop_co_so import BangRongError, ThieuCotError
from ha_nhiet_lam_phat.phan_tich import CotToanThieuError


@pytest.fixture(autouse=True)
def _tat_giao_dien_do_hoa() -> None:
    """Chuyen backend matplotlib sang Agg truoc moi ca kiem thu."""
    plt.switch_backend("Agg")


class ChuoiMock:
    """Gia lap lop ChuoiChiSo cua khau phan tich."""

    def __init__(self, ten: str) -> None:
        self.ten_nhom = ten
        self.muc_tang_cung_ky = pd.Series(
            [4.0, 2.0],
            index=pd.period_range("2023-01", periods=2, freq="M"),
        )


class BoPhanTichMock:
    """Gia lap BoPhanTichHaNhiet khop giao dien cua khau phan tich."""

    def __init__(self) -> None:
        self.cau_hinh = {
            "bieu_do": {
                "dpi": 150,
                "dinh_dang": "png",
            },
            "ten_tep": {
                "h1": "h1_test",
                "h2": "h2_test",
                "h3": "h3_test",
            },
            "phan_tich": {
                "nguong_ha_nhiet": 3.0,
                "cua_so_dinh": {"tu": "2021-01", "den": "2023-12"},
            },
        }
        self.cac_chuoi = {
            "A": ChuoiMock("Food"),
            "B": ChuoiMock("Energy"),
        }

    def bang_xep_hang(self, tieu_chi=None) -> pd.DataFrame:
        return pd.DataFrame(
            [
                {
                    "item_code": "A",
                    "item_name": "Food",
                    "thang_dinh": "2023-01",
                    "muc_tang_dinh": 5.0,
                    "trang_thai": "da_ha_nhiet",
                    "so_thang_toi_thieu": 5,
                    "ghi_chu": "5 thang",
                },
                {
                    "item_code": "B",
                    "item_name": "Energy",
                    "thang_dinh": "2023-02",
                    "muc_tang_dinh": 4.0,
                    "trang_thai": "chua_ha_nhiet",
                    "so_thang_toi_thieu": 10,
                    "ghi_chu": "chua, >= 10 thang",
                },
            ]
        )

    def bang_muc_tang_theo_thang(self) -> pd.DataFrame:
        return pd.DataFrame(
            [
                {"item_code": "A", "thang": "2023-01", "muc_tang_cung_ky": 5.0},
                {"item_code": "A", "thang": "2023-02", "muc_tang_cung_ky": 2.0},
                {"item_code": "B", "thang": "2023-01", "muc_tang_cung_ky": 4.0},
                {"item_code": "B", "thang": "2023-02", "muc_tang_cung_ky": 3.5},
            ]
        )


def _tao_bang_sach_mau() -> pd.DataFrame:
    """Tao DataFrame sach nho phu hop cau_hinh.yaml de kiem thu ham ve_bieu_do."""
    tham_so = CauHinh.tu_tep()["phan_tich"]
    loc = tham_so["loc"]
    buoc_cung_ky = int(tham_so["so_thang_cung_ky"])
    thang_tu = pd.Period(str(tham_so["cua_so_dinh"]["tu"]), freq="M")
    bat_dau = thang_tu - buoc_cung_ky
    cac_thang = pd.period_range(bat_dau, periods=buoc_cung_ky + 18, freq="M")

    cac_dong = []
    for i, thang in enumerate(cac_thang):
        ngay = thang.to_timestamp()
        # Nhom TEST_A: vuot nguong roi ha nhiet on dinh
        if i < buoc_cung_ky:
            gt_a = 100.0
        elif i < buoc_cung_ky + 3:
            gt_a = 108.0
        else:
            gt_a = 101.0

        # Nhom TEST_B: tang lien tuc, chua ha nhiet
        gt_b = 100.0 * (1.008 ** i)

        for ma, ten, gt in (
            ("TEST_A", "Food", gt_a),
            ("TEST_B", "Housing", gt_b),
        ):
            dong = {
                "area_code": str(loc.get("area_code", "0000")),
                "seasonal": str(loc.get("seasonal", "U")),
                "periodicity_code": str(loc.get("periodicity_code", "R")),
                "display_level": str(loc.get("display_level", "0")),
                "item_code": ma,
                "item_name": ten,
                "ngay": ngay,
                "gia_tri": gt,
            }
            for cot, gia_tri in loc.items():
                dong[cot] = str(gia_tri)
            cac_dong.append(dong)
    return pd.DataFrame(cac_dong)


def test_ve_bieu_do(tmp_path: Path) -> None:
    """Truong hop thuong: goi ham cong khai ve_bieu_do xuat du 3 tep .png."""
    df_mau = _tao_bang_sach_mau()

    ket_qua = ve_bieu_do(df_mau, tmp_path)

    assert len(ket_qua) == 3
    for duong_dan in ket_qua:
        assert isinstance(duong_dan, Path)
        assert duong_dan.parent == tmp_path
        assert duong_dan.suffix == ".png"
        assert duong_dan.exists()
        assert duong_dan.stat().st_size > 0


def test_ve_bieu_do_chua_ha_nhiet(tmp_path: Path) -> None:
    """Ca bien: toan bo nhom deu chua ha nhiet van ve du 3 bieu do khong loi."""
    mock = BoPhanTichMock()
    df_b1 = mock.bang_xep_hang()
    df_b1["trang_thai"] = "chua_ha_nhiet"
    df_b1["so_thang_toi_thieu"] = 0
    df_b1["ghi_chu"] = "chua, >= 0 thang"
    mock.bang_xep_hang = lambda tieu_chi=None: df_b1

    bo_ve = BoVeBieuDo(mock, thu_muc_ra=tmp_path)
    ket_qua = bo_ve.thuc_thi()

    assert len(ket_qua) == 3
    assert (tmp_path / "h1_test.png").exists()
    assert (tmp_path / "h2_test.png").exists()
    assert (tmp_path / "h3_test.png").exists()


def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Ca bien: bang dau vao rong phai phat BangRongError."""
    with pytest.raises(BangRongError):
        ve_bieu_do(pd.DataFrame(), tmp_path)


def test_ve_bieu_do_thieu_cot_bat_buoc(tmp_path: Path) -> None:
    """Ca bien: bang thieu cot bat buoc phai phat ThieuCotError."""
    df_thieu = _tao_bang_sach_mau().drop(columns=["gia_tri"])
    with pytest.raises(ThieuCotError):
        ve_bieu_do(df_thieu, tmp_path)


def test_ve_bieu_do_cot_toan_thieu(tmp_path: Path) -> None:
    """Ca bien: cot gia_tri toan NaN phai phat CotToanThieuError."""
    df_nan = _tao_bang_sach_mau()
    df_nan["gia_tri"] = float("nan")
    with pytest.raises(CotToanThieuError):
        ve_bieu_do(df_nan, tmp_path)