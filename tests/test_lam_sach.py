import pandas as pd
import pytest

from ha_nhiet_lam_phat.cau_hinh import CauHinh
from ha_nhiet_lam_phat.lam_sach import (
    BoLamSach,
    LoiDuLieuRong,
    LoiKieuDuLieu,
    LoiThieuCot,
    lam_sach,
    thong_ke_lam_sach,
)
from ha_nhiet_lam_phat.lop_co_so import LoiCauHinhError


def tao_bang_16_cot_mau() -> pd.DataFrame:
    """Tạo bảng dữ liệu mẫu 16 cột để kiểm thử các trường hợp phổ biến."""
    return pd.DataFrame(
        {
            "series_id": [
                "  CUSR0000SA0  ",
                "  CUSR0000SA0  ",
                "CUUR0000SA0L5",
                "  CUSR0000SA0  ",
            ],
            "year": ["2024", "2024", "2024", "2024"],
            "period": ["M01", "M01", "M02", "M13"],
            "value": [" 100.5 ", " 999.0 ", " - ", " 102.0 "],
            "area_code": ["0000", "0000", "0000", "0000"],
            "item_code": ["SA0", "SA0", "SA0L5", "SA0"],
            "seasonal": ["S", "S", "U", "S"],
            "periodicity_code": ["R", "R", "R", "R"],
            "series_title": [
                "All items in U.S. city average",
                "All items in U.S. city average",
                "Baby Food and Formula in U.S. city average",
                "All items in U.S. city average",
            ],
            "begin_year": ["1913", "1913", "1980", "1913"],
            "begin_period": ["M01", "M01", "M01", "M01"],
            "end_year": ["2024", "2024", "2024", "2024"],
            "end_period": ["M12", "M12", "M12", "M12"],
            "item_name": [
                "All items",
                "All items",
                "Baby food and formula",
                "All items",
            ],
            "display_level": ["0", "0", "2", "0"],
            "area_name": [
                "U.S. city average",
                "U.S. city average",
                "U.S. city average",
                "U.S. city average",
            ],
        }
    )


def test_lam_sach_tra_ve_14_cot_va_khong_sua_df_goc() -> None:
    df_goc = tao_bang_16_cot_mau()
    df_ban_sao = df_goc.copy(deep=True)

    ket_qua = lam_sach(df_goc)

    pd.testing.assert_frame_equal(df_goc, df_ban_sao)
    assert isinstance(ket_qua, pd.DataFrame)
    assert len(ket_qua.columns) == 14
    assert "year" not in ket_qua.columns
    assert "period" not in ket_qua.columns
    assert "series_title" not in ket_qua.columns


def test_lam_sach_loi_khi_thieu_cot_hoac_rong() -> None:
    with pytest.raises(LoiDuLieuRong):
        lam_sach(pd.DataFrame())

    with pytest.raises(LoiThieuCot):
        lam_sach(pd.DataFrame({"series_id": ["A"]}))


def test_lam_sach_dung_gia_tri() -> None:
    ket_qua = lam_sach(tao_bang_16_cot_mau())

    assert len(ket_qua) == 2  # bo 1 dong trung va 1 dong M13
    assert ket_qua["series_id"].tolist() == ["CUSR0000SA0", "CUUR0000SA0L5"]
    assert ket_qua.loc[0, "gia_tri"] == 100.5  # giu dong dau tien
    assert pd.isna(ket_qua.loc[1, "gia_tri"])  # "-" thanh NaN
    assert ket_qua["ngay"].tolist() == [
        pd.Timestamp("2024-01-01"),
        pd.Timestamp("2024-02-01"),
    ]
    for cot in ("begin_year", "end_year", "display_level"):
        assert str(ket_qua[cot].dtype) == "Int64"


def test_thong_ke_lam_sach_bat_bien_so_voi_tinh_tay() -> None:
    truoc = tao_bang_16_cot_mau()
    sau = lam_sach(truoc)

    thong_ke = thong_ke_lam_sach(truoc, sau)

    assert set(thong_ke.keys()) == {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }
    assert thong_ke == {
        "gia_tri_thieu": 1,
        "ban_ghi_trung": 1,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 1,
    }


def test_thong_ke_lam_sach_loi_kieu_du_lieu() -> None:
    truoc = tao_bang_16_cot_mau()
    truoc.loc[0, "value"] = "khong_phai_so"

    with pytest.raises(LoiKieuDuLieu):
        lam_sach(truoc)

    thong_ke = thong_ke_lam_sach(truoc, pd.DataFrame())
    assert thong_ke["kieu_sai"] == 1


def test_lam_sach_noi_voi_du_lieu_sau_nap(du_lieu_sau_nap: pd.DataFrame) -> None:
    ket_qua = lam_sach(du_lieu_sau_nap)
    thong_ke = thong_ke_lam_sach(du_lieu_sau_nap, ket_qua)

    assert len(ket_qua) > 0
    assert len(ket_qua.columns) == 14
    assert thong_ke["gia_tri_thieu"] >= 0
    assert thong_ke["ban_ghi_trung"] >= 0


def test_bo_lam_sach_doc_cau_hinh_va_ky_hieu_thieu() -> None:
    df_mau = tao_bang_16_cot_mau()
    bo_mac_dinh = BoLamSach(CauHinh.tu_tep())
    df_sach, bien_ban = bo_mac_dinh.lam_sach_kem_bien_ban(df_mau)
    assert bo_mac_dinh.ky_hieu_thieu_ds == ["-"]
    assert len(df_sach) == 2
    assert bien_ban.gia_tri_thieu == 1

    df_tuy_bien = df_mau.copy()
    df_tuy_bien.loc[2, "value"] = " N/A "
    bo_tuy_bien = BoLamSach({"lam_sach": {"ky_hieu_thieu": ["-", "N/A"]}})
    _, bien_ban_tb = bo_tuy_bien.lam_sach_kem_bien_ban(df_tuy_bien)
    assert bien_ban_tb.gia_tri_thieu == 1

    class _CauHinhThieuMuc:
        def __getitem__(self, khoa: str) -> object:
            raise LoiCauHinhError(khoa)

    bo_du_phong = BoLamSach(_CauHinhThieuMuc())
    assert bo_du_phong.ky_hieu_thieu_ds == ["-"]
