"""Tests for TLE fetcher."""
import pytest
from satrack.config import Settings
from satrack.fetcher import TLEFetcher


@pytest.fixture
def settings(tmp_path):
    """Override cache dir to a temporary directory."""
    s = Settings()
    s.tle.cache_dir = tmp_path / "cache"
    return s


@pytest.mark.asyncio
async def test_fetch_stations(settings):
    fetcher = TLEFetcher(settings)
    text = await fetcher.fetch_group("stations", force=True)
    assert "ISS (ZARYA)" in text
    await fetcher.close()