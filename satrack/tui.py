"""Terminal UI using Rich to display live satellite tracking."""
import time
from datetime import datetime, timezone

from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from satrack.tracker import Tracker


def _make_layout(tracker: Tracker) -> Layout:
    """Build a Rich Layout with header and satellite table."""
    layout = Layout()
    
    # Header
    obs = tracker.observer
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    header_text = Text.assemble(
        ("Observer: ", "bold"),
        (f"{obs.name} ({obs.lat:.4f}, {obs.lon:.4f})  ", ""),
        ("Time: ", "bold"),
        (now, ""),
    )
    layout.split(
        Layout(Panel(header_text, style="bold blue"), size=3),
        Layout(_make_table(tracker)),
    )
    return layout


def _make_table(tracker: Tracker) -> Table:
    """Build a Rich Table of current satellite positions."""
    table = Table(title="🛰️  Live Satellite Positions")
    table.add_column("Name", style="cyan", no_wrap=True)
    table.add_column("NORAD", justify="right")
    table.add_column("Azimuth°", justify="right")
    table.add_column("Elevation°", justify="right")
    table.add_column("Range km", justify="right")
    table.add_column("Status")

    positions = tracker.positions_now()
    for sat in positions:
        alt = sat["altitude"]
        style = "green" if alt > 0 else "dim"
        status = "▲ above" if alt > 0 else "▼ below"
        table.add_row(
            sat["name"],
            str(sat["norad_id"]),
            f"{sat['azimuth']:.1f}",
            f"{alt:.1f}",
            f"{sat['range_km']:.0f}",
            f"[{style}]{status}[/]",
            style=style if alt > 0 else "dim",
        )
    return table


def run_tui(tracker: Tracker, refresh_sec: float = 1.0) -> None:
    """Start the live-updating terminal dashboard."""
    console = Console()
    with Live(_make_layout(tracker), console=console, refresh_per_second=1 / refresh_sec, screen=True) as live:
        while True:
            live.update(_make_layout(tracker))
            time.sleep(refresh_sec)
