import argparse
import json
import sys
from pathlib import Path

from evidence_collectors import COLLECTORS, write_jsonl


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = ROOT / "scripts" / "source_targets.example.json"
DEFAULT_RAW_DIR = ROOT / "data" / "raw"


def load_config(path):
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Collect raw evidence from public developer and AI infrastructure sources."
    )
    parser.add_argument(
        "--query",
        action="append",
        required=True,
        help="Search query. Repeat this flag to collect multiple query snapshots.",
    )
    parser.add_argument(
        "--source",
        action="append",
        choices=sorted(COLLECTORS.keys()),
        help="Source to collect. Repeat this flag. Defaults to all sources.",
    )
    parser.add_argument("--limit", type=int, default=25, help="Maximum records per source/query.")
    parser.add_argument("--config", default=str(DEFAULT_CONFIG), help="JSON config with communities and project pages.")
    parser.add_argument("--raw-dir", default=str(DEFAULT_RAW_DIR), help="Directory where JSONL snapshots are written.")
    parser.add_argument("--dry-run", action="store_true", help="Print planned collection without network calls or writes.")
    return parser.parse_args()


def main():
    args = parse_args()
    config = load_config(args.config)
    sources = args.source or sorted(COLLECTORS.keys())

    if args.dry_run:
        print("Dry run: no network calls, no files written.")
        for query in args.query:
            for source in sources:
                print(f"would collect source={source} query={query!r} limit={args.limit}")
        return 0

    failures = 0
    for query in args.query:
        for source in sources:
            collector = COLLECTORS[source]
            try:
                records = collector(query, args.limit, config)
                output_path = write_jsonl(records, args.raw_dir, source, query)
                print(f"WROTE {len(records)} records: {output_path}")
            except Exception as error:
                failures += 1
                print(f"FAIL source={source} query={query!r}: {error}", file=sys.stderr)

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
