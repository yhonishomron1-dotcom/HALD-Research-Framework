"""HALD-03 v0.2 behavioural dynamics engine. Synthetic agents; every number is an assumption."""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, replace


THRESHOLDS = (0.75, 0.5, 0.25)


@dataclass(frozen=True)
class Agent:
    ambition: float = 0.5        # size of objective: target = ambition * 3 * starting resources
    risk_tolerance: float = 0.5  # share of resources staked
    commitment: float = 0.5      # how poor the prospects can get before the objective is dropped
    persistence: float = 0.5     # consecutive failures tolerated before prospects are reviewed
    adaptability: float = 0.5    # chance of acting on evidence that another method is better
    capability: float = 0.5      # skill, independent of which method fits
    judgement: float = 0.5       # 1 = no personal bias in estimating success
    feedback: float = 0.5        # how far a failure streak reduces the stake

    def __post_init__(self):
        if not all(0 <= v <= 1 for v in vars(self).values()):
            raise ValueError("agent parameters must lie in [0, 1]")


@dataclass(frozen=True)
class Environment:
    steps: int = 100
    resources: float = 100.0
    shock_rate: float = 0.05
    switch_cost: float = 0.02    # share of resources lost when changing method
    failure_cost: float = 1.0
    power: float = 0.5
    running_cost: float = 0.5    # paid every step the objective is pursued
    alternative: float = 20.0    # value of the other objective, in resource units
    salvage: float = 0.8         # share of resources recovered on quitting
    diminishing: float = 0.5     # fall in gain per success as the goal is approached


@dataclass(frozen=True)
class Rule:
    min_trials: int = 5
    margin: float = 0.1          # how much better an alternative must look
    memory: float = 0.95         # discounting of old evidence
    resource_reviews: bool = False   # False = Model A (control), True = Model B

    def __post_init__(self):
        if self.min_trials < 1 or not 0 < self.memory <= 1 or self.margin < 0:
            raise ValueError("invalid decision rule")


@dataclass(frozen=True)
class Review:
    step: int
    p_success: float             # as perceived by the agent
    value_continue: float
    value_abandon: float
    commitment_cost: float
    abandon: bool
    drivers: tuple[str, ...]     # factors whose removal alone would reverse a decision to quit
    trigger: str = ""            # behavioural, resource or both


def _at_least(k: int, n: int, p: float) -> float:
    return sum(math.comb(n, i) * p**i * (1 - p) ** (n - i) for i in range(k, n + 1))


def appraise(agent, env, step, p, resources, gains, target) -> Review:
    """Approximation: assumes today's stake and success rate persist."""
    steps_left = env.steps - step
    if env.running_cost:
        steps_left = min(steps_left, int(resources / env.running_cost))
    amount = resources * (0.05 + 0.45 * agent.risk_tolerance)
    per_success = amount * (1 - env.diminishing * gains / target)
    needed = math.ceil((target - gains) / per_success) if per_success > 0 else steps_left + 1
    chance = _at_least(needed, steps_left, p)
    duration = min(steps_left, needed / p)
    running = env.running_cost * duration                                  # C_F
    risk = duration * amount * env.failure_cost * (1 - p) * 0.2            # C_R, damped
    keep = max(0.0, resources - running - risk)
    goal = chance * target
    quit_value = env.alternative + env.salvage * resources                 # V_A
    bond = 0.5 * agent.commitment * target                                 # C_commitment
    abandon = goal + keep < quit_value - bond
    drivers = []
    if abandon:
        tests = {
            "low_probability": target + keep >= quit_value - bond,
            "running_cost": goal + max(0.0, resources - risk) >= quit_value - bond,
            "risk": goal + max(0.0, resources - running) >= quit_value - bond,
            "alternative": goal + keep >= quit_value - env.alternative - bond,
        }
        drivers = [name for name, reverses in tests.items() if reverses]
    return Review(step, chance, goal + keep, quit_value, bond, abandon, tuple(drivers))


@dataclass(frozen=True)
class Outcome:
    achievement: float
    goal_met: bool
    external_harm: float         # H only; D, S, I and R need institutions and groups
    overextended: bool           # resources below 10% of start
    abandoned: bool
    switches: int
    stop_reason: str             # goal_met, chose_to_abandon, exhausted or out_of_time
    reviews: tuple[Review, ...]
    final_resources: float       # share of starting resources, before any salvage
    crossed: tuple[float, ...]   # resource thresholds reached, recorded in both models


def simulate(agent: Agent, env: Environment, seed: int, rule: Rule = Rule(),
             probe=None) -> Outcome:
    """With a probe, review states are reported to it and the agent never quits."""
    rng = random.Random(seed)
    method = rng.randrange(3)
    draws = [[rng.random() for _ in range(4)] for _ in range(env.steps)]
    best, resources = 0, env.resources
    target = agent.ambition * 300            # independent of starting resources
    bias = (rng.random() - 0.5) * (1 - agent.judgement)
    reviews: list[Review] = []
    crossed: list[float] = []
    wins, tries = [0.0] * 3, [0.0] * 3
    used = 0                     # undiscounted trials of the current method
    gains = harm = 0.0
    streak = since_review = switches = 0
    met, over, quit_ = target == 0, False, False

    def estimate(m):
        return (wins[m] + 1) / (tries[m] + 2)

    for step, (shock, new_best, luck, switch) in enumerate(draws):
        if met:
            break
        if shock < env.shock_rate:
            best = (best + 1 + int(new_best * 2)) % 3
        base = 0.05 + 0.45 * agent.risk_tolerance
        stake = base * (1 - agent.feedback * min(streak, 5) / 10)
        resources = max(0.0, resources - env.running_cost)
        amount = resources * stake
        success = luck < 0.2 + 0.4 * agent.capability + (0.3 if method == best else 0)
        wins = [w * rule.memory for w in wins]
        tries = [t * rule.memory for t in tries]
        wins[method] += success
        tries[method] += 1
        used += 1
        if success:
            gains += amount * (1 - env.diminishing * min(1.0, gains / target))
            resources += amount * 0.5
            streak = since_review = 0
        else:
            resources -= amount * env.failure_cost
            harm += amount * env.power
            streak += 1
            since_review += 1
        met = gains >= target
        over = resources < 0.1 * env.resources
        new = [t for t in THRESHOLDS if t not in crossed and resources <= t * env.resources]
        crossed += new                       # each threshold counts once per run
        if met or over:
            break

        # Persistence sets WHEN to review; commitment sets the decision at review.
        behavioural = since_review >= 2 + round(agent.persistence * 10)
        resource = rule.resource_reviews and bool(new)
        if behavioural or resource:          # at most one review per step
            p = min(0.99, max(0.01, estimate(method) + bias))
            trigger = "both" if behavioural and resource else "resource" if resource else "behavioural"
            review = appraise(agent, env, step + 1, p, resources, gains, target)
            reviews.append(replace(review, trigger=trigger))
            if probe is not None:
                probe(dict(step=step + 1, resources=resources, gains=gains, method=method,
                           used=used, wins=list(wins), tries=list(tries), streak=streak,
                           best=best, target=target, p=p))
            elif review.abandon:
                quit_ = True
                break
            if behavioural:                  # resource reviews leave the streak count alone
                since_review = 0

        # Adaptability: change method only if another one looks clearly better.
        other = max((m for m in range(3) if m != method), key=estimate)
        if (used >= rule.min_trials and estimate(other) > estimate(method) + rule.margin
                and switch < agent.adaptability):
            method, used = other, 0
            resources *= 1 - env.switch_cost
            switches += 1
            over = resources < 0.1 * env.resources
            if over:
                break
    reason = ("goal_met" if met else "chose_to_abandon" if quit_
              else "exhausted" if over else "out_of_time")
    return Outcome(gains, met, harm, over, quit_, switches, reason, tuple(reviews),
                   resources / env.resources, tuple(crossed))
