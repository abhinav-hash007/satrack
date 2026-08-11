"""Fetch and cache TLE data from Celestrak."""
import asyncio
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import httpx
from loguru import logger

from satrack.config import Settings

CELESTRAK_BASE = "https://celestrak.org/NORAD/elements/gp.php"


class TLEFetcher:
    """Manages retrieval of Two-Line Element sets."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.cache_dir = Path(settings.tle.cache_dir).expanduser()
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.client: Optional[httpx.AsyncClient] = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self.client is None:
            self.client = httpx.AsyncClient(timeout=15.0)
        return self.client

    async def close(self) -> None:
        if self.client:
            await self.client.aclose()

    async def fetch_group(self, group: str, force: bool = False) -> str:
        """Return raw TLE text for a Celestrak group."""
        cache_file = self.cache_dir / f"{group}.tle"
        if not force and cache_file.exists():
            age = datetime.now(timezone.utc).timestamp() - cache_file.stat().st_mtime
            max_age_sec = self.settings.tle.max_age_hours * 3600
            if age < max_age_sec:
                logger.debug(f"Using cached TLE for group '{group}'")
                return cache_file.read_text(encoding="utf-8")

        url = f"{CELESTRAK_BASE}?GROUP={group}&FORMAT=tle"
        client = await self._get_client()
        logger.info(f"Downloading TLE group '{group}' from Celestrak")
        resp = await client.get(url)
        resp.raise_for_status()
        text = resp.text
        cache_file.write_text(text, encoding="utf-8")
        return text

    async def fetch_groups(self, groups: list[str]) -> dict[str, str]:
        """Fetch multiple groups concurrently."""
        tasks = [self.fetch_group(g) for g in groups]
        results = await asyncio.gather(*tasks)
        return dict(zip(groups, results))
