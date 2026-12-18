"""Run the pipeline, or a single step of it, for one subject.

    python run_pipeline.py all --subject dbms
    python run_pipeline.py extract --subject dbms
"""
import argparse
import sys
from collections.abc import Sequence
from importlib import import_module

from src import config

# Step name -> module, in run order.
STEPS = {
    "extract": "src.extract",
    "parse": "src.parse",
    "map": "src.mapping",
    "features": "src.features",
    "backtest": "src.backtest",
    "predict": "src.predict",
    "export": "src.export",
}


def main(argv: Sequence[str] | None = None) -> int:
    """Parse arguments, run the requested step(s) and return an exit code."""
    parser = argparse.ArgumentParser(description="Exam pattern analyzer pipeline")
    parser.add_argument("step", choices=[*STEPS, "all"])
    parser.add_argument("--subject", required=True, help="folder name inside data/raw/")
    args = parser.parse_args(argv)

    try:
        folder = config.raw_dir(args.subject)
    except ValueError as err:
        parser.error(str(err))
    if not folder.is_dir():
        parser.error(f"folder not found: {folder}")

    for step in STEPS if args.step == "all" else [args.step]:
        print(f"== {step} ({args.subject})")
        try:
            import_module(STEPS[step]).run(args.subject)
        except NotImplementedError as err:
            print(f"Not built yet - {err}", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
