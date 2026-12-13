"""Check a deliverable against an explicit, exclusive byte limit."""

import argparse
from pathlib import Path


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", type=Path)
    cli.add_argument("--under", required=True, type=int, metavar="BYTES")
    args = cli.parse_args()
    if args.under < 1 or not args.file.is_file():
        cli.error("Supply a positive byte limit and an existing regular file")
    size = args.file.stat().st_size
    print(f"{args.file.name} measures {size:,} bytes. Required size is under {args.under:,} bytes.")
    if size >= args.under:
        print(f"Remove at least {size - args.under + 1:,} bytes and rerun the checks.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
