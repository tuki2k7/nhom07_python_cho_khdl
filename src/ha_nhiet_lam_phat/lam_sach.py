import numpy as np
import pandas as pd

KY_HIEU_THIEU = "-"
KHOA_TRUNG = ["series_id", "year", "period"]
MAU_KY_THANG = r"^M(0[1-9]|1[0-2])$"
MAU_TACH_TEN = r"^(.*?) in "

COT_BAT_BUOC = [
    "series_id", "year", "period", "value", "area_code", "item_code",
    "seasonal", "periodicity_code", "series_title", "begin_year",
    "begin_period", "end_year", "end_period", "item_name",
    "display_level", "area_name",
]

COT_DAU_RA = [
    "series_id", "ngay", "gia_tri", "area_code", "area_name", "item_code",
    "item_name", "display_level", "seasonal", "periodicity_code",
    "begin_year", "begin_period", "end_year", "end_period",
]


class LoiLamSach(Exception):
    """Ngoai le goc cua khau lam sach."""


class LoiDuLieuRong(LoiLamSach):
    """Du lieu dau vao rong (hoac rong sau khi loc ky thang)."""


class LoiThieuCot(LoiLamSach):
    """Thieu cot bat buoc."""


class LoiKieuDuLieu(LoiLamSach):
    """Cot 'value' co gia tri khong ep duoc sang so."""


class BoLamSach:
    """Lam sach du lieu CPI: bang 16 cot -> bang 14 cot."""

    def lam_sach_kem_thong_ke(self, df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
        """Lam sach va tra ve (bang sach, thong ke 4 khoa).

        Tham so:
            df: bang 16 cot tu khau nap.
        Tra ve:
            Bang 14 cot va dict gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.
        Ngoai le:
            LoiDuLieuRong, LoiThieuCot, LoiKieuDuLieu.
        """
        if df is None or df.empty:
            raise LoiDuLieuRong("Bang du lieu dau vao rong.")
        thieu = [c for c in COT_BAT_BUOC if c not in df.columns]
        if thieu:
            raise LoiThieuCot("Thieu cot bat buoc: " + ", ".join(thieu))

        # 1. Cat khoang trang, doi "-" thanh NaN, dem o thieu
        bang = df[COT_BAT_BUOC].astype("string").apply(lambda c: c.str.strip())
        la_thieu = (bang == KY_HIEU_THIEU).fillna(False).astype(bool)
        gia_tri_thieu = int(la_thieu.to_numpy().sum())
        bang = bang.mask(la_thieu)

        # 2. Ep value sang so, dem o dung kieu (series_id + value)
        so = pd.to_numeric(bang["value"], errors="coerce")
        if (bang["value"].notna() & so.isna()).any():
            raise LoiKieuDuLieu("Co gia tri khong hop le trong cot 'value'.")
        bang["gia_tri"] = so.to_numpy(dtype=float, na_value=np.nan)
        kieu_sai = int(bang["series_id"].notna().sum() + so.notna().sum())

        # 3. Chuan hoa item_name theo series_title (phan biet hoa/thuong)
        ten = bang["series_title"].str.extract(MAU_TACH_TEN, expand=False)
        can_doi = ten.notna() & (ten != bang["item_name"]).fillna(True)
        danh_muc_chuan_hoa = int(can_doi.sum())
        bang["item_name"] = bang["item_name"].mask(can_doi, ten)

        # 4. Loai trung theo khoa, giu dong dau
        truoc = len(bang)
        bang = bang.drop_duplicates(subset=KHOA_TRUNG, keep="first")
        ban_ghi_trung = truoc - len(bang)

        # 5. Loc ky thang, tao cot ngay
        bang = bang[bang["period"].str.match(MAU_KY_THANG, na=False)].copy()
        if bang.empty:
            raise LoiDuLieuRong("Khong con dong thang hop le sau khi loc ky.")
        ngay = bang["year"] + "-" + bang["period"].str.slice(1, 3) + "-01"
        bang["ngay"] = pd.to_datetime(ngay, format="%Y-%m-%d", errors="coerce")
        if bang["ngay"].isna().any():
            raise LoiKieuDuLieu("Khong tao duoc cot 'ngay' hop le.")

        thong_ke = {
            "gia_tri_thieu": gia_tri_thieu,
            "ban_ghi_trung": int(ban_ghi_trung),
            "kieu_sai": kieu_sai,
            "danh_muc_chuan_hoa": danh_muc_chuan_hoa,
        }
        return bang[COT_DAU_RA].reset_index(drop=True), thong_ke


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach du lieu CPI.

    Tham so:
        df: bang 16 cot.
    Tra ve:
        DataFrame 14 cot.
    Ngoai le:
        LoiDuLieuRong, LoiThieuCot, LoiKieuDuLieu.
    """
    return BoLamSach().lam_sach_kem_thong_ke(df)[0]


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Tra ve 4 thong ke lam sach tinh tren bang truoc khi lam sach.

    Tham so:
        truoc: bang 16 cot dau vao.
        sau: bang sau lam sach (khong dung, giu de dung chu ky).
    Tra ve:
        Dict 4 khoa: gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.
    Ngoai le:
        LoiDuLieuRong, LoiThieuCot, LoiKieuDuLieu.
    """
    return BoLamSach().lam_sach_kem_thong_ke(truoc)[1]