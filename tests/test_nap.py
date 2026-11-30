"""Kiem thu don vi cho mo-dun cau_hinh.py va nap.py (TV1)."""

from __future__ import annotations

import shutil
from pathlib import Path

import pandas as pd
import pytest

from ha_nhiet_lam_phat.cau_hinh import CauHinh
from ha_nhiet_lam_phat.lop_co_so import (
    BangRongError,
    KhoaTrungError,
    LoiCauHinhError,
    ThieuCotError,
    ThieuTepError,
)
from ha_nhiet_lam_phat.nap import BangBlsChinh, BangBlsTraCuu, nap_du_lieu


def _chep_du_lieu_mau(nguon: Path, dich: Path) -> Path:
    """Chep 4 tep mau vao thu muc tam de thu nghiem cac ca bien."""
    for tep in nguon.iterdir():
        if tep.is_file():
            shutil.copy2(tep, dich / tep.name)
    return dich


def test_nap_du_lieu_du_16_cot_va_kieu_chuoi(
    du_lieu_sau_nap: pd.DataFrame,
    cau_hinh_du_an: CauHinh,
) -> None:
    """Kiem tra bang sau nap co dung 16 cot theo thu tu va deu o kieu chuoi."""
    assert list(du_lieu_sau_nap.columns) == cau_hinh_du_an.cot_sau_ghep
    assert len(du_lieu_sau_nap.columns) == 16
    for cot in du_lieu_sau_nap.columns:
        assert pd.api.types.is_string_dtype(du_lieu_sau_nap[cot])


def test_nap_du_lieu_ghep_khong_doi_so_dong(
    thu_muc_du_lieu_mau: Path,
    du_lieu_sau_nap: pd.DataFrame,
) -> None:
    """Kiem tra so dong sau khi ghep 4 bang bang dung so dong bang chinh."""
    df_goc = pd.read_csv(
        thu_muc_du_lieu_mau / "cu.data.0.Current",
        sep="\t",
        dtype=str,
    )
    assert len(du_lieu_sau_nap) == len(df_goc)
    assert len(du_lieu_sau_nap) > 0


def test_nap_du_lieu_khong_cat_khoang_trang_va_giu_dau_gach(
    du_lieu_sau_nap: pd.DataFrame,
) -> None:
    """Kiem tra hop dong khau nap: giu nguyen khoang trang va ky hieu '-'."""
    assert du_lieu_sau_nap["series_id"].str.endswith(" ").any()
    assert (du_lieu_sau_nap["value"].str.strip() == "-").any()
    assert du_lieu_sau_nap["area_code"].str.strip().eq("0000").any()


def test_nap_du_lieu_thieu_tep(tmp_path: Path) -> None:
    """Phat ThieuTepError khi thu muc khong co tep so lieu chinh."""
    with pytest.raises(ThieuTepError):
        nap_du_lieu(tmp_path)


def test_nap_du_lieu_bang_rong(
    thu_muc_du_lieu_mau: Path,
    tmp_path: Path,
) -> None:
    """Phat BangRongError khi tep so lieu chinh chi co dong tieu de."""
    thu_muc = _chep_du_lieu_mau(thu_muc_du_lieu_mau, tmp_path)
    (thu_muc / "cu.data.0.Current").write_text(
        "series_id\tyear\tperiod\tvalue\tfootnote_codes\n",
        encoding="utf-8",
    )
    with pytest.raises(BangRongError):
        nap_du_lieu(thu_muc)


def test_nap_du_lieu_thieu_cot(
    thu_muc_du_lieu_mau: Path,
    tmp_path: Path,
) -> None:
    """Phat ThieuCotError khi tep so lieu chinh thieu cot bat buoc 'value'."""
    thu_muc = _chep_du_lieu_mau(thu_muc_du_lieu_mau, tmp_path)
    (thu_muc / "cu.data.0.Current").write_text(
        "series_id\tyear\tperiod\nCUUR0000SAM\t2024\tM01\n",
        encoding="utf-8",
    )
    with pytest.raises(ThieuCotError):
        nap_du_lieu(thu_muc)


def test_nap_du_lieu_khoa_tra_cuu_trung(
    thu_muc_du_lieu_mau: Path,
    tmp_path: Path,
) -> None:
    """Phat KhoaTrungError khi bang tra cuu cu.area co area_code bi trung."""
    thu_muc = _chep_du_lieu_mau(thu_muc_du_lieu_mau, tmp_path)
    (thu_muc / "cu.area").write_text(
        "area_code\tarea_name\n0000\tU.S. city average\n0000\tTrung lap\n",
        encoding="utf-8",
    )
    with pytest.raises(KhoaTrungError):
        nap_du_lieu(thu_muc)


def test_bang_bls_phuong_thuc_dac_biet(thu_muc_du_lieu_mau: Path) -> None:
    """Kiem tra __repr__, __len__ va @property cua hai lop con NguonDuLieu."""
    bang_chinh = BangBlsChinh(
        duong_dan=thu_muc_du_lieu_mau / "cu.data.0.Current",
        cot_giu=["series_id", "year", "period", "value"],
    )
    df_chinh = bang_chinh.doc()
    assert len(bang_chinh) == len(df_chinh)
    assert "BangBlsChinh" in repr(bang_chinh)
    assert bang_chinh.duong_dan.name == "cu.data.0.Current"

    bang_vung = BangBlsTraCuu(
        duong_dan=thu_muc_du_lieu_mau / "cu.area",
        khoa_ghep="area_code",
        cot_giu=["area_code", "area_name"],
    )
    df_vung = bang_vung.doc()
    assert len(bang_vung) == len(df_vung)
    assert bang_vung.khoa_ghep == "area_code"
    assert "BangBlsTraCuu" in repr(bang_vung)


def test_cau_hinh_doc_va_ca_bien(tmp_path: Path) -> None:
    """Kiem tra doc cau_hinh.yaml hop le va phat loi khi thieu tep/muc."""
    ch = CauHinh.tu_tep()
    assert ch.nhom == "07"
    assert ch.cach_ghep == "left"
    assert "CauHinh" in repr(ch)
    assert "du_lieu" in ch["duong_dan"]

    with pytest.raises(ThieuTepError):
        CauHinh.tu_tep(tmp_path / "khong_ton_tai.yaml")

    tep_thieu = tmp_path / "thieu.yaml"
    tep_thieu.write_text("nhom: '07'\n", encoding="utf-8")
    with pytest.raises(LoiCauHinhError):
        CauHinh.tu_tep(tep_thieu)