"""
tests/test_companies.py

Unit tests cho extract/companies.py
Dùng mock để không cần kết nối vnstock thật.
"""

import pytest
import pandas as pd
from unittest.mock import patch, MagicMock


# ─────────────────────────────────────────────
# Test output schema
# ─────────────────────────────────────────────


def test_output_columns(sample_companies_df):
    """Kiểm tra DataFrame có đủ 5 cột cần thiết."""
    expected = {"ticker", "name", "exchange", "industry", "is_delisted"}
    assert expected.issubset(set(sample_companies_df.columns))


def test_only_hose_and_hnx(sample_companies_df):
    """Chỉ được có HOSE và HNX, không được có UPCOM hay NaN."""
    allowed = {"HOSE", "HNX"}
    actual = set(sample_companies_df["exchange"].unique())
    assert actual.issubset(allowed), f"Có sàn không hợp lệ: {actual - allowed}"


def test_no_null_tickers(sample_companies_df):
    """Ticker không được null."""
    assert sample_companies_df["ticker"].isnull().sum() == 0


def test_no_duplicate_tickers(sample_companies_df):
    """Không có ticker trùng."""
    assert sample_companies_df["ticker"].duplicated().sum() == 0


def test_is_delisted_is_bool(sample_companies_df):
    """Cột is_delisted phải kiểu bool."""
    assert sample_companies_df["is_delisted"].dtype == bool


def test_is_delisted_default_false(sample_companies_df):
    """Mặc định tất cả công ty chưa bị hủy niêm yết."""
    assert (sample_companies_df["is_delisted"] == False).all()


# ─────────────────────────────────────────────
# Test edge cases
# ─────────────────────────────────────────────


def test_extract_all_companies_filters_exchange():
    """
    Mock Listing API trả về cả HOSE, HNX, UPCOM.
    Hàm phải filter chỉ giữ HOSE và HNX.
    """
    mock_df = pd.DataFrame(
        [
            {
                "symbol": "VNM",
                "organ_name": "Vinamilk",
                "exchange": "HOSE",
                "type": "stock",
            },
            {
                "symbol": "ACB",
                "organ_name": "ACB Bank",
                "exchange": "HNX",
                "type": "stock",
            },
            {
                "symbol": "FPT",
                "organ_name": "FPT Corp",
                "exchange": "UPCOM",
                "type": "stock",
            },
            {
                "symbol": "XYZ",
                "organ_name": "XYZ Fund",
                "exchange": "XHNF",
                "type": "etf",
            },
        ]
    )

    with patch("extract.companies.Listing") as MockListing:
        MockListing.return_value.symbols_by_exchange.return_value = mock_df
        from extract.companies import extract_all_companies

        result = extract_all_companies()

    assert set(result["exchange"].unique()).issubset({"HOSE", "HNX"})
    assert "FPT" not in result["ticker"].values
    assert "XYZ" not in result["ticker"].values
    assert "VNM" in result["ticker"].values
    assert "ACB" in result["ticker"].values


def test_extract_all_companies_adds_industry_fallback():
    """
    Nếu API không trả về cột 'type' (tức 'industry'),
    hàm phải tự thêm cột 'industry' với giá trị 'unknown'.
    """
    mock_df = pd.DataFrame(
        [
            {"symbol": "VNM", "organ_name": "Vinamilk", "exchange": "HOSE"},
            # không có cột 'type'
        ]
    )

    with patch("extract.companies.Listing") as MockListing:
        MockListing.return_value.symbols_by_exchange.return_value = mock_df
        from extract.companies import extract_all_companies

        result = extract_all_companies()

    assert "industry" in result.columns
    assert (result["industry"] == "unknown").all()


def test_extract_all_companies_renames_columns():
    """Cột 'symbol' và 'organ_name' phải được đổi thành 'ticker' và 'name'."""
    mock_df = pd.DataFrame(
        [
            {
                "symbol": "HPG",
                "organ_name": "Hoa Phat",
                "exchange": "HOSE",
                "type": "stock",
            },
        ]
    )

    with patch("extract.companies.Listing") as MockListing:
        MockListing.return_value.symbols_by_exchange.return_value = mock_df
        from extract.companies import extract_all_companies

        result = extract_all_companies()

    assert "ticker" in result.columns
    assert "name" in result.columns
    assert "symbol" not in result.columns
    assert "organ_name" not in result.columns
