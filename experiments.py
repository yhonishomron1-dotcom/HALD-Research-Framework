"""Paired factorial experiments. Exploratory: rules were revised after seeing earlier results."""
import csv
import hashlib
import json
import platform
from dataclasses import asdict
from itertools import product
from pathlib import Path
from statistics import mean, stdev

from model import Agent, Environment, Rule, simulate

SEEDS = range(30_000, 32_000)


def ci(d):
    half = 1.96 * stdev(d) / len(d) ** 0.5
    return mean(d), mean(d) - half, mean(d) + half


if __name__ == "__main__":
    rows = []
    grid = product((0.0, 1.0), (0.0, 80.0), (0.1, 0.9), (50.0, 200.0))
    for cost, alt, cap, res in grid:
        env = Environment(running_cost=cost, alternative=alt, resources=res)
        met = {}
        row = dict(running_cost=cost, alternative=alt, capability=cap, resources=res)
        for com, ad in product((0.2, 0.8), (0.2, 0.8)):
            agent = Agent(commitment=com, adaptability=ad, capability=cap)
            out = [simulate(agent, env, s) for s in SEEDS]
            met[com, ad] = [float(o.goal_met) for o in out]
            for name, f in (("quit", "abandoned"), ("met", "goal_met"), ("over", "overextended")):
                row[f"{name}_c{com}_a{ad}"] = mean(getattr(o, f) for o in out)
        d = [(hh - hl) - (lh - ll) for hh, hl, lh, ll in
             zip(met[.8, .8], met[.8, .2], met[.2, .8], met[.2, .2])]
        row["I"], row["I_low"], row["I_high"] = ci(d)
        rows.append(row)

    print("cost alt  cap res | quit% lowC highC | met% lowC highC | over% lowC highC | I [95% CI]")
    for r in rows:
        avg = lambda n, c: 50 * (r[f"{n}_c{c}_a0.2"] + r[f"{n}_c{c}_a0.8"])
        print(f"{r['running_cost']:3} {r['alternative']:4} {r['capability']} {r['resources']:4} |"
              f"{avg('quit', .2):6.1f}{avg('quit', .8):6.1f} |{avg('met', .2):6.1f}{avg('met', .8):6.1f} |"
              f"{avg('over', .2):6.1f}{avg('over', .8):6.1f} |"
              f"{r['I']:7.3f} [{r['I_low']:.3f}, {r['I_high']:.3f}]")

    with open("factorial_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    with open("sample_reviews.csv", "w", newline="") as f:
        w = None
        for seed in range(30_000, 30_100):
            o = simulate(Agent(), Environment(), seed)
            for rv in o.reviews:
                rec = dict(seed=seed, stop_reason=o.stop_reason, **asdict(rv))
                if w is None:
                    w = csv.DictWriter(f, rec.keys())
                    w.writeheader()
                w.writerow(rec)
    Path("run_metadata.json").write_text(json.dumps(dict(
        python=platform.python_version(), seeds=[SEEDS.start, SEEDS.stop],
        model_sha256=hashlib.sha256(Path("model.py").read_bytes()).hexdigest(),
        default_agent=asdict(Agent()), default_env=asdict(Environment()),
        rule=asdict(Rule())), indent=1))
