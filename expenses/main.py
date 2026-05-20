import asyncio
import shutil
from pathlib import Path
import sys

if __package__ in {None, ""}:
    sys.path.append(str(Path(__file__).resolve().parent.parent))

from expenses.cli import run
from expenses.database import init_db


def cleanup_pycache() -> None:
    package_root = Path(__file__).resolve().parent
    for path in package_root.rglob("__pycache__"):
        shutil.rmtree(path, ignore_errors=True)


async def main() -> None:
    cleanup_pycache()
    await init_db()
    await run()


if __name__ == "__main__":
    asyncio.run(main())
