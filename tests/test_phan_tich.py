"""Kiem thu cho khau phan tich."""

from __future__ import annotations

import math

import pandas as pd
import pytest

from ha_nhiet_lam_phat.cau_hinh import CauHinh
from ha_nhiet_lam_phat.lop_co_so import (
    BangRongError,
    LoiCauHinhError,
    ThieuCotError,
    TieuChiHaNhiet,
)
from ha_nhiet_lam_phat.phan_tich import (
    TRANG_THAI_CHUA_HA_NHIET,
    TRANG_THAI_DA_HA_NHIET,
    TRANG_THAI_KHONG_XEP_HANG,
    BoPhanTichHaNhiet,
    ChuoiChiSo,
    CotToanThieuError,
    Dinh,
    HaNhietTheoNguong,
    HaNhietTheoTyLeDinh,
    KhongDuThangError,
    KhongNhomNaoVuotNguongError,
    ThangTrungLapError,
    tong_hop,
    tra_loi_cau_hoi,
)


def tao_chuoi(gia_tri: dict[str, float]) -> ChuoiChiSo:
    """Tao ChuoiChiSo tu tu dien {"YYYY-MM": chi so}."""
    du_lieu = pd.Series(gia_tri, dtype=float)
    du_lieu.index = pd.to_datetime(du_lieu.index)
    return ChuoiChiSo("SAX", "Nhom thu", du_lieu)


def tao_chuoi_theo_muc_tang(
    muc_tang_2021: list[float],
    ma_nhom: str = "SAX",
    ten_nhom: str = "Nhom thu",
) -> ChuoiChiSo:
    """Nam 2020 chi so toan 100; tu 01/2021 chi so tinh de muc tang dung bang muc_tang_2021 (%)."""
    gia_tri: list[float] = [100.0] * 12
    for m in muc_tang_2021:
        if math.isnan(m) or math.isnan(gia_tri[-12]):
            gia_tri.append(float("nan"))
        else:
            gia_tri.append(gia_tri[-12] * (1.0 + m / 100.0))
    thang = pd.period_range("2020-01", periods=len(gia_tri), freq="M")
    return ChuoiChiSo(ma_nhom, ten_nhom, pd.Series(gia_tri, index=thang.to_timestamp()))


def tao_bang_sach_tu_cac_nhom(
    nhom_muc_tang: dict[tuple[str, str], list[float]],
    *,
    area_code: str = "0000",
    seasonal: str = "U",
    periodicity_code: str = "R",
    display_level: str = "0",
) -> pd.DataFrame:
    """Dung DataFrame 14 cot gia lap dau ra cua khau lam sach cho nhieu nhom."""
    cac_dong: list[dict[str, object]] = []
    for (ma, ten), ds_muc_tang in nhom_muc_tang.items():
        chuoi = tao_chuoi_theo_muc_tang(ds_muc_tang, ma_nhom=ma, ten_nhom=ten)
        for thang, gt in chuoi.gia_tri.items():
            cac_dong.append(
                {
                    "series_id": f"CUUR{area_code}{ma}",
                    "ngay": thang.to_timestamp(),
                    "gia_tri": gt,
                    "area_code": area_code,
                    "area_name": "U.S. city average",
                    "item_code": ma,
                    "item_name": ten,
                    "display_level": display_level,
                    "seasonal": seasonal,
                    "periodicity_code": periodicity_code,
                    "begin_year": "2020",
                    "begin_period": "M01",
                    "end_year": str(thang.year),
                    "end_period": f"M{thang.month:02d}",
                }
            )
    return pd.DataFrame(cac_dong)


def lam_sach_nhanh_du_lieu_mau(du_lieu_sau_nap: pd.DataFrame) -> pd.DataFrame:
    """Chuyen bang 16 cot sau nap tu tests/du_lieu_mau thanh bang 14 cot sach."""
    df = du_lieu_sau_nap.copy()
    for cot in df.columns:
        df[cot] = df[cot].astype(str).str.strip()
    df = df.loc[df["period"].str.match(r"^M(0[1-9]|1[0-2])$", na=False)].copy()
    df["gia_tri"] = pd.to_numeric(df["value"].replace("-", pd.NA), errors="coerce")
    df["ngay"] = pd.to_datetime(df["year"] + "-" + df["period"].str[1:] + "-01")
    cot_sach = [
        "series_id",
        "ngay",
        "gia_tri",
        "area_code",
        "area_name",
        "item_code",
        "item_name",
        "display_level",
        "seasonal",
        "periodicity_code",
        "begin_year",
        "begin_period",
        "end_year",
        "end_period",
    ]
    return df[cot_sach].reset_index(drop=True)


def test_chuoi_chi_so_dung_du_luoi_thang() -> None:
    chuoi = tao_chuoi({"2020-03": 102.0, "2020-01": 100.0})
    assert len(chuoi) == 3
    assert list(chuoi.gia_tri.index.astype(str)) == ["2020-01", "2020-02", "2020-03"]
    assert math.isnan(chuoi.gia_tri[pd.Period("2020-02", "M")])


def test_chuoi_chi_so_bang_rong() -> None:
    with pytest.raises(KhongDuThangError):
        tao_chuoi({})


def test_chuoi_chi_so_toan_gia_tri_thieu() -> None:
    with pytest.raises(KhongDuThangError):
        tao_chuoi({"2020-01": float("nan"), "2020-02": float("nan")})


def test_chuoi_chi_so_thang_trung_lap() -> None:
    du_lieu = pd.Series([100.0, 101.0], index=pd.to_datetime(["2020-01-01", "2020-01-15"]))
    with pytest.raises(ThangTrungLapError):
        ChuoiChiSo("SAX", "Nhom thu", du_lieu)


def test_tu_bang_lay_dung_nhom() -> None:
    bang = pd.DataFrame({
        "item_code": ["SAF", "SAF", "SAT"],
        "item_name": ["Food and beverages", "Food and beverages", "Transportation"],
        "ngay": pd.to_datetime(["2020-02-01", "2020-01-01", "2020-01-01"]),
        "gia_tri": [101.0, 100.0, 50.0],
    })
    chuoi = ChuoiChiSo.tu_bang(bang, "SAF")
    assert chuoi.ten_nhom == "Food and beverages"
    assert chuoi.gia_tri.tolist() == [100.0, 101.0]


def test_tu_bang_ma_khong_co() -> None:
    bang = pd.DataFrame({"item_code": ["SAF"], "item_name": ["Food"],
                         "ngay": pd.to_datetime(["2020-01-01"]), "gia_tri": [100.0]})
    with pytest.raises(KhongDuThangError):
        ChuoiChiSo.tu_bang(bang, "SAT")


# ---------- muc_tang_cung_ky ----------


def test_muc_tang_cung_ky_tinh_bang_phan_tram() -> None:
    chuoi = tao_chuoi_theo_muc_tang([3.0])  # 01/2021 la 103, 01/2020 la 100
    muc_tang = chuoi.muc_tang_cung_ky
    assert muc_tang[pd.Period("2021-01", "M")] == pytest.approx(3.0)
    assert muc_tang.iloc[:12].isna().all()  # 12 thang dau chua co cung ky de so
    assert muc_tang.index.equals(chuoi.gia_tri.index)


def test_muc_tang_cung_ky_thang_thieu_khong_lam_lech() -> None:
    # 02/2020 khong co so lieu. Neu bo thang thieu thay vi giu NaN,
    # 03/2021 se bi so voi 02/2020 thay vi 03/2020.
    chuoi = tao_chuoi({
        "2020-01": 100.0, "2020-03": 200.0,
        "2021-01": 110.0, "2021-02": 120.0, "2021-03": 210.0,
    })
    muc_tang = chuoi.muc_tang_cung_ky
    assert muc_tang[pd.Period("2021-01", "M")] == pytest.approx(10.0)
    assert math.isnan(muc_tang[pd.Period("2021-02", "M")])
    assert muc_tang[pd.Period("2021-03", "M")] == pytest.approx(5.0)


def test_muc_tang_cung_ky_gia_giam_ra_so_am() -> None:
    chuoi = tao_chuoi_theo_muc_tang([-2.0])
    assert chuoi.muc_tang_cung_ky[pd.Period("2021-01", "M")] == pytest.approx(-2.0)


# ---------- dinh ----------


def test_dinh_lay_thang_cao_nhat_trong_cua_so() -> None:
    # 05/2021 cao hon (9%) nhung nam ngoai cua so nen khong duoc chon
    chuoi = tao_chuoi_theo_muc_tang([1.0, 2.0, 5.0, 3.0, 9.0])
    ket_qua = chuoi.dinh("2021-01", "2021-04")
    assert ket_qua.thang == pd.Period("2021-03", "M")
    assert ket_qua.muc_tang == pytest.approx(5.0)


def test_dinh_tinh_ca_hai_dau_cua_so() -> None:
    chuoi = tao_chuoi_theo_muc_tang([1.0, 2.0, 7.0])
    assert chuoi.dinh("2021-01", "2021-03").thang == pd.Period("2021-03", "M")


def test_dinh_bang_nhau_lay_thang_som_nhat() -> None:
    chuoi = tao_chuoi_theo_muc_tang([4.0, 6.0, 6.0, 2.0])
    assert chuoi.dinh("2021-01", "2021-04").thang == pd.Period("2021-02", "M")


def test_dinh_bo_qua_thang_thieu() -> None:
    chuoi = tao_chuoi_theo_muc_tang([3.0, float("nan"), 4.0])
    ket_qua = chuoi.dinh("2021-01", "2021-03")
    assert ket_qua.thang == pd.Period("2021-03", "M")
    assert ket_qua.muc_tang == pytest.approx(4.0)


def test_dinh_cua_so_khong_co_muc_tang() -> None:
    chuoi = tao_chuoi_theo_muc_tang([3.0])
    with pytest.raises(KhongDuThangError):
        chuoi.dinh("2020-01", "2020-12")  # nam dau: chua co cung ky
    with pytest.raises(KhongDuThangError):
        chuoi.dinh("2030-01", "2030-12")  # nam ngoai du lieu


# ---------- TieuChiHaNhiet ----------


def test_ha_nhiet_theo_nguong_lay_thang_dau_chuoi_sau_dinh() -> None:
    # 01..03/2021 < 3% nhung truoc dinh (04/2021 = 6%) -> bo qua.
    # Sau dinh: 06, 07, 08/2021 < 3% -> moc la thang dau chuoi (2021-06).
    chuoi = tao_chuoi_theo_muc_tang([1.0, 1.0, 1.0, 6.0, 4.0, 2.5, 2.0, 1.5])
    dinh = chuoi.dinh("2021-01", "2021-12")
    tc = HaNhietTheoNguong(nguong=3.0, so_thang_lien_tiep=3)
    assert isinstance(tc, TieuChiHaNhiet)
    assert tc.vuot_nguong(dinh) is True
    moc = tc.thang_ha_nhiet(chuoi, dinh)
    assert moc == pd.Period("2021-06", "M")
    assert (moc - dinh.thang).n == 2
    assert tc.co_tang_lai(chuoi, dinh, moc) is None


def test_ha_nhiet_theo_nguong_bien_3_phan_tram_va_tang_lai() -> None:
    # 04/2021 = 3.0% (khong < 3%) lam dut chuoi; 05..07 < 3% -> moc 2021-05;
    # 08/2021 = 3.0% tinh la tang lai tu 3%.
    chuoi = tao_chuoi_theo_muc_tang([5.0, 2.9, 2.8, 3.0, 2.5, 2.0, 1.9, 3.0])
    dinh = chuoi.dinh("2021-01", "2021-12")
    tc = HaNhietTheoNguong(nguong=3.0, so_thang_lien_tiep=3)
    moc = tc.thang_ha_nhiet(chuoi, dinh)
    assert moc == pd.Period("2021-05", "M")
    assert tc.co_tang_lai(chuoi, dinh, moc) == pd.Period("2021-08", "M")


def test_ha_nhiet_theo_nguong_thang_thieu_lam_dut_chuoi() -> None:
    chuoi = tao_chuoi_theo_muc_tang([6.0, 2.0, 2.0, float("nan"), 2.0, 2.0])
    dinh = chuoi.dinh("2021-01", "2021-12")
    tc = HaNhietTheoNguong(nguong=3.0, so_thang_lien_tiep=3)
    assert tc.thang_ha_nhiet(chuoi, dinh) is None


def test_ha_nhiet_theo_nguong_ca_dinh_duoi_nguong() -> None:
    chuoi = tao_chuoi_theo_muc_tang([2.1, 1.5, 1.2, 1.0])
    dinh = chuoi.dinh("2021-01", "2021-12")
    tc = HaNhietTheoNguong(nguong=3.0, so_thang_lien_tiep=3)
    assert tc.vuot_nguong(dinh) is False
    assert tc.thang_ha_nhiet(chuoi, dinh) is None


def test_ha_nhiet_theo_nguong_ca_dinh_dung_bang_nguong() -> None:
    chuoi = tao_chuoi_theo_muc_tang([3.0, 2.0, 2.0, 2.0])
    dinh = chuoi.dinh("2021-01", "2021-12")
    tc = HaNhietTheoNguong(nguong=3.0, so_thang_lien_tiep=3)
    assert tc.vuot_nguong(dinh) is True
    assert tc.thang_ha_nhiet(chuoi, dinh) == pd.Period("2021-02", "M")


def test_ha_nhiet_theo_ty_le_dinh_va_bien_50_phan_tram() -> None:
    # Dinh 8.0% -> 50% dinh = 4.0%. 03..05 <= 4.0% -> moc 2021-03; 06 = 4.1% -> tang lai.
    chuoi = tao_chuoi_theo_muc_tang([8.0, 4.5, 4.0, 3.5, 3.0, 4.1])
    dinh = chuoi.dinh("2021-01", "2021-12")
    tc = HaNhietTheoTyLeDinh(ty_le_dinh=0.5, so_thang_lien_tiep=3)
    assert isinstance(tc, TieuChiHaNhiet)
    assert tc.vuot_nguong(dinh) is True
    moc = tc.thang_ha_nhiet(chuoi, dinh)
    assert moc == pd.Period("2021-03", "M")
    assert tc.co_tang_lai(chuoi, dinh, moc) == pd.Period("2021-06", "M")


def test_tieu_chi_tham_so_sai_va_dinh_am() -> None:
    tc = HaNhietTheoTyLeDinh(ty_le_dinh=0.5, so_thang_lien_tiep=3)
    assert tc.vuot_nguong(Dinh(pd.Period("2021-01", "M"), -1.0)) is False

    with pytest.raises(LoiCauHinhError):
        HaNhietTheoNguong(nguong=3.0, so_thang_lien_tiep=0)
    with pytest.raises(LoiCauHinhError):
        HaNhietTheoTyLeDinh(ty_le_dinh=1.0, so_thang_lien_tiep=3)
    with pytest.raises(LoiCauHinhError):
        HaNhietTheoTyLeDinh(ty_le_dinh=0.5, so_thang_lien_tiep=0)


# ---------- BoPhanTichHaNhiet, tong_hop, tra_loi_cau_hoi ----------


def test_bo_phan_tich_loc_pham_vi_va_ngoai_le_bien(cau_hinh_du_an: CauHinh) -> None:
    with pytest.raises(BangRongError):
        BoPhanTichHaNhiet(pd.DataFrame(), cau_hinh_du_an)

    df_thieu_cot = pd.DataFrame({"item_code": ["SAM"], "gia_tri": [100.0]})
    with pytest.raises(ThieuCotError):
        BoPhanTichHaNhiet(df_thieu_cot, cau_hinh_du_an)

    df_hop_le = tao_bang_sach_tu_cac_nhom({("SAM", "Medical care"): [6.0, 2.0, 2.0, 2.0]})
    df_toan_nan = df_hop_le.copy()
    df_toan_nan["gia_tri"] = float("nan")
    with pytest.raises(CotToanThieuError):
        BoPhanTichHaNhiet(df_toan_nan, cau_hinh_du_an)

    df_loai_het = pd.concat(
        [
            tao_bang_sach_tu_cac_nhom({("SA0", "All items"): [6.0, 2.0, 2.0, 2.0]}),
            tao_bang_sach_tu_cac_nhom(
                {("SAM", "Medical care"): [6.0, 2.0, 2.0, 2.0]}, seasonal="S"
            ),
            tao_bang_sach_tu_cac_nhom(
                {("SAM", "Medical care"): [6.0, 2.0, 2.0, 2.0]}, area_code="S12A"
            ),
            tao_bang_sach_tu_cac_nhom(
                {("SAM", "Medical care"): [6.0, 2.0, 2.0, 2.0]}, display_level="1"
            ),
        ],
        ignore_index=True,
    )
    with pytest.raises(BangRongError):
        BoPhanTichHaNhiet(df_loai_het, cau_hinh_du_an)


def test_tong_hop_bang_rong_thieu_cot_va_cot_theo_sai() -> None:
    with pytest.raises(BangRongError):
        tong_hop(pd.DataFrame(), ["item_code"])

    df_hop_le = tao_bang_sach_tu_cac_nhom({("SAM", "Medical care"): [6.0, 2.0, 2.0, 2.0]})
    with pytest.raises(ThieuCotError):
        tong_hop(df_hop_le, ["cot_khong_ton_tai"])
    with pytest.raises(ThieuCotError):
        tong_hop(df_hop_le, [])

    df_toan_nan = df_hop_le.copy()
    df_toan_nan["gia_tri"] = float("nan")
    with pytest.raises(CotToanThieuError):
        tong_hop(df_toan_nan, ["item_code"])


def test_tong_hop_theo_cot_khac() -> None:
    df = pd.concat(
        [
            tao_bang_sach_tu_cac_nhom({("SAM", "Medical care"): [6.0, 2.0, 2.0, 2.0]}),
            tao_bang_sach_tu_cac_nhom(
                {("SAM", "Medical care"): [5.0, 3.0, 2.0, 2.0]}, seasonal="S"
            ),
        ],
        ignore_index=True,
    )
    kq = tong_hop(df, ["seasonal"])
    assert set(kq["seasonal"]) == {"S", "U"}
    assert {"so_quan_sat", "so_thieu", "trung_binh", "trung_vi"}.issubset(kq.columns)


def test_tra_loi_cau_hoi_khong_nhom_nao_vuot_nguong() -> None:
    df = tao_bang_sach_tu_cac_nhom(
        {
            ("SAE", "Education"): [2.0, 1.5, 1.0, 1.0],
            ("SAM", "Medical"): [2.5, 2.0, 1.5, 1.0],
        }
    )
    with pytest.raises(KhongNhomNaoVuotNguongError):
        tra_loi_cau_hoi(df)


def test_tong_hop_va_tra_loi_cau_hoi_dong_hang_chua_ha_nhiet_tang_lai(
    cau_hinh_du_an: CauHinh,
) -> None:
    # SAA (+2, khong tang lai), SAB (+2 dong hang, tang lai),
    # SAC (chua, >= 5), SAD (chua, >= 4 -> dong hang voi SAC, min = 4),
    # SAE (dinh 2.0% < 3% -> khong xep hang).
    df = tao_bang_sach_tu_cac_nhom(
        {
            ("SAA", "Alpha"): [6.0, 4.0, 2.0, 2.0, 2.0, 2.5],
            ("SAB", "Beta"): [7.0, 4.0, 2.0, 2.0, 2.0, 3.5],
            ("SAC", "Gamma"): [8.0, 6.0, 5.0, 4.0, 3.5, 3.2],
            ("SAD", "Delta"): [5.0, 9.0, 6.0, 5.0, 4.0, 3.5],
            ("SAE", "Epsilon"): [2.0, 1.8, 1.5, 1.2, 1.0, 1.0],
        }
    )
    df_nhieu = pd.concat(
        [
            df,
            tao_bang_sach_tu_cac_nhom({("SA0", "All items"): [9.0, 5.0, 2.0, 2.0, 2.0, 2.0]}),
            tao_bang_sach_tu_cac_nhom(
                {("SAF1", "Food sub"): [9.0, 5.0, 2.0, 2.0, 2.0, 2.0]}, display_level="1"
            ),
        ],
        ignore_index=True,
    )

    b1 = tong_hop(df_nhieu, ["item_code"])
    assert b1["item_code"].tolist() == ["SAA", "SAB", "SAC", "SAD", "SAE"]
    assert b1["trang_thai"].tolist() == [
        TRANG_THAI_DA_HA_NHIET,
        TRANG_THAI_DA_HA_NHIET,
        TRANG_THAI_CHUA_HA_NHIET,
        TRANG_THAI_CHUA_HA_NHIET,
        TRANG_THAI_KHONG_XEP_HANG,
    ]
    assert b1.loc[b1["item_code"] == "SAA", "co_tang_lai"].iloc[0] == False  # noqa: E712
    assert b1.loc[b1["item_code"] == "SAB", "co_tang_lai"].iloc[0] == True  # noqa: E712
    assert b1.loc[b1["item_code"] == "SAC", "so_thang_toi_thieu"].iloc[0] == 5
    assert b1.loc[b1["item_code"] == "SAD", "so_thang_toi_thieu"].iloc[0] == 4

    ket_qua = tra_loi_cau_hoi(df_nhieu)
    assert ket_qua == {
        "nhom_nhanh_nhat": "Alpha; Beta",
        "so_thang_nhanh_nhat": 2,
        "nhom_cham_nhat": "Gamma; Delta",
        "so_thang_toi_thieu_cham_nhat": 4,
        "nhom_cham_nhat_da_ha_nhiet": "Alpha; Beta",
        "so_thang_cham_nhat_da_ha_nhiet": 2,
        "so_nhom_xep_hang": 4,
        "so_nhom_chua_ha_nhiet": 2,
        "so_nhom_tang_lai": 1,
        "thang_cuoi_du_lieu": "2021-06",
    }

    cac_bang = BoPhanTichHaNhiet(df_nhieu, cau_hinh_du_an).tat_ca_bang()
    assert set(cac_bang.keys()) == {"b1", "b2", "b3"}
    assert len(cac_bang["b3"]) == 6
    assert int(cac_bang["b3"]["la_kich_ban_chinh"].sum()) == 1


def test_tra_loi_cau_hoi_tat_ca_da_ha_nhiet_va_tat_ca_chua_ha_nhiet() -> None:
    df_xong_het = tao_bang_sach_tu_cac_nhom(
        {
            ("SAA", "Alpha"): [6.0, 2.0, 2.0, 2.0, 2.0],
            ("SAB", "Beta"): [6.0, 4.0, 2.0, 2.0, 2.0],
        }
    )
    kq_xong = tra_loi_cau_hoi(df_xong_het)
    assert kq_xong["so_nhom_chua_ha_nhiet"] == 0
    assert kq_xong["nhom_nhanh_nhat"] == "Alpha"
    assert kq_xong["nhom_cham_nhat"] == "Beta"
    assert kq_xong["so_thang_toi_thieu_cham_nhat"] == 2

    df_chua_het = tao_bang_sach_tu_cac_nhom(
        {
            ("SAA", "Alpha"): [6.0, 5.0, 4.0, 3.5],
            ("SAB", "Beta"): [4.0, 7.0, 5.0, 4.0],
        }
    )
    kq_chua = tra_loi_cau_hoi(df_chua_het)
    assert kq_chua["nhom_nhanh_nhat"] is None
    assert kq_chua["so_thang_nhanh_nhat"] is None
    assert kq_chua["nhom_cham_nhat"] == "Alpha; Beta"
    assert kq_chua["so_thang_toi_thieu_cham_nhat"] == 2


def test_tra_loi_cau_hoi_va_tong_hop_tren_du_lieu_mau_bls(
    du_lieu_sau_nap: pd.DataFrame,
    cau_hinh_du_an: CauHinh,
) -> None:
    """Kiem chung pipeline phan tich tren bo du lieu mau BLS (SAE, SAH, SAM; loai SA0)."""
    bang_sach = lam_sach_nhanh_du_lieu_mau(du_lieu_sau_nap)
    bo_pt = BoPhanTichHaNhiet(bang_sach, cau_hinh_du_an)

    assert len(bo_pt) == 3
    assert set(bo_pt.cac_chuoi.keys()) == {"SAE", "SAH", "SAM"}
    assert "BoPhanTichHaNhiet" in repr(bo_pt)

    b1 = tong_hop(bang_sach, ["item_code", "item_name"]).set_index("item_code")
    assert b1.loc["SAM", "trang_thai"] == TRANG_THAI_DA_HA_NHIET
    assert b1.loc["SAM", "so_thang_ha_nhiet"] == 5
    assert b1.loc["SAM", "co_tang_lai"] == True  # noqa: E712
    assert b1.loc["SAH", "trang_thai"] == TRANG_THAI_CHUA_HA_NHIET
    assert b1.loc["SAH", "so_thang_toi_thieu"] == 44
    assert b1.loc["SAE", "trang_thai"] == TRANG_THAI_KHONG_XEP_HANG

    cac_bang = bo_pt.tat_ca_bang()
    b2 = cac_bang["b2"]
    thang_thieu = b2.loc[(b2["item_code"] == "SAM") & (b2["thang"] == "2025-10")]
    assert len(thang_thieu) == 1
    assert thang_thieu["gia_tri"].isna().all()
    assert thang_thieu["muc_tang_cung_ky"].isna().all()

    b3 = cac_bang["b3"].set_index("kich_ban")
    assert b3.loc["< 2% (3 thang)", "SAE"] == "1"
    assert b3.loc["< 2% (3 thang)", "SAM"] == "6"
    assert b3.loc["< 4% (3 thang)", "SAM"] == "3"
    assert b3.loc["< 4% (3 thang)", "SAH"] == "24"
    assert b3.loc["<= 50% dinh (3 thang)", "SAM"] == "5"
    assert b3.loc["<= 50% dinh (3 thang)", "SAH"] == "22"

    ket_qua = tra_loi_cau_hoi(bang_sach)
    assert ket_qua == {
        "nhom_nhanh_nhat": "Medical care",
        "so_thang_nhanh_nhat": 5,
        "nhom_cham_nhat": "Housing",
        "so_thang_toi_thieu_cham_nhat": 44,
        "nhom_cham_nhat_da_ha_nhiet": "Medical care",
        "so_thang_cham_nhat_da_ha_nhiet": 5,
        "so_nhom_xep_hang": 2,
        "so_nhom_chua_ha_nhiet": 1,
        "so_nhom_tang_lai": 1,
        "thang_cuoi_du_lieu": "2026-09",
    }

