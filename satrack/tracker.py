"""Orchestrates fetching TLEs and computing satellite positions."""
from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from typing import Optional

from loguru import logger

from satrack.config import Settings
from satrack.fetcher import TLEFetcher
from satrack.satellite import Observer, Satellite


def parse_tle(text: str) -> list[Satellite]:
    """Parse multi‑satellite TLE text and return list of Satellite objects."""
    lines = text.strip().splitlines()
    satellites = []
    for i in range(0, len(lines), 3):
        if i + 2 >= len(lines):
            break
        name = lines[i].strip()
        line1 = lines[i + 1].strip()
        line2 = lines[i + 2].strip()
        try:
            norad_id = int(line1.split()[1])  # second field is NORAD number
        except (IndexError, ValueError):
            norad_id = 0
        satellites.append(Satellite(name, norad_id, (line1, line2)))
    return satellites


class Tracker:
    """Manages satellite data for a given observer."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.observer = Observer(
            lat=settings.observer.latitude,
            lon=settings.observer.longitude,
            elevation_m=settings.observer.elevation_m,
            name=settings.observer.name,
        )
        self._satellites: list[Satellite] = []
        self._fetcher = TLEFetcher(settings)

    async def load_default_satellites(self) -> None:
        """Fetch and parse the configured default satellite groups."""
        groups = self.settings.tle.default_groups
        logger.info(f"Loading satellites from groups: {groups}")
        group_texts = await self._fetcher.fetch_groups(groups)
        self._satellites = []
        for group, text in group_texts.items():
            self._satellites.extend(parse_tle(text))
        logger.info(f"Loaded {len(self._satellites)} satellites")

    async def close(self) -> None:
        await self._fetcher.close()

    @property
    def satellites(self) -> list[Satellite]:
        return self._satellites

    def positions_now(self) -> list[dict]:
        """Compute current topocentric positions for all satellites."""
        now = datetime.now(timezone.utc)
        results = []
        for sat in self._satellites:
            alt, az, rng = sat.topocentric(self.observer, now)
            results.append({
                "name": sat.name,
                "norad_id": sat.norad_id,
                "altitude": alt,
                "azimuth": az,
                "range_km": rng,
            })
        # Sort by altitude descending
        results.sort(key=lambda x: x["altitude"], reverse=True)
        return results

    def upcoming_passes(self, hours_ahead: float = 24.0, max_sats: int = 10) -> list[dict]:
        """Return next pass for the top *max_sats* currently visible satellites."""
        visible = [s for s in self._satellites if s.topocentric(self.observer)[0] > 0]
        visible.sort(key=lambda s: s.topocentric(self.observer)[0], reverse=True)
        passes = []
        for sat in visible[:max_sats]:
            p = sat.next_pass(self.observer, max_days=hours_ahead / 24)
            if p:
                passes.append({
                    "name": sat.name,
                    "norad_id": sat.norad_id,
                    "rise": p.rise_time,
                    "culmination": p.culmination_time,
                    "set": p.set_time,
                    "max_alt": p.max_alt_deg,
                })
        return passes