"""Compatibility entry point for the standalone skill's canonical scorer."""
import runpy
from pathlib import Path

_impl = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                          "skills/topic-first-discovery/scripts/rank.py"))
WEIGHTS = _impl["WEIGHTS"]
KINDS = _impl["KINDS"]
evaluate = _impl["evaluate"]
rank = _impl["rank"]
main = _impl["main"]

if __name__ == "__main__":
    main()
