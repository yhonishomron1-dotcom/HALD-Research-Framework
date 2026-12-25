"""HALD computational specification v0.1 (draft). Standard library only.

Synthetic agents only. Every number here is an assumption chosen for
illustration, not an estimate from historical evidence.

Departures from the research plan (please confirm or reject):
  * `ambition` is added as a parameter (size of the target sought).
  * Persistence is represented by `commitment`.
  * Achievement is called `achievement`, to avoid clashing with adaptability (A).
"""
from __future__ import annotations

import random
from dataclasses import dataclass, replace
from enum import Enum
from statistics import mean, stdev


# ---------- 1. Evidence coding records (plan section 7) ----------
class Status(Enum):
    CODED = "coded"
    NOT_EVIDENCED = "not_evidenced"
    NOT_APPLICABLE = "not_applicable"
    CONTESTED = "contested"


@dataclass(frozen=True)
class Assessment:
    case_id: str
    period: str
    construct: str
    indicator: str
    source_id: str
    location: str
    evidence: str        # what the source says
    interpretation: str  # what the researcher infers
    rationale: str
    alternative: str
    confidence: str      # low / medium / high
    coder: str
    version: str
    status: Status
    value: int | None = None  # ordinal 0-4, only when status is CODED

    def __post_init__(self):
        if (self.status is Status.CODED) != (self.value is not None):
            raise ValueError("a value is required if, and only if, status is CODED")
        if self.value is not None and self.value not in range(5):
            raise ValueError("value must be an integer from 0 to 4")
        if self.confidence not in ("low", "medium", "high"):
            raise ValueError("confidence must be low, medium or high")
        if not (self.source_id and self.location):
            raise ValueError("every record needs a source and a location")


# ---------- 2. Model state ----------
@dataclass(frozen=True)
class Agent:
    ambition: float = 0.5       # share of resources staked per attempt
    commitment: float = 0.5     # resistance to giving up after failure
    adaptability: float = 0.5   # chance of changing method after failure
    feedback: float = 0.5       # how far failure reduces the stake
    capability: float = 0.5

    def __post_init__(self):
        if not all(0 <= v <= 1 for v in vars(self).values()):
            raise ValueError("agent parameters must lie in [0, 1]")


@dataclass(frozen=True)
class World:
    steps: int = 100
    resources: float = 100.0
    power: float = 0.5          # scales costs imposed on others
    shock_rate: float = 0.05    # chance per step that the best method changes
    failure_cost: float = 1.0   # 0 is the null condition for EXP-03


@dataclass(frozen=True)
class Outcome:
    achievement: float    # total gains from successful attempts
    external_harm: float  # cost borne by others; never netted against gains
    overextended: bool    # resources fell below 10% of the start (fixed in advance)
    abandoned: bool


# ---------- 3. Decision and feedback cycle (plan section 8.3) ----------
def simulate(agent: Agent, world: World, seed: int) -> Outcome:
    rng = random.Random(seed)
    # Draw all randomness up front so paired agents face identical conditions.
    draws = [[rng.random() for _ in range(5)] for _ in range(world.steps)]
    best, method = 0, rng.randrange(3)  # start is not assumed to be right
    resources, stake = world.resources, agent.ambition
    gains = harm = 0.0
    streak, abandoned, over = 0, False, False

    for shock, new_best, success, switch, quit_ in draws:
        if shock < world.shock_rate:
            best = (best + 1 + int(new_best * 2)) % 3
        amount = resources * stake * 0.5
        p = 0.2 + 0.4 * agent.capability + (0.3 if method == best else 0.0)
        if success < p:
            gains += amount
            resources += amount * 0.5
            stake, streak = agent.ambition, 0
        else:
            resources -= amount * world.failure_cost
            harm += amount * world.power
            streak += 1
            stake *= 1 - 0.5 * agent.feedback
            if switch < agent.adaptability:
                method = (method + 1) % 3
        if resources < 0.1 * world.resources:
            over = True
            break
        if quit_ < (1 - agent.commitment) * min(streak, 5) / 25:
            abandoned = True
            break
    return Outcome(gains, harm, over, abandoned)


# ---------- 4. Experiments (plan section 9) ----------
def paired_difference(a: Agent, b: Agent, world: World, field: str, runs: int = 2000):
    """Mean of (b - a) over shared seeds, with an approximate 95% interval."""
    d = [float(getattr(simulate(b, world, s), field))
         - float(getattr(simulate(a, world, s), field)) for s in range(runs)]
    m, half = mean(d), 1.96 * stdev(d) / runs ** 0.5
    return m, m - half, m + half


def exp_01():
    """H1: adaptability raises achievement more when commitment is high.
    Not supported if the gain at high commitment is no larger than at low."""
    for shock in (0.0, 0.05, 0.2):
        for c in (0.2, 0.8):
            base = Agent(commitment=c, adaptability=0.2)
            r = paired_difference(base, replace(base, adaptability=0.8),
                                  World(shock_rate=shock), "achievement")
            print(f"EXP-01 shock={shock:<4} commitment={c}: "
                  f"gain={r[0]:9.1f}  95% CI [{r[1]:.1f}, {r[2]:.1f}]")


def exp_03():
    """H3: discounting feedback raises the rate of overextension.
    Should vanish when failure_cost is 0 (a check, not a finding)."""
    for cost in (0.0, 0.5, 1.0):
        heeds = Agent(ambition=0.8, feedback=0.9)
        r = paired_difference(heeds, replace(heeds, feedback=0.1),
                              World(failure_cost=cost), "overextended")
        print(f"EXP-03 failure_cost={cost}: "
              f"change in rate={r[0]:.3f}  95% CI [{r[1]:.3f}, {r[2]:.3f}]")


if __name__ == "__main__":
    exp_01()
    exp_03()
