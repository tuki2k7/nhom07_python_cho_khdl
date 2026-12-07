import pytest
import pandas as pd
import matplotlib
from pathlib import Path

# Tranh bi loi Tkinter tren moi truong Test
matplotlib.use('Agg')

from ha_nhiet_lam_phat.bieu_do import BoVeBieuDo, ve_bieu_do

class ChuoiMock:
    """Gia lap Class ChuoiChiSo nhu trong phan_tich"""
    def __init__(self, ten):
        self.ten_nhom = ten
        self.muc_tang_cung_ky = pd.Series(
            [4.0, 2.0], 
            index=pd.period_range("2023-01", periods=2, freq="M")
        )

class BoPhanTichMock:
    """Gia lap BoPhanTichHaNhiet moi"""
    def __init__(self):
        self.cau_hinh = {
            "bieu_do": {
                "dpi": 150,
                "dinh_dang": "png",
                "ten_tep": {"h1": "h1_test", "h2": "h2_test", "h3": "h3_test"}
            },
            "phan_tich": {"nguong_ha_nhiet": 3.0}
        }
        self.cac_chuoi = {
            "A": ChuoiMock("Food"),
            "B": ChuoiMock("Energy")
        }

    def bang_xep_hang(self, tieu_chi=None):
        return pd.DataFrame([
            {
                "item_code": "A", "item_name": "Food", "thang_dinh": "2023-01", 
                "muc_tang_dinh": 5.0, "trang_thai": "da_ha_nhiet", 
                "so_thang_toi_thieu": 5, "ghi_chu": "5 thang"
            },
            {
                "item_code": "B", "item_name": "Energy", "thang_dinh": "2023-02", 
                "muc_tang_dinh": 4.0, "trang_thai": "chua_ha_nhiet", 
                "so_thang_toi_thieu": 10, "ghi_chu": "chua, >= 10 thang"
            }
        ])

    def bang_muc_tang_theo_thang(self):
        return pd.DataFrame([
            {"item_code": "A", "thang": "2023-01", "muc_tang_cung_ky": 5.0},
            {"item_code": "A", "thang": "2023-02", "muc_tang_cung_ky": 2.0},
            {"item_code": "B", "thang": "2023-01", "muc_tang_cung_ky": 4.0},
            {"item_code": "B", "thang": "2023-02", "muc_tang_cung_ky": 3.5},
        ])


def test_ve_bieu_do(tmp_path):
    mock = BoPhanTichMock()
    
    # truyen tmp_path
    bo_ve = BoVeBieuDo(mock, thu_muc_ra=tmp_path)
    kq = bo_ve.thuc_thi()
    
    assert len(kq) == 3
    assert (tmp_path / "h1_test.png").exists()
    assert (tmp_path / "h2_test.png").exists()
    assert (tmp_path / "h3_test.png").exists()


def test_ve_bieu_do_ca_bien(tmp_path):
    """Ca bien: toan bo nhom deu chua ha nhiet"""
    mock = BoPhanTichMock()
    
    # ep kieu du lieu bxh thanh 0
    df_b1 = mock.bang_xep_hang()
    df_b1["trang_thai"] = "chua_ha_nhiet"
    df_b1["so_thang_toi_thieu"] = 0
    df_b1["ghi_chu"] = "chua, >= 0 thang"
    mock.bang_xep_hang = lambda: df_b1
    
    bo_ve = BoVeBieuDo(mock, thu_muc_ra=tmp_path)
    bo_ve._ve_h2()
    
    assert (tmp_path / "h2_test.png").exists()