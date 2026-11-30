"""Kiem thu cho khau phan tich."""

from __future__ import annotations

import math

import pandas as pd
import pytest

from ha_nhiet_lam_phat.phan_tich import ChuoiChiSo, KhongDuThangError, ThangTrungLapError


def tao_chuoi(gia_tri: dict[str, float]) -> ChuoiChiSo:
    """Tao ChuoiChiSo tu tu dien {"YYYY-MM": chi so}."""
    du_lieu = pd.Series(gia_tri, dtype=float)
    du_lieu.index = pd.to_datetime(du_lieu.index)
    return ChuoiChiSo("SAX", "Nhom thu", du_lieu)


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
