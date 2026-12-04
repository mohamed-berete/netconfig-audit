"""Command-line entry point for NetConfig Audit."""

import argparse
import json
from pathlib import Path
import sys

from .core import audit, load_devices, markdown


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit a local network snapshot.")
    parser.add_argument("inventory", type=Path, help="path to a JSON snapshot")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown",
                        help="report format (default: markdown)")
    args = parser.parse_args(argv)
    try:
        devices = load_devices(json.loads(args.inventory.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError) as exc:
        print(f"Invalid input: {exc}", file=sys.stderr)
        return 2
    report = audit(devices)
    print(markdown(report) if args.format == "markdown"
          else json.dumps(report, indent=2, ensure_ascii=True))
    return 1 if report["summary"]["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
