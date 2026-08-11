"""Satellite representation using skyfield."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from skyfield.api import EarthSatellite, load, wgs84
from skyfield.toposlib import GeographicPosition
from skyfield.timelib import Time
from skyfield.units import Distance
import numpy as np

@dataclass
class Observer:
    """Represents a ground observer location."""
    lat: float
    lon: float
    elevation_m: float
    name: str = ""

    def to_skyfield(self) -> GeographicPosition:
        return wgs84.latlon(self.lat, self.lon, self.elevation_m)


@dataclass
class SatellitePass:
    """Information about a single satellite pass."""
    rise_time: datetime
    culmination_time: datetime
    set_time: datetime
    max_alt_deg: float


class Satellite:
    """Wraps a skyfield EarthSatellite with additional metadata."""

    def __init__(self, name: str, norad_id: int, tle_lines: tuple[str, str]) -> None:
        self.name = name
        self.norad_id = norad_id
        ts = load.timescale()
        self._sat = EarthSatellite(tle_lines[0], tle_lines[1], name, ts)

    def topocentric(
        self, observer: Observer, time: Optional[datetime] = None
    ) -> tuple[float, float, float]:
        """Return (altitude_deg, azimuth_deg, range_km) at given time (UTC)."""
        ts = load.timescale()
        if time is None:
            time = datetime.now(timezone.utc)
        t = ts.from_datetime(time.replace(tzinfo=timezone.utc))
        obs_pos = observer.to_skyfield()
        difference = self._sat - obs_pos
        topocentric = difference.at(t)
        alt, az, distance = topocentric.altaz()
        return alt.degrees, az.degrees, distance.km

    def next_pass(
        self, observer: Observer, start_time: Optional[datetime] = None, max_days: float = 2.0
    ) -> Optional[SatellitePass]:
        """Predict the next visible pass above the observer's horizon."""
        ts = load.timescale()
        if start_time is None:
            start_time = datetime.now(timezone.utc)
        t0 = ts.from_datetime(start_time.replace(tzinfo=timezone.utc))
        t1 = ts.utc(
            t0.utc_datetime().year,
            t0.utc_datetime().month,
            t0.utc_datetime().day,
            t0.utc_datetime().hour,
            t0.utc_datetime().minute,
            t0.utc_datetime().second + max_days * 86400,
        )
        obs = observer.to_skyfield()
        times, events = self._sat.find_events(obs, t0, t1, altitude_degrees=0.0)
        # events: 0 = rise, 1 = culminate, 2 = set
        rise = culminate = sett = None
        for t, event in zip(times, events):
            if event == 0:
                rise = t.utc_datetime()
            elif event == 1 and rise:
                culminate = t.utc_datetime()
            elif event == 2 and rise:
                sett = t.utc_datetime()
                # Compute max altitude at culmination
                if culminate:
                    alt_at_culm = (self._sat - obs).at(t).altaz()[0].degrees
                else:
                    alt_at_culm = 0.0
                return SatellitePass(
                    rise_time=rise,
                    culmination_time=culminate or rise,
                    set_time=sett,
                    max_alt_deg=alt_at_culm,
                )
        return None