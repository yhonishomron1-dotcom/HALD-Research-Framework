"""Computes the report's numbers with 95% intervals.  Usage: python report_stats.py review|judgement|v01"""
import json
import re
import subprocess
import sys
from itertools import product

import numpy as np


def normal(x):
    x = np.asarray(x, float)
    half = 1.96 * x.std(ddof=1) / len(x) ** 0.5
    return [x.mean(), x.mean() - half, x.mean() + half]


def review():
    from review_experiment import GRID, METRICS, SEEDS, TRAITS
    from model import Agent, Environment, Rule, simulate
    keys = ("any_review", "abandoned", "overextended", "goal_met", "retained")
    per = {}
    for name in "AB":
        per[name] = {k: np.zeros(len(SEEDS)) for k in keys}
        for (cost, alt, cap, res), (c, p, a) in product(GRID, TRAITS):
            agent = Agent(commitment=c, persistence=p, adaptability=a, capability=cap)
            env = Environment(running_cost=cost, alternative=alt, resources=res)
            out = [simulate(agent, env, s, Rule(resource_reviews=name == "B")) for s in SEEDS]
            for k in keys:
                per[name][k] += np.array([METRICS[k](o) for o in out], float) / (len(GRID) * len(TRAITS))
    return {"seeds": len(SEEDS), "conditions": len(GRID), "agents": len(TRAITS),
            "rows": {k: {"A": normal(per["A"][k]), "B": normal(per["B"][k]),
                         "diff": normal(per["B"][k] - per["A"][k])} for k in keys}}


def judgement():
    import judgement as J
    states, runs = J.collect()
    d = np.array([s["vc"] - s["va"] for s in states])
    se = np.array([s["se"] for s in states])
    target = np.array([s["target"] for s in states])
    idx = np.array([s["seed_index"] for s in states])
    n = len(J.SEEDS)
    boot = np.random.default_rng(1).multinomial(n, [1 / n] * n, 2000)
    keep, leave = d > 2 * se, d < -2 * se

    def ratio(num, den):
        a, b = np.bincount(idx, num, n), np.bincount(idx, den, n)
        draw = (boot @ a) / (boot @ b)
        return [a.sum() / b.sum(), *np.quantile(draw, [.025, .975])], draw

    out = {"seeds": n, "conditions": len(J.GRID), "states": len(d), "continue": int(keep.sum()),
           "abandon": int(leave.sum()), "rollouts": 1000, "rows": {}}
    for c in J.COMMITMENTS:
        draws = {}
        for level in (0.0, 0.33, 0.67, 1.0):
            sd = 2 ** 0.5 * 60 * (1 - level)
            gap = -d - 0.5 * c * target
            q = (gap > 0).astype(float) if sd == 0 else J.phi(gap / sd)
            cells = {"premature": ratio(q * keep, keep), "counterproductive": ratio((1 - q) * leave, leave),
                     "regret": ratio(np.where(d > 0, q, 1 - q) * np.abs(d), np.ones(len(d)))}
            res = {k: v[0] for k, v in cells.items()}
            draws[level] = {k: v[1] for k, v in cells.items()}
            closed = [J.closed_loop(r, J.noisy(c, level, 60)) for r in runs]
            for k in ("goal_met", "overextended"):
                per = np.bincount([r["seed_index"] for r in runs], [o[k] for o in closed], n) / len(J.GRID)
                res[k] = normal(per)
            out["rows"][f"{c}|{level}"] = res
    return out


def v01():
    text = subprocess.run([sys.executable, "v01/hald_spec.py"], capture_output=True, text=True, check=True).stdout
    return {"runs_per_arm": 2000, "lines": re.sub(" +", " ", text).strip().splitlines()}


if __name__ == "__main__":
    part = sys.argv[1]
    with open(f"stats_{part}.json", "w") as f:
        json.dump(globals()[part](), f, indent=1, default=float)
    print(open(f"stats_{part}.json").read())
