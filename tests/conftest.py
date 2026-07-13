"""
tests/conftest.py
Shared fixtures dùng chung cho tất cả test files.
"""

import pytest
import pandas as pd
from datetime import date, datetime


@pytest.fixture
def sample_companies_df():
    return pd.DataFrame(
        [
            {
                "ticker": "VNM",
                "name": "Vinamilk",
                "exchange": "HOSE",
                "industry": "stock",
                "is_delisted": False,
            },
            {
                "ticker": "VIC",
                "name": "Vingroup",
                "exchange": "HOSE",
                "industry": "stock",
                "is_delisted": False,
            },
            {
                "ticker": "HPG",
                "name": "Hoa Phat Group",
                "exchange": "HOSE",
                "industry": "stock",
                "is_delisted": False,
            },
            {
                "ticker": "ACB",
                "name": "Asia Commercial Bank",
                "exchange": "HNX",
                "industry": "stock",
                "is_delisted": False,
            },
            {
                "ticker": "SHB",
                "name": "SHB Bank",
                "exchange": "HNX",
                "industry": "stock",
                "is_delisted": False,
            },
        ]
    )


@pytest.fixture
def empty_df():
    return pd.DataFrame()


@pytest.fixture
def sample_ohlc_df():
    return pd.DataFrame(
        [
            {
                "ticker": "VNM",
                "trade_date": date(2024, 1, 2),
                "open": 76000,
                "high": 77500,
                "low": 75000,
                "close": 76500,
                "volume": 1_200_000,
            },
            {
                "ticker": "VNM",
                "trade_date": date(2024, 1, 3),
                "open": 76500,
                "high": 78000,
                "low": 76000,
                "close": 77000,
                "volume": 900_000,
            },
            {
                "ticker": "VIC",
                "trade_date": date(2024, 1, 2),
                "open": 40000,
                "high": 41000,
                "low": 39500,
                "close": 40500,
                "volume": 500_000,
            },
            {
                "ticker": "VIC",
                "trade_date": date(2024, 1, 3),
                "open": 40500,
                "high": 42000,
                "low": 40000,
                "close": 41000,
                "volume": 600_000,
            },
        ]
    )


@pytest.fixture
def sample_news_df():
    return pd.DataFrame(
        [
            {
                "title": "VN-Index tăng mạnh phiên cuối tuần",
                "url": "https://vneconomy.vn/tin-tuc-1.htm",
                "source": "VnEconomy",
                "published_at": datetime(2024, 1, 5, 9, 0, 0),
                "summary": "Thị trường chứng khoán Việt Nam ghi nhận phiên tăng điểm ấn tượng...",
            },
            {
                "title": "Khối ngoại mua ròng cổ phiếu ngân hàng",
                "url": "https://vneconomy.vn/tin-tuc-2.htm",
                "source": "VnEconomy",
                "published_at": datetime(2024, 1, 5, 10, 30, 0),
                "summary": "Nhà đầu tư nước ngoài tiếp tục mua ròng các cổ phiếu ngân hàng lớn...",
            },
            {
                "title": "HPG báo lãi quý 4 tăng 30%",
                "url": "https://vneconomy.vn/tin-tuc-3.htm",
                "source": "VnEconomy",
                "published_at": datetime(2024, 1, 5, 14, 0, 0),
                "summary": "Tập đoàn Hòa Phát công bố kết quả kinh doanh quý 4/2024...",
            },
        ]
    )


@pytest.fixture
def duplicate_news_df():
    return pd.DataFrame(
        [
            {
                "title": "Tin A",
                "url": "https://vneconomy.vn/tin-a.htm",
                "source": "VnEconomy",
                "published_at": datetime(2024, 1, 5, 9, 0),
                "summary": "Nội dung A",
            },
            {
                "title": "Tin A (bản sao)",
                "url": "https://vneconomy.vn/tin-a.htm",
                "source": "VnEconomy",
                "published_at": datetime(2024, 1, 5, 9, 0),
                "summary": "Nội dung A trùng",
            },
            {
                "title": "Tin B",
                "url": "https://vneconomy.vn/tin-b.htm",
                "source": "VnEconomy",
                "published_at": datetime(2024, 1, 5, 10, 0),
                "summary": "Nội dung B",
            },
        ]
    )
