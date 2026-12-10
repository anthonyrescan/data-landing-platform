import argparse
import logging

from extract.core.db import get_engine
from extract.sources import SOURCES


def main():
    parser = argparse.ArgumentParser(description="Land data from pluggable API sources into raw.* Postgres tables")
    parser.add_argument("--source", required=True, choices=list(SOURCES), help="which source package to run")
    parser.add_argument("--dataset", default="all", help="dataset within the source, or 'all'")
    parser.add_argument("--start-date", help="YYYY-MM-DD (source-specific)")
    parser.add_argument("--end-date", help="YYYY-MM-DD (source-specific)")
    parser.add_argument("--days-back", type=int, default=7, help="source-specific lookback window")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    engine = get_engine()

    datasets = SOURCES[args.source]
    names = list(datasets) if args.dataset == "all" else [args.dataset]
    for name in names:
        loader = datasets[name](args)
        loader.load(engine)


if __name__ == "__main__":
    main()
