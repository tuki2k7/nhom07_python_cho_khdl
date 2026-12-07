import pandas as pd
import numpy as np
from src.ha_nhiet_lam_phat.bieu_do import BoVeBieuDo

class BoPhanTichMock:
    """Giả lập đối tượng BoPhanTich từ TV3 để test vẽ biểu đồ."""
    def __init__(self):
        # 1. Dữ liệu giả cho biểu đồ đường (h1) và heatmap (h3)
        # Mô phỏng tỷ lệ lạm phát (%) của 8 nhóm hàng trong 12 tháng
        thang = pd.period_range("2023-01", "2023-12", freq="M")
        nhom_hang = [
            "Food", "Energy", "Shelter", "Apparel", 
            "Transportation", "Medical", "Recreation", "Education"
        ]
        
        np.random.seed(42)
        du_lieu = {}
        for nhom in nhom_hang:
            # Tạo xu hướng lạm phát: cao ở đầu năm, giảm dần về cuối năm, có dao động
            xu_huong = np.linspace(8.0, 2.0, 12) + np.random.normal(0, 1.5, 12)
            du_lieu[nhom] = pd.Series(xu_huong, index=thang)
            
        self.du_lieu_duong = du_lieu

        # 2. Dữ liệu giả cho biểu đồ thanh ngang (h2)
        # Số tháng liên tiếp duy trì lạm phát < 3% tính từ đỉnh
        self.du_lieu_cot = pd.Series({
            "Food": 4, 
            "Energy": 6, 
            "Shelter": 0,    # Chưa hạ nhiệt
            "Apparel": 8, 
            "Transportation": 5, 
            "Medical": 2, 
            "Recreation": 0, # Chưa hạ nhiệt
            "Education": 9
        }).sort_values()

if __name__ == "__main__":
    print("Khoi tao du lieu gia...")
    bo_phan_tich_gia = BoPhanTichMock()
    
    print("Bat dau thu nghiem ve bieu do...")
    bo_ve = BoVeBieuDo(bo_phan_tich_gia, dpi=100) # dpi=100 cho nhe khi test
    bo_ve.thuc_thi()
    
    print("Thanh cong! Kiem tra thu muc ket_qua/hinh/ nhe.")