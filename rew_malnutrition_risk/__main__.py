"""Command line: ``python -m rew_malnutrition_risk demo`` or ``python -m rew_malnutrition_risk run --config cfg.json``."""
import argparse
import json

from .runner import run


def main(argv=None):
    ap = argparse.ArgumentParser(prog="rew_malnutrition_risk", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("demo", help="run end to end on SYNTHETIC data")
    d.add_argument("--out", default="rew_malnutrition_risk_demo")
    r = sub.add_parser("run", help="run with a JSON config (see examples/config.json)")
    r.add_argument("--config", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "demo":
        meta = run({"panel": "synthetic", "out_dir": a.out, "run_id": "synthetic-demo"})
    else:
        with open(a.config) as fh:
            meta = run(json.load(fh))
    print(json.dumps({"run_id": meta["run_id"], "out_dir": meta["config"]["out_dir"],
                      "recommended_trigger": meta["recommended_trigger"],
                      "incidence_factor": meta["incidence_factor"]}, indent=2))


if __name__ == "__main__":
    main()
