"""
tests/test_news_scraper.py

Unit tests cho extract/news_scraper.py
"""

import pytest
import pandas as pd
from datetime import datetime
from unittest.mock import patch, MagicMock


# ─────────────────────────────────────────────
# Test output schema
# ─────────────────────────────────────────────


def test_news_output_columns(sample_news_df):
    """Kiểm tra đủ 5 cột cần thiết."""
    expected = {"title", "url", "source", "published_at", "summary"}
    assert expected.issubset(set(sample_news_df.columns))


def test_source_is_vneconomy(sample_news_df):
    """Cột source phải luôn là 'VnEconomy'."""
    assert (sample_news_df["source"] == "VnEconomy").all()


def test_no_null_urls(sample_news_df):
    """URL không được null."""
    assert sample_news_df["url"].isnull().sum() == 0


def test_no_null_titles(sample_news_df):
    """Title không được null."""
    assert sample_news_df["title"].isnull().sum() == 0


def test_published_at_is_datetime(sample_news_df):
    """published_at phải là kiểu datetime."""
    assert pd.api.types.is_datetime64_any_dtype(sample_news_df["published_at"]) or all(
        isinstance(v, datetime) for v in sample_news_df["published_at"]
    )


# ─────────────────────────────────────────────
# Test deduplication
# ─────────────────────────────────────────────


def test_no_duplicate_urls(sample_news_df):
    """Không có URL trùng trong output."""
    assert sample_news_df["url"].duplicated().sum() == 0


def test_dedup_removes_duplicate_urls(duplicate_news_df):
    """
    Nếu input có URL trùng, drop_duplicates phải loại bỏ.
    Áp dụng logic tương tự news_scraper để verify.
    """
    deduped = duplicate_news_df.drop_duplicates(subset="url")
    assert len(deduped) == 2  # Tin A (1 bản) + Tin B
    assert deduped["url"].duplicated().sum() == 0


# ─────────────────────────────────────────────
# Test parse_pubdate
# ─────────────────────────────────────────────


def test_parse_pubdate_valid():
    """Parse ngày RFC 2822 hợp lệ thành công."""
    from extract.news_scraper import parse_pubdate

    result = parse_pubdate("Fri, 02 May 2025 10:30:00 +0700")
    assert isinstance(result, datetime)
    assert result.day == 2
    assert result.month == 5
    assert result.year == 2025


def test_parse_pubdate_invalid_returns_now():
    """Nếu chuỗi không hợp lệ, trả về datetime.now() thay vì raise exception."""
    from extract.news_scraper import parse_pubdate

    result = parse_pubdate("not-a-date")
    assert isinstance(result, datetime)


def test_parse_pubdate_empty_string():
    """Chuỗi rỗng cũng phải trả về datetime thay vì crash."""
    from extract.news_scraper import parse_pubdate

    result = parse_pubdate("")
    assert isinstance(result, datetime)


# ─────────────────────────────────────────────
# Test scrape_vneconomy (mock HTTP)
# ─────────────────────────────────────────────

MOCK_RSS_XML = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>VnEconomy - Chứng khoán</title>
    <item>
      <title>VN-Index tăng mạnh</title>
      <link>https://vneconomy.vn/tin-1.htm</link>
      <pubDate>Fri, 05 Jan 2024 09:00:00 +0700</pubDate>
      <description>Thị trường chứng khoán tăng điểm ấn tượng.</description>
    </item>
    <item>
      <title>HPG báo lãi tăng 30%</title>
      <link>https://vneconomy.vn/tin-2.htm</link>
      <pubDate>Fri, 05 Jan 2024 10:00:00 +0700</pubDate>
      <description>Hòa Phát công bố kết quả kinh doanh quý 4.</description>
    </item>
  </channel>
</rss>"""


def test_scrape_vneconomy_returns_dataframe():
    """scrape_vneconomy phải trả về DataFrame, không phải None."""
    mock_response = MagicMock()
    mock_response.text = MOCK_RSS_XML
    mock_response.raise_for_status = MagicMock()

    with patch("extract.news_scraper.requests.get", return_value=mock_response):
        from extract.news_scraper import scrape_vneconomy

        result = scrape_vneconomy()

    assert isinstance(result, pd.DataFrame)


def test_scrape_vneconomy_parses_items():
    """Phải parse đúng số lượng bài từ RSS mock."""
    mock_response = MagicMock()
    mock_response.text = MOCK_RSS_XML
    mock_response.raise_for_status = MagicMock()

    with patch("extract.news_scraper.requests.get", return_value=mock_response):
        from extract.news_scraper import scrape_vneconomy

        result = scrape_vneconomy()

    assert len(result) == 2
    assert "VN-Index tăng mạnh" in result["title"].values


def test_scrape_vneconomy_handles_request_error():
    """Nếu HTTP request thất bại, trả về DataFrame rỗng thay vì crash."""
    import requests as req_lib

    with patch(
        "extract.news_scraper.requests.get",
        side_effect=req_lib.RequestException("timeout"),
    ):
        from extract.news_scraper import scrape_vneconomy

        result = scrape_vneconomy()

    assert isinstance(result, pd.DataFrame)
    assert result.empty


def test_scrape_vneconomy_handles_empty_rss():
    """RSS không có <item> nào → DataFrame rỗng."""
    empty_rss = """<?xml version="1.0"?><rss version="2.0"><channel></channel></rss>"""
    mock_response = MagicMock()
    mock_response.text = empty_rss
    mock_response.raise_for_status = MagicMock()

    with patch("extract.news_scraper.requests.get", return_value=mock_response):
        from extract.news_scraper import scrape_vneconomy

        result = scrape_vneconomy()

    assert result.empty
