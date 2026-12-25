"""Judgement experiment: oracle benchmark by Monte Carlo rollout. See predictions.md."""
import csv
import json
from itertools import product

import numpy as np

from model import Agent, Environment, Rule, appraise, simulate

SEEDS = range(50_000, 50_400)
LEVELS = (0.0, 0.33, 0.67, 1.0)
COMMITMENTS = (0.2, 0.8)
GRID = list(product((0.0, 1.0), (0.0, 80.0), (0.1, 0.9), (50.0, 200.0)))
RULE = Rule(resource_reviews=True)


def rollout(agent, env, state, n, rng, rule=RULE):
    """Utility of continuing from a review state (no voluntary quitting), n times."""
    res = np.full(n, state["resources"])
    gains = np.full(n, state["gains"])
    method = np.full(n, state["method"])
    best = np.full(n, state["best"])
    used = np.full(n, state["used"])
    streak = np.full(n, state["streak"])
    wins = np.tile(state["wins"], (n, 1))
    tries = np.tile(state["tries"], (n, 1))
    target, rows = state["target"], np.arange(n)
    alive = np.ones(n, bool)

    def switch():
        nonlocal method, used, res, alive
        est = (wins + 1) / (tries + 2)
        current = est[rows, method]
        est[rows, method] = -np.inf
        other = est.argmax(1)
        go = (alive & (used >= rule.min_trials) & (est[rows, other] > current + rule.margin)
              & (rng.random(n) < agent.adaptability))
        method = np.where(go, other, method)
        used = np.where(go, 0, used)
        res = np.where(go, res * (1 - env.switch_cost), res)
        alive &= res >= 0.1 * env.resources

    switch()                                   # rest of the step in which the review happened
    for _ in range(state["step"], env.steps):
        if not alive.any():
            break
        shock = alive & (rng.random(n) < env.shock_rate)
        best = np.where(shock, (best + 1 + rng.integers(0, 2, n)) % 3, best)
        stake = (0.05 + 0.45 * agent.risk_tolerance) * (1 - agent.feedback * np.minimum(streak, 5) / 10)
        res = np.where(alive, np.maximum(0, res - env.running_cost), res)
        amount = np.where(alive, res * stake, 0)
        win = rng.random(n) < 0.2 + 0.4 * agent.capability + 0.3 * (method == best)
        wins[alive] *= rule.memory
        tries[alive] *= rule.memory
        wins[rows, method] += win & alive
        tries[rows, method] += alive
        used += alive
        gains += np.where(win, amount * (1 - env.diminishing * np.minimum(1, gains / target)), 0)
        res += np.where(win, amount * 0.5, -amount * env.failure_cost)
        streak = np.where(alive, np.where(win, 0, streak + 1), streak)
        alive &= (gains < target) & (res >= 0.1 * env.resources)
        switch()
    return target * (gains >= target) + res


def phi(x):
    from math import erf
    return 0.5 * (1 + np.vectorize(erf)(x / 2 ** 0.5))


def collect(n_rollouts=1000):
    """One never-quit trajectory per run gives every review state any judge could meet."""
    states, runs = [], []
    for c, (cost, alt, cap, res) in enumerate(GRID):
        agent = Agent(capability=cap)
        env = Environment(running_cost=cost, alternative=alt, resources=res)
        for k, seed in enumerate(SEEDS):
            found = []
            final = simulate(agent, env, seed, RULE, probe=found.append)
            for s in found:
                u = rollout(agent, env, s, n_rollouts, np.random.default_rng([seed, c, s["step"]]))
                s.update(run=len(runs), seed_index=k, cond=c, seed=seed,
                         vc=u.mean(), se=u.std(ddof=1) / n_rollouts ** 0.5,
                         va=env.alternative + env.salvage * s["resources"])
            states += found
            runs.append(dict(cond=c, seed_index=k, env=env, agent=agent, final=final, states=found))
    return states, runs


def closed_loop(run, decide):
    """Outcome if the agent quits at the first review where decide() says so."""
    for s in run["states"]:
        if decide(run, s):
            return dict(abandoned=1, goal_met=0, overextended=0,
                        retained=s["resources"] / run["env"].resources)
    f = run["final"]
    return dict(abandoned=0, goal_met=float(f.goal_met), overextended=float(f.overextended),
                retained=f.final_resources)


def formula(commitment):
    def decide(run, s):
        a = Agent(capability=run["agent"].capability, commitment=commitment)
        return appraise(a, run["env"], s["step"], s["p"], s["resources"], s["gains"], s["target"]).abandon
    return decide


def noisy(commitment, level, scale):
    def decide(run, s):
        e = np.random.default_rng([s["seed"], s["cond"], s["step"], 7]).standard_normal(2)
        sd = scale * (1 - level)
        return s["vc"] + sd * e[0] < s["va"] + sd * e[1] - 0.5 * commitment * s["target"]
    return decide


def main():
    states, runs = collect()
    d = np.array([s["vc"] - s["va"] for s in states])
    se = np.array([s["se"] for s in states])
    target = np.array([s["target"] for s in states])
    idx = np.array([s["seed_index"] for s in states])
    keep, leave = d > 2 * se, d < -2 * se
    print(f"states={len(d)} oracle continue={keep.sum()} abandon={leave.sum()} "
          f"indifferent={len(d) - keep.sum() - leave.sum()}")
    boot = np.random.default_rng(1).multinomial(len(SEEDS), [1 / len(SEEDS)] * len(SEEDS), 2000)

    def by_seed(x):
        return np.bincount(idx, x, len(SEEDS))

    def measures(q, mask):                  # q = probability of abandoning, per state
        regret = np.where(d > 0, q, 1 - q) * np.abs(d)
        return {"premature": (by_seed(q * (keep & mask)), by_seed(keep & mask)),
                "counterproductive": (by_seed((1 - q) * (leave & mask)), by_seed(leave & mask)),
                "regret": (by_seed(regret * mask), by_seed(mask))}

    def prob(c, level, scale):
        sd = 2 ** 0.5 * scale * (1 - level)
        gap = -d - 0.5 * c * target
        return (gap > 0).astype(float) if sd == 0 else phi(gap / sd)

    def formula_q(c):
        f = formula(c)
        return np.array([f(r, s) for r in runs for s in r["states"]], float)

    rows = []
    all_states = np.ones(len(d), bool)
    for c in COMMITMENTS:
        arms = [(f"J={j}", prob(c, j, 60), noisy(c, j, 60)) for j in LEVELS]
        arms.append(("formula", formula_q(c), formula(c)))
        for name, q, decide in arms:
            row = dict(commitment=c, arm=name)
            for m, (num, den) in measures(q, all_states).items():
                row[m] = num.sum() / den.sum()
            out = [closed_loop(r, decide) for r in runs]
            for m in out[0]:
                row[m] = np.mean([o[m] for o in out])
            rows.append(row)
            print(" ".join(f"{k}={v:.3f}" if not isinstance(v, str) else f"{k}={v}" for k, v in row.items()))

    print("J=1 minus J=0, fixed states, 95% bootstrap over seeds")
    for scale in (30, 60, 120):
        diffs = {}
        for c in COMMITMENTS:
            lo, hi = measures(prob(c, 0, scale), all_states), measures(prob(c, 1, scale), all_states)
            for m in lo:
                draw = (boot @ hi[m][0]) / (boot @ hi[m][1]) - (boot @ lo[m][0]) / (boot @ lo[m][1])
                point = hi[m][0].sum() / hi[m][1].sum() - lo[m][0].sum() / lo[m][1].sum()
                diffs[c, m] = (point, draw)
                print(f" scale={scale} c={c} {m:18}{point:8.3f} "
                      f"[{np.quantile(draw, .025):.3f}, {np.quantile(draw, .975):.3f}]")

    print("Strata (commitment, J): regret")
    cond = np.array([s["cond"] for s in states])
    strata = []
    for (label, col), c in product((("capability", 2), ("resources", 3)), COMMITMENTS):
        for value in sorted({g[col] for g in GRID}):
            mask = np.isin(cond, [i for i, g in enumerate(GRID) if g[col] == value])
            for j in LEVELS:
                vals = {m: n.sum() / max(1, q.sum()) for m, (n, q) in measures(prob(c, j, 60), mask).items()}
                strata.append(dict(stratum=label, value=value, commitment=c, judgement=j, **vals))
            print(f" {label}={value} c={c}",
                  " ".join(f"{r['regret']:.2f}" for r in strata[-4:]))

    # Benchmark stability: a fresh, larger set of rollouts on a random subset of states.
    pick = np.random.default_rng(2).choice(len(states), 300, replace=False)
    flips = 0
    for i in pick:
        s = states[i]
        run = runs[s["run"]]
        u = rollout(run["agent"], run["env"], s, 8000, np.random.default_rng([s["seed"], 999, s["step"]]))
        flips += abs(d[i]) > 2 * se[i] and (u.mean() > s["va"]) != (d[i] > 0)
    print(f"oracle stability: {flips} of 300 clear decisions reversed with 8000 fresh rollouts")

    for name, data in (("judgement_results.csv", rows), ("judgement_strata.csv", strata)):
        with open(name, "w", newline="") as f:
            w = csv.DictWriter(f, data[0].keys())
            w.writeheader()
            w.writerows(data)


if __name__ == "__main__":
    main()
