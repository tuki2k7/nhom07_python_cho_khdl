"""Cac fixture dung chung cho bo kiem thu pytest."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from ha_nhiet_lam_phat.cau_hinh import CauHinh
from ha_nhiet_lam_phat.nap import nap_du_lieu


@pytest.fixture(scope="session")
def thu_muc_du_lieu_mau() -> Path:
    """Tra ve duong dan toi thu muc chua 4 tep mau dinh dang BLS."""
    return Path("tests/du_lieu_mau")


@pytest.fixture(scope="session")
def cau_hinh_du_an() -> CauHinh:
    """Nap tep cau_hinh.yaml mac dinh cua du an."""
    return CauHinh.tu_tep()


@pytest.fixture(scope="session")
def du_lieu_sau_nap(thu_muc_du_lieu_mau: Path) -> pd.DataFrame:
    """Tra ve DataFrame 16 cot sau khi nap bo du lieu mau."""
    return nap_du_lieu(thu_muc_du_lieu_mau)