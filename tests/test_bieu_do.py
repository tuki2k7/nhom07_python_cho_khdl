import pytest
import pandas as pd
import numpy as np

from ha_nhiet_lam_phat.bieu_do import BoVeBieuDo, ve_bieu_do


class BoPhanTichMock:
    """Giả lập đối tượng BoPhanTich từ TV3 để test vẽ biểu đồ."""
    def __init__(self):
        thang = pd.period_range("2023-01", "2023-12", freq="M")
        nhom_hang = [
            "Food", "Energy", "Shelter", "Apparel",
            "Transportation", "Medical", "Recreation", "Education"
        ]
        np.random.seed(42)
        
        self.du_lieu_duong = {}
        for nhom in nhom_hang:
            xu_huong = np.linspace(8.0, 2.0, 12) + np.random.normal(0, 1.5, 12)
            self.du_lieu_duong[nhom] = pd.Series(xu_huong, index=thang)
            
        self.du_lieu_cot = pd.Series(
            [4.0, 6.0, 0.0, 8.0, 5.0, 2.0, 0.0, 9.0], 
            index=nhom_hang
        )


def test_ve_bieu_do(tmp_path):
    """Kiểm tra luồng chuẩn: vẽ thành công và xuất đủ 3 file .png vào thư mục tạm."""
    mock = BoPhanTichMock()
    bo_ve = BoVeBieuDo(mock)
    
    # Ghi đè đường dẫn xuất file sang thư mục tạm của pytest (tmp_path)
    bo_ve._thu_muc_xuat = tmp_path
    
    # Thực thi các hàm vẽ
    bo_ve._kiem_tra_thu_muc()
    bo_ve._ve_h1()
    bo_ve._ve_h2()
    bo_ve._ve_h3()
    
    # Kiểm chứng 3 tệp đã được tạo ra an toàn
    assert (tmp_path / "h1_dien_bien_lam_phat.png").exists(), "Thiếu file đồ thị h1"
    assert (tmp_path / "h2_so_thang_ha_nhiet.png").exists(), "Thiếu file đồ thị h2"
    assert (tmp_path / "h3_heatmap_lam_phat.png").exists(), "Thiếu file bản đồ nhiệt h3"


def test_ve_bieu_do_ca_bien_tat_ca_bang_khong(tmp_path):
    """Ca biên: Tất cả các nhóm đều chưa hạ nhiệt (số tháng = 0)"""
    mock = BoPhanTichMock()
    
    # Ghi đè dữ liệu: ép toàn bộ số tháng hạ nhiệt về 0
    mock.du_lieu_cot.loc[:] = 0.0
    
    bo_ve = BoVeBieuDo(mock)
    bo_ve._thu_muc_xuat = tmp_path
    
    bo_ve._kiem_tra_thu_muc()
    bo_ve._ve_h2()

    assert (tmp_path / "h2_so_thang_ha_nhiet.png").exists()