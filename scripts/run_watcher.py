#!/usr/bin/env python3
"""
Run the hail-lead pipeline once or in a loop.
Usage:
  python -m scripts.run_watcher           # one-shot
  python -m scripts.run_watcher --loop   # every 30 minutes
  python -m scripts.run_watcher --loop --interval 15  # every 15 minutes
"""
import argparse
import sys
from pathlib import Path

# Ensure project root is on path
_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from src.pipeline import run_pipeline


def main() -> None:
    ap = argparse.ArgumentParser(description="Hail-Lead-Bot watcher")
    ap.add_argument("--config", type=Path, default=None, help="Path to config.yaml")
    ap.add_argument("--loop", action="store_true", help="Run in a loop (default: one-shot)")
    ap.add_argument("--interval", type=float, default=30.0, help="Minutes between runs in loop mode")
    args = ap.parse_args()
    if args.loop:
        import time
        while True:
            try:
                result = run_pipeline(args.config)
                print(f"Cycle: {result}")
            except Exception as e:
                print(f"Error: {e}", flush=True)
            time.sleep(args.interval * 60)
    else:
        result = run_pipeline(args.config)
        print(f"Result: {result}")


if __name__ == "__main__":
    main()
