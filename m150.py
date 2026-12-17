#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.14"
# dependencies = [
#     "rich~=15.0.0",
#     "typer~=0.27.2",
# ]
# ///
"""M-150: a python CLI wrapping caffeinate on macOS."""

import asyncio
import math
from datetime import timedelta

import typer
from rich.console import Console
from rich.panel import Panel
from rich.progress import BarColumn, Progress, TextColumn
from rich.text import Text

app = typer.Typer(add_completion=False)

BADGE = """\
 ██████   ██████        ████  ██████████    █████
░░██████ ██████        ░░███ ░███░░░░░░█  ███░░░███
 ░███░█████░███         ░███ ░███     ░  ███   ░░███
 ░███░░███ ░███  ██████ ░███ ░█████████ ░███    ░███
 ░███ ░░░  ░███ ░░░░░░  ░███ ░░░░░░░░███░███    ░███
 ░███      ░███         ░███  ███   ░███░░███   ███
 █████     █████        █████░░████████  ░░░█████░
░░░░░     ░░░░░        ░░░░░  ░░░░░░░░     ░░░░░░

                 ไม่มีลิมิต ชีวิตเกินร้อย
"""


def print_banner(message: str, quiet: bool) -> None:
    """Print the M-150 badge banner: red ASCII art on a yellow background."""
    if quiet:
        return Console().print(Text(message))

    badge_width = max(len(l) for l in BADGE.splitlines())
    Console().print(
        Panel(
            Text(
                BADGE + f"\n{message.center(badge_width)}",
                style="bold dark_red",
            ),
            style="on gold3",
            expand=False,
        )
    )


def human_duration(seconds: float) -> str:
    """Format seconds as the largest whole unit: seconds, minutes, hours, or days."""
    for unit, size in (("day", 86400), ("hour", 3600), ("minute", 60), ("second", 1)):
        if seconds >= size:
            value = round(seconds / size, 1)
            return f"{value:g} {unit}{'s' if value != 1 else ''}"
    return "0 seconds"


@app.command()
def caffeinate(
    duration: float = typer.Option(
        1.0, "--duration", "-d", help="Hours to keep the Mac awake."
    ),
    quiet: bool = typer.Option(False, "--quiet/--loud", "-q", help="Don't show logo."),
) -> None:
    """Keep the Mac awake for DURATION hours using caffeinate, with a countdown."""
    asyncio.run(_caffeinate(duration, quiet))


async def _caffeinate(duration: float, quiet: bool) -> None:
    seconds = math.ceil(duration * 3600)
    message = f"Staying awake for {human_duration(seconds)}"
    print_banner(message, quiet=quiet)
    proc = await asyncio.create_subprocess_exec("caffeinate", "-t", str(int(seconds)))
    remaining = 0
    try:
        with Progress(
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("{task.percentage:>3.0f}%"),
            TextColumn("{task.fields[remaining]}"),
        ) as progress:
            task = progress.add_task(
                "",
                total=seconds,
                completed=seconds,
                remaining=str(timedelta(seconds=int(seconds))),
            )
            remaining = seconds
            while remaining > 0:
                step = min(1, remaining)
                await asyncio.sleep(step)
                remaining -= step
                progress.update(
                    task,
                    completed=remaining,
                    remaining=str(timedelta(seconds=int(remaining))),
                )
    except KeyboardInterrupt:
        if remaining:
            typer.echo(f"Interrupted; ran for {human_duration(seconds - remaining)}")
    finally:
        proc.terminate()
        await proc.wait()


def main() -> None:
    app()


if __name__ == "__main__":
    main()
