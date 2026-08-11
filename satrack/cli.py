"""Entry point for the satrack CLI."""
import asyncio
from typing import Optional

import typer
from loguru import logger

from satrack.config import Settings
from satrack.tracker import Tracker
from satrack.tui import run_tui

app = typer.Typer(help="🛰️  Professional satellite tracker for the Linux terminal.")

_settings: Optional[Settings] = None

def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = Settings()
        logger.info("Configuration loaded")
    return _settings


@app.command()
def track(
    group: Optional[list[str]] = typer.Option(
        None, "--group", "-g", help="Celestrak satellite group(s) to track"
    ),
) -> None:
    """Live dashboard of satellite positions."""
    settings = get_settings()
    if group:
        settings.tle.default_groups = group

    async def main():
        tracker = Tracker(settings)
        try:
            await tracker.load_default_satellites()
            # Run TUI in a separate thread since it's blocking
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(run_tui, tracker)
                future.result()
        except KeyboardInterrupt:
            logger.info("Shutting down...")
        finally:
            await tracker.close()

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Goodbye!")


@app.command()
def passes(
    group: Optional[list[str]] = typer.Option(
        None, "--group", "-g", help="Satellite group(s)"
    ),
    hours: float = typer.Option(24.0, "--hours", "-t", help="Time window in hours"),
) -> None:
    """Predict upcoming visible passes for the brightest satellites."""
    settings = get_settings()
    if group:
        settings.tle.default_groups = group

    async def main():
        tracker = Tracker(settings)
        try:
            await tracker.load_default_satellites()
            upcoming = tracker.upcoming_passes(hours_ahead=hours)
            from rich.console import Console
            from rich.table import Table

            console = Console()
            table = Table(title=f"Upcoming Passes (next {hours}h) for {tracker.observer.name}")
            table.add_column("Satellite")
            table.add_column("Rise (UTC)")
            table.add_column("Culmination")
            table.add_column("Set (UTC)")
            table.add_column("Max Alt°", justify="right")
            for p in upcoming:
                table.add_row(
                    p["name"],
                    p["rise"].strftime("%H:%M:%S"),
                    p["culmination"].strftime("%H:%M:%S"),
                    p["set"].strftime("%H:%M:%S"),
                    f"{p['max_alt']:.1f}",
                )
            console.print(table)
        finally:
            await tracker.close()

    asyncio.run(main())


@app.command()
def list_groups() -> None:
    """Show some popular Celestrak groups."""
    groups = [
        "stations",
        "visual",
        "active",
        "starlink",
        "gps-ops",
        "weather",
    ]
    from rich import print as rprint
    rprint("Popular Celestrak groups:")
    for g in groups:
        rprint(f"  • [bold cyan]{g}[/]")

if __name__ == "__main__":
    app()
