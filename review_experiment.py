"""Model A (streak reviews) against Model B (streak and resource reviews). See predictions.md."""
import csv
import hashlib
import json
import platform
from dataclasses import asdict
from itertools import product
from pathlib import Path
from statistics import mean, stdev

from model import Agent, Environment, Rule, simulate

SEEDS = range(40_000, 42_000)
GRID = list(product((0.0, 1.0), (0.0, 80.0), (0.1, 0.9), (50.0, 200.0)))
TRAITS = list(product((0.2, 0.8), repeat=3))   # commitment, persistence, adaptability
METRICS = {
    "reviews": lambda o: len(o.reviews),
    "any_review": lambda o: bool(o.reviews),
    "reached_75": lambda o: 0.75 in o.crossed,
    "reached_50": lambda o: 0.5 in o.crossed,
    "reached_25": lambda o: 0.25 in o.crossed,
    "abandoned": lambda o: o.abandoned,
    "goal_met": lambda o: o.goal_met,
    "overextended": lambda o: o.overextended,
    "retained": lambda o: o.final_resources,
}


def ci(d):
    half = 1.96 * stdev(d) / len(d) ** 0.5
    return f"{mean(d):8.4f} [{mean(d) - half:.4f}, {mean(d) + half:.4f}]"


def main():
    # data[model][metric][traits] = per-seed values averaged over the 16 conditions
    data, rows = {}, []
    for name in "AB":
        rule = Rule(resource_reviews=name == "B")
        data[name] = {m: {t: [0.0] * len(SEEDS) for t in TRAITS} for m in METRICS}
        for (cost, alt, cap, res), t in product(GRID, TRAITS):
            agent = Agent(commitment=t[0], persistence=t[1], adaptability=t[2], capability=cap)
            env = Environment(running_cost=cost, alternative=alt, resources=res)
            out = [simulate(agent, env, s, rule) for s in SEEDS]
            row = dict(model=name, running_cost=cost, alternative=alt, capability=cap,
                       resources=res, commitment=t[0], persistence=t[1], adaptability=t[2])
            for m, f in METRICS.items():
                vals = [float(f(o)) for o in out]
                row[m] = mean(vals)
                data[name][m][t] = [x + v / len(GRID) for x, v in zip(data[name][m][t], vals)]
            every = [r for o in out for r in o.reviews]
            row["reviews_continue"] = sum(not r.abandon for r in every)
            row["reviews_abandon"] = sum(r.abandon for r in every)
            rows.append(row)

    def avg(model, metric, **fix):
        keys = [t for t in TRAITS if all(t["cpa".index(k)] == v for k, v in fix.items())]
        return [mean(x) for x in zip(*(data[model][metric][t] for t in keys))]

    def sub(a, b):
        return [x - y for x, y in zip(a, b)]

    print("Means: A, B, and paired B-A")
    for m in METRICS:
        a, b = avg("A", m), avg("B", m)
        print(f"{m:13}{mean(a):8.4f}{mean(b):8.4f}  {ci(sub(b, a))}")
    for model in "AB":
        print(f"Model {model}")
        print("  H3 abandon, c0.2-c0.8 ", ci(sub(avg(model, "abandoned", c=.2), avg(model, "abandoned", c=.8))))
        print("  H4 overext, c0.8-c0.2 ", ci(sub(avg(model, "overextended", c=.8), avg(model, "overextended", c=.2))))
        for m in ("abandoned", "overextended"):
            print(f"  H5 persistence on {m:13}", ci(sub(avg(model, m, p=.8), avg(model, m, p=.2))))

    def interaction(model):
        g = lambda c, a: avg(model, "goal_met", c=c, a=a)
        return sub(sub(g(.8, .8), g(.8, .2)), sub(g(.2, .8), g(.2, .2)))

    ia, ib = interaction("A"), interaction("B")
    print("H6 I(A)  ", ci(ia), "\nH6 I(B)  ", ci(ib), "\nH6 B-A   ", ci(sub(ib, ia)))

    with open("review_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    Path("review_metadata.json").write_text(json.dumps(dict(
        python=platform.python_version(), seeds=[SEEDS.start, SEEDS.stop],
        model_sha256=hashlib.sha256(Path("model.py").read_bytes()).hexdigest(),
        default_env=asdict(Environment())), indent=1))


if __name__ == "__main__":
    main()
