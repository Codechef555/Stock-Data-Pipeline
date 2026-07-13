"""
tests/test_postgres_loader.py

Unit tests cho load/postgres_loader.py
Dùng mock để không cần kết nối PostgreSQL thật.
"""

import pytest
import pandas as pd
from unittest.mock import patch, MagicMock, call


def make_mock_conn():
    """Tạo mock connection + cursor dùng chung."""
    mock_conn = MagicMock()
    mock_cur = MagicMock()
    mock_conn.cursor.return_value = mock_cur
    return mock_conn, mock_cur


# ─────────────────────────────────────────────
# Test load_companies
# ─────────────────────────────────────────────


def test_load_companies_calls_executemany(sample_companies_df):
    """Phải gọi executemany với đúng số records."""
    mock_conn, mock_cur = make_mock_conn()

    with patch("load.postgres_loader.get_connection", return_value=mock_conn):
        from load.postgres_loader import load_companies

        load_companies(sample_companies_df)

    mock_cur.executemany.assert_called_once()
    args = mock_cur.executemany.call_args[0]
    records = args[1]
    assert len(records) == len(sample_companies_df)


def test_load_companies_skips_empty_df(empty_df, capsys):
    """DataFrame rỗng → bỏ qua, không gọi DB."""
    mock_conn, mock_cur = make_mock_conn()

    with patch("load.postgres_loader.get_connection", return_value=mock_conn):
        from load.postgres_loader import load_companies

        load_companies(empty_df)

    mock_cur.executemany.assert_not_called()
    captured = capsys.readouterr()
    assert "rỗng" in captured.out


def test_load_companies_commits(sample_companies_df):
    """Phải gọi commit sau khi insert."""
    mock_conn, mock_cur = make_mock_conn()

    with patch("load.postgres_loader.get_connection", return_value=mock_conn):
        from load.postgres_loader import load_companies

        load_companies(sample_companies_df)

    mock_conn.commit.assert_called_once()


def test_load_companies_closes_connection(sample_companies_df):
    """Phải đóng cursor và connection sau khi xong."""
    mock_conn, mock_cur = make_mock_conn()

    with patch("load.postgres_loader.get_connection", return_value=mock_conn):
        from load.postgres_loader import load_companies

        load_companies(sample_companies_df)

    mock_cur.close.assert_called_once()
    mock_conn.close.assert_called_once()


def test_load_companies_record_structure(sample_companies_df):
    """Mỗi record phải có đúng 5 fields: ticker, name, exchange, industry, is_delisted."""
    mock_conn, mock_cur = make_mock_conn()

    with patch("load.postgres_loader.get_connection", return_value=mock_conn):
        from load.postgres_loader import load_companies

        load_companies(sample_companies_df)

    records = mock_cur.executemany.call_args[0][1]
    for record in records:
        assert len(record) == 5


# ─────────────────────────────────────────────
# Test load_candles
# ─────────────────────────────────────────────


def test_load_candles_calls_executemany(sample_ohlc_df):
    """Phải gọi executemany với đúng số records."""
    mock_conn, mock_cur = make_mock_conn()

    with patch("load.postgres_loader.get_connection", return_value=mock_conn):
        from load.postgres_loader import load_candles

        load_candles(sample_ohlc_df)

    mock_cur.executemany.assert_called_once()
    records = mock_cur.executemany.call_args[0][1]
    assert len(records) == len(sample_ohlc_df)


def test_load_candles_skips_empty_df(empty_df, capsys):
    """DataFrame rỗng → bỏ qua."""
    mock_conn, mock_cur = make_mock_conn()

    with patch("load.postgres_loader.get_connection", return_value=mock_conn):
        from load.postgres_loader import load_candles

        load_candles(empty_df)

    mock_cur.executemany.assert_not_called()


def test_load_candles_record_structure(sample_ohlc_df):
    """Mỗi record phải có 7 fields: ticker, trade_date, open, high, low, close, volume."""
    mock_conn, mock_cur = make_mock_conn()

    with patch("load.postgres_loader.get_connection", return_value=mock_conn):
        from load.postgres_loader import load_candles

        load_candles(sample_ohlc_df)

    records = mock_cur.executemany.call_args[0][1]
    for record in records:
        assert len(record) == 7


# ─────────────────────────────────────────────
# Test load_news
# ─────────────────────────────────────────────


def test_load_news_calls_executemany(sample_news_df):
    """Phải gọi executemany với đúng số records."""
    mock_conn, mock_cur = make_mock_conn()

    with patch("load.postgres_loader.get_connection", return_value=mock_conn):
        from load.postgres_loader import load_news

        load_news(sample_news_df)

    mock_cur.executemany.assert_called_once()
    records = mock_cur.executemany.call_args[0][1]
    assert len(records) == len(sample_news_df)


def test_load_news_skips_empty_df(empty_df, capsys):
    """DataFrame rỗng → bỏ qua."""
    mock_conn, mock_cur = make_mock_conn()

    with patch("load.postgres_loader.get_connection", return_value=mock_conn):
        from load.postgres_loader import load_news

        load_news(empty_df)

    mock_cur.executemany.assert_not_called()


def test_load_news_record_structure(sample_news_df):
    """Mỗi record phải có 5 fields: title, url, source, published_at, summary."""
    mock_conn, mock_cur = make_mock_conn()

    with patch("load.postgres_loader.get_connection", return_value=mock_conn):
        from load.postgres_loader import load_news

        load_news(sample_news_df)

    records = mock_cur.executemany.call_args[0][1]
    for record in records:
        assert len(record) == 5


# ─────────────────────────────────────────────
# Test get_connection
# ─────────────────────────────────────────────


def test_get_connection_uses_env_vars():
    """get_connection phải đọc đúng các biến môi trường."""
    with (
        patch("load.postgres_loader.psycopg2.connect") as mock_connect,
        patch.dict(
            "os.environ",
            {
                "POSTGRES_HOST": "testhost",
                "POSTGRES_PORT": "5433",
                "POSTGRES_DB": "testdb",
                "POSTGRES_USER": "testuser",
                "POSTGRES_PASSWORD": "testpass",
            },
        ),
    ):
        from load.postgres_loader import get_connection

        get_connection()

    mock_connect.assert_called_once_with(
        host="testhost",
        port="5433",
        dbname="testdb",
        user="testuser",
        password="testpass",
    )
