#!/usr/bin/env python3

import asyncio
import shutil
from pathlib import Path

from cli import run
from database import init_db


def cleanup_pycache() -> None:
    """
    Delete all __pycache__ directories recursively.
    """

    for path in Path(".").rglob("__pycache__"):
        shutil.rmtree(path, ignore_errors=True)

async def main() -> None:
    """
    Main application entry point.
    """
    cleanup_pycache()

    await init_db()

    await run()


if __name__ == "__main__":
    asyncio.run(main())
