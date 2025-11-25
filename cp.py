import sys
import asyncio
import logging
from pathlib import Path

import aiofiles


async def copy_file(src: Path, dest_root: Path) -> None:
    try:
        ext = src.suffix.lower().lstrip(".") or "no_ext"
        dest_dir = dest_root / ext
        dest_dir.mkdir(parents=True, exist_ok=True)

        dest_file = dest_dir / src.name

        logging.info("Copying: %s -> %s", src, dest_file)

        async with aiofiles.open(src, "rb") as fsrc, aiofiles.open(
            dest_file, "wb"
        ) as fdst:
            data = await fsrc.read(-1)
            await fdst.write(data)

    except Exception as e:
        logging.exception("Error copying file %s: %s", src, e)


async def read_folder(source: Path, output: Path) -> None:
    tasks = []

    for file in source.rglob("*"):
        if file.is_file():
            tasks.append(asyncio.create_task(copy_file(file, output)))

    await asyncio.gather(*tasks, return_exceptions=True)


async def main() -> None:
    args = sys.argv

    if len(args) < 3:
        print("Usage: python cp.py <source> <output>")
        exit(1)

    source = Path(args[1]).resolve()
    output = Path(args[2]).resolve()

    output.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    await read_folder(source, output)


if __name__ == "__main__":
    asyncio.run(main())
