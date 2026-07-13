"""
tests/test_ohlc.py

Unit tests cho extract/vnstock_ohlc.py
"""

import pytest
import pandas as pd
from datetime import date
from unittest.mock import patch, MagicMock


# ─────────────────────────────────────────────
# Test output schema
# ─────────────────────────────────────────────


def test_ohlc_output_columns(sample_ohlc_df):
    """Kiểm tra đủ 7 cột chuẩn."""
    expected = {"ticker", "trade_date", "open", "high", "low", "close", "volume"}
    assert expected.issubset(set(sample_ohlc_df.columns))


def test_no_null_tickers(sample_ohlc_df):
    """Ticker không được null."""
    assert sample_ohlc_df["ticker"].isnull().sum() == 0


def test_no_null_trade_date(sample_ohlc_df):
    """trade_date không được null."""
    assert sample_ohlc_df["trade_date"].isnull().sum() == 0


def test_close_price_positive(sample_ohlc_df):
    """Giá đóng cửa luôn phải dương."""
    assert (sample_ohlc_df["close"] > 0).all()


def test_volume_non_negative(sample_ohlc_df):
    """Volume không âm."""
    assert (sample_ohlc_df["volume"] >= 0).all()


def test_high_gte_low(sample_ohlc_df):
    """Giá cao nhất phải >= giá thấp nhất."""
    assert (sample_ohlc_df["high"] >= sample_ohlc_df["low"]).all()


def test_high_gte_open(sample_ohlc_df):
    """Giá cao nhất phải >= giá mở cửa."""
    assert (sample_ohlc_df["high"] >= sample_ohlc_df["open"]).all()


def test_high_gte_close(sample_ohlc_df):
    """Giá cao nhất phải >= giá đóng cửa."""
    assert (sample_ohlc_df["high"] >= sample_ohlc_df["close"]).all()


def test_low_lte_open(sample_ohlc_df):
    """Giá thấp nhất phải <= giá mở cửa."""
    assert (sample_ohlc_df["low"] <= sample_ohlc_df["open"]).all()


# ─────────────────────────────────────────────
# Test extract_ohlc (mock API)
# ─────────────────────────────────────────────


def test_extract_ohlc_renames_time_column():
    """Cột 'time' từ API phải được đổi thành 'trade_date'."""
    mock_df = pd.DataFrame(
        [
            {
                "time": date(2024, 1, 2),
                "open": 76000,
                "high": 77500,
                "low": 75000,
                "close": 76500,
                "volume": 1_000_000,
            },
        ]
    )

    with patch("extract.vnstock_ohlc.Quote") as MockQuote:
        MockQuote.return_value.history.return_value = mock_df
        from extract.vnstock_ohlc import extract_ohlc

        result = extract_ohlc("VNM", "2024-01-01", "2024-01-31")

    assert "trade_date" in result.columns
    assert "time" not in result.columns


def test_extract_ohlc_adds_ticker_column():
    """Hàm phải tự thêm cột ticker vì API không trả về."""
    mock_df = pd.DataFrame(
        [
            {
                "time": date(2024, 1, 2),
                "open": 76000,
                "high": 77500,
                "low": 75000,
                "close": 76500,
                "volume": 1_000_000,
            },
        ]
    )

    with patch("extract.vnstock_ohlc.Quote") as MockQuote:
        MockQuote.return_value.history.return_value = mock_df
        from extract.vnstock_ohlc import extract_ohlc

        result = extract_ohlc("VNM", "2024-01-01", "2024-01-31")

    assert "ticker" in result.columns
    assert result["ticker"].iloc[0] == "VNM"


# ─────────────────────────────────────────────
# Test extract_all_ohlc (error handling)
# ─────────────────────────────────────────────


def test_extract_all_ohlc_skips_failed_ticker():
    """
    Nếu 1 ticker bị lỗi API, hàm phải bỏ qua và tiếp tục
    — không dừng toàn bộ pipeline.
    """
    good_df = pd.DataFrame(
        [
            {
                "time": date(2024, 1, 2),
                "open": 76000,
                "high": 77500,
                "low": 75000,
                "close": 76500,
                "volume": 1_000_000,
            },
        ]
    )

    call_count = 0

    def mock_quote(symbol, source):
        nonlocal call_count
        mock = MagicMock()
        if symbol == "BAD":
            mock.history.side_effect = Exception("API timeout")
        else:
            df = good_df.copy()
            mock.history.return_value = df
        return mock

    with patch("extract.vnstock_ohlc.Quote", side_effect=mock_quote):
        from extract.vnstock_ohlc import extract_all_ohlc

        result = extract_all_ohlc(["VNM", "BAD", "VIC"], "2024-01-01", "2024-01-31")

    # Phải có data từ VNM và VIC, không có BAD
    assert not result.empty
    assert "BAD" not in result["ticker"].values


def test_extract_all_ohlc_returns_empty_if_all_fail():
    """Nếu tất cả ticker đều lỗi, trả về DataFrame rỗng."""
    with patch("extract.vnstock_ohlc.Quote") as MockQuote:
        MockQuote.return_value.history.side_effect = Exception("API down")
        from extract.vnstock_ohlc import extract_all_ohlc

        result = extract_all_ohlc(["VNM", "VIC"], "2024-01-01", "2024-01-31")

    assert result.empty


def test_extract_all_ohlc_concatenates_multiple_tickers():
    """Kết quả phải gộp data từ nhiều ticker thành 1 DataFrame."""

    def make_mock_df(ticker):
        return pd.DataFrame(
            [
                {
                    "time": date(2024, 1, 2),
                    "open": 1000,
                    "high": 1100,
                    "low": 900,
                    "close": 1050,
                    "volume": 100_000,
                },
                {
                    "time": date(2024, 1, 3),
                    "open": 1050,
                    "high": 1200,
                    "low": 1000,
                    "close": 1100,
                    "volume": 120_000,
                },
            ]
        )

    def mock_quote(symbol, source):
        mock = MagicMock()
        mock.history.return_value = make_mock_df(symbol)
        return mock

    with patch("extract.vnstock_ohlc.Quote", side_effect=mock_quote):
        from extract.vnstock_ohlc import extract_all_ohlc

        result = extract_all_ohlc(["VNM", "VIC", "HPG"], "2024-01-01", "2024-01-31")

    # 3 tickers × 2 ngày = 6 dòng
    assert len(result) == 6
    assert set(result["ticker"].unique()) == {"VNM", "VIC", "HPG"}
