from pathlib import Path

import numpy as np
import pytest

from evidence import Assessment, Status
from judgement import RULE, closed_loop, formula, rollout
from model import Agent, Environment, Rule, appraise, simulate


def test_repeatable():
    assert simulate(Agent(), Environment(), 3) == simulate(Agent(), Environment(), 3)


def test_zero_adaptability_never_switches():
    assert all(simulate(Agent(adaptability=0), Environment(), s).switches == 0 for s in range(200))


def test_commitment_raises_the_bar_for_quitting():
    env = Environment(alternative=0)
    low, high = (appraise(Agent(commitment=c), env, 50, 0.05, 100, 0, 150) for c in (0, 1))
    assert low.abandon and not high.abandon


def test_hopeless_costly_case_with_good_alternative_is_abandoned():
    env = Environment(alternative=300, running_cost=2)
    assert appraise(Agent(commitment=1), env, 90, 0.01, 20, 0, 150).abandon


def test_certain_cheap_success_is_not_abandoned():
    env = Environment(running_cost=0, alternative=0)
    assert not appraise(Agent(commitment=0), env, 1, 0.99, 200, 0, 150).abandon


def test_no_switch_before_enough_evidence():
    env = Environment(steps=4)
    assert all(simulate(Agent(adaptability=1), env, s).switches == 0 for s in range(200))


def test_no_power_no_harm():
    assert simulate(Agent(), Environment(power=0), 1).external_harm == 0


def test_invalid_inputs():
    with pytest.raises(ValueError):
        Agent(ambition=2)
    with pytest.raises(ValueError):
        Rule(min_trials=0)


def test_evidence_needs_value_only_when_coded():
    fields = ["c", "p", "A", "i", "s", "p. 1", "e", "n", "r", "a", "low", "x", "0.2"]
    Assessment(*fields, Status.NOT_EVIDENCED)
    with pytest.raises(ValueError):
        Assessment(*fields, Status.CODED)
    with pytest.raises(ValueError):
        Assessment(*fields, Status.CODED, 2.0)
    with pytest.raises(ValueError):
        Assessment("", *fields[1:], Status.NOT_EVIDENCED)


def test_simulation_is_isolated_from_evidence():
    source = Path(__file__).with_name("model.py").read_text()
    assert "import evidence" not in source and "from evidence" not in source


def test_resource_reviews_are_off_by_default_and_once_per_step():
    for s in range(300):
        a = simulate(Agent(), Environment(), s)
        b = simulate(Agent(), Environment(), s, Rule(resource_reviews=True))
        assert all(r.trigger == "behavioural" for r in a.reviews)
        assert len({r.step for r in b.reviews}) == len(b.reviews)
        assert len(set(b.crossed)) == len(b.crossed)
        assert sum(r.trigger != "behavioural" for r in b.reviews) <= 3


def test_vector_rollout_matches_scalar_model():
    """From the initial state, the two implementations should give the same mean utility."""
    for env in (Environment(), Environment(resources=200, running_cost=1, shock_rate=0.2)):
        agent = Agent()
        scalar = []
        for seed in range(12000):
            o = simulate(agent, env, seed, probe=lambda s: None)
            scalar.append(150 * o.goal_met + o.final_resources * env.resources)
        vector = []
        for best_start in range(3):          # the scalar model starts on a random method
            state = dict(step=0, resources=env.resources, gains=0.0, method=best_start, used=0,
                         wins=[0.0] * 3, tries=[0.0] * 3, streak=0, best=0, target=150.0)
            vector.append(rollout(agent, env, state, 4000, np.random.default_rng(best_start)))
        vector = np.concatenate(vector)
        se = (np.var(scalar) / len(scalar) + vector.var() / len(vector)) ** 0.5
        assert abs(np.mean(scalar) - vector.mean()) < 4 * se


def test_reconstructed_outcomes_match_direct_simulation():
    env = Environment(resources=200, alternative=80)
    for seed in range(200):
        found = []
        final = simulate(Agent(), env, seed, RULE, probe=found.append)
        run = dict(env=env, agent=Agent(), final=final, states=found)
        direct = simulate(Agent(), env, seed, RULE)
        rebuilt = closed_loop(run, formula(0.5))
        assert rebuilt["abandoned"] == direct.abandoned
        assert rebuilt["goal_met"] == direct.goal_met
        assert rebuilt["retained"] == pytest.approx(direct.final_resources)
