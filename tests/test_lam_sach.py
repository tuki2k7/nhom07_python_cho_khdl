from pathlib import Path

import pandas as pd
import pytest

from ha_nhiet_lam_phat.lam_sach import (
    BienBanLamSach,
    BoLamSach,
    LoiCotToanThieu,
    LoiDuLieuRong,
    LoiKieuDuLieu,
    LoiThieuCot,
)

THU_MUC_MAU = Path(__file__).parent / "du_lieu_mau"


def _tao_du_lieu_mau() -> pd.DataFrame:
    """Tạo bảng dữ liệu mẫu nhỏ đã biết trước kết quả để phục vụ kiểm thử."""
    return pd.DataFrame(
        {
            "series_id": ["  CUSR0000SA0  "] * 3,
            "year": ["2022"] * 3,
            "period": ["M01", "M02", "M13"],
            "value": [" 281.148 ", " - ", " 285.000 "],
            "item_code": ["SA0"] * 3,
            "item_name": ["All items"] * 3,
        }
    )


def _bang_toi_thieu(**ghi_de: list) -> pd.DataFrame:
    """Tạo bảng một dòng hợp lệ gồm đúng các cột bắt buộc, cho phép ghi đè từng cột."""
    cot = {
        "series_id": ["A"],
        "year": ["2022"],
        "period": ["M01"],
        "value": ["1.0"],
        "item_code": ["SA0"],
    }
    cot.update(ghi_de)
    return pd.DataFrame(cot)


def _kiem_tra_bat_bien_so_dong(bien_ban: BienBanLamSach) -> None:
    """Khẳng định số dòng vào bằng số dòng ra cộng các dòng bị loại."""
    assert bien_ban.so_dong_vao == (
        bien_ban.so_dong_ra + bien_ban.ban_ghi_trung + bien_ban.loai_ky_khong_phai_thang
    )


def test_lam_sach_truong_hop_thuong() -> None:
    """Kiểm tra làm sạch cơ bản: cắt khoảng trắng, loại kỳ M13, '-' thành NaN, đủ 14 cột."""
    bang_sach, bien_ban = BoLamSach().lam_sach(_tao_du_lieu_mau())

    assert len(bang_sach) == 2
    assert list(bang_sach.columns) == BoLamSach.COT_DAU_RA
    assert (bang_sach["series_id"] == "CUSR0000SA0").all()
    assert list(bang_sach["ngay"]) == [
        pd.Timestamp("2022-01-01"),
        pd.Timestamp("2022-02-01"),
    ]
    assert bien_ban.gia_tri_thieu == 1
    assert bien_ban.loai_ky_khong_phai_thang == 1
    assert pd.isna(bang_sach.loc[1, "gia_tri"])
    assert bang_sach.loc[0, "gia_tri"] == pytest.approx(281.148)
    _kiem_tra_bat_bien_so_dong(bien_ban)


def test_lam_sach_chay_hai_lan_va_khong_sua_dau_vao() -> None:
    """Kiểm tra chạy hai lần cho cùng kết quả và bảng đầu vào không bị thay đổi."""
    bo_lam_sach = BoLamSach()
    df_goc = _tao_du_lieu_mau()
    ban_sao = df_goc.copy()

    kq_lan_1, bb_lan_1 = bo_lam_sach.lam_sach(df_goc)
    kq_lan_2, bb_lan_2 = bo_lam_sach.lam_sach(df_goc)

    pd.testing.assert_frame_equal(kq_lan_1, kq_lan_2)
    pd.testing.assert_frame_equal(df_goc, ban_sao)
    assert bb_lan_1.thong_ke_lam_sach == bb_lan_2.thong_ke_lam_sach


def test_lam_sach_loai_ban_ghi_trung() -> None:
    """Kiểm tra dòng trùng (sau khi cắt khoảng trắng) bị loại và được đếm đúng."""
    df = pd.concat(
        [_bang_toi_thieu(series_id=["  A  "]), _bang_toi_thieu(series_id=["A"])],
        ignore_index=True,
    )
    bang_sach, bien_ban = BoLamSach().lam_sach(df)

    assert len(bang_sach) == 1
    assert bien_ban.ban_ghi_trung == 1
    _kiem_tra_bat_bien_so_dong(bien_ban)


def test_lam_sach_chuan_hoa_cu_item() -> None:
    """Kiểm tra ánh xạ và chuẩn hóa tên mặt hàng theo bảng danh mục cu.item."""
    df = pd.DataFrame(
        {
            "series_id": ["CUUR0000SA0L5"] * 2,
            "year": ["2023"] * 2,
            "period": ["M01", "M02"],
            "value": ["100.0", "101.0"],
            "item_code": ["SA0L5"] * 2,
            "item_name": ["Baby food,  and formula", "Baby food and formula"],
        }
    )
    bang_item = pd.DataFrame(
        {"item_code": ["SA0L5"], "item_name": ["Formula and baby food"]}
    )

    bang_sach, bien_ban = BoLamSach().lam_sach(df, bang_item=bang_item)

    assert list(bang_sach["item_name"].unique()) == ["Formula and baby food"]
    assert bien_ban.danh_muc_chuan_hoa == 2


def test_lam_sach_dau_vao_none() -> None:
    """Kiểm tra truyền None phát ra ngoại lệ LoiDuLieuRong."""
    with pytest.raises(LoiDuLieuRong):
        BoLamSach().lam_sach(None)


def test_lam_sach_bang_rong() -> None:
    """Kiểm tra truyền DataFrame rỗng phát ra ngoại lệ LoiDuLieuRong."""
    with pytest.raises(LoiDuLieuRong):
        BoLamSach().lam_sach(pd.DataFrame())


def test_lam_sach_thieu_cot_bat_buoc() -> None:
    """Kiểm tra thiếu cột bắt buộc phát ra ngoại lệ LoiThieuCot."""
    df_thieu_cot = _bang_toi_thieu().drop(columns="item_code")
    with pytest.raises(LoiThieuCot):
        BoLamSach().lam_sach(df_thieu_cot)


def test_lam_sach_cot_toan_none() -> None:
    """Kiểm tra cột toàn None phát ra ngoại lệ LoiCotToanThieu."""
    df_toan_none = _bang_toi_thieu(value=[None])
    with pytest.raises(LoiCotToanThieu):
        BoLamSach().lam_sach(df_toan_none)


def test_lam_sach_cot_toan_gach_ngang() -> None:
    """Kiểm tra cột toàn dấu '-' phát ra ngoại lệ LoiCotToanThieu."""
    df_toan_gach = _bang_toi_thieu(value=["-"])
    with pytest.raises(LoiCotToanThieu):
        BoLamSach().lam_sach(df_toan_gach)


def test_lam_sach_loi_kieu_du_lieu() -> None:
    """Kiểm tra giá trị không ép được sang số phát ra ngoại lệ LoiKieuDuLieu."""
    df_sai_kieu = _bang_toi_thieu(value=["loi_so"])
    with pytest.raises(LoiKieuDuLieu):
        BoLamSach().lam_sach(df_sai_kieu)


def test_lam_sach_tep_mau_bls() -> None:
    """Kiểm tra chạy làm sạch trên tệp mẫu trong tests/du_lieu_mau."""
    df_mau = pd.read_csv(THU_MUC_MAU / "cu.data.0.Current", sep="\t", dtype=str)
    df_mau.columns = df_mau.columns.str.strip()
    df_mau["item_code"] = df_mau["series_id"].str.strip().str[8:]

    bang_item = pd.read_csv(THU_MUC_MAU / "cu.item", sep="\t", dtype=str)
    bang_item.columns = bang_item.columns.str.strip()

    bang_sach, bien_ban = BoLamSach().lam_sach(df_mau, bang_item=bang_item)

    assert len(bang_sach) > 0
    assert bang_sach["ngay"].notna().all()
    _kiem_tra_bat_bien_so_dong(bien_ban)