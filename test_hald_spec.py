import pytest
from hald_spec import Agent, Assessment, Status, World, simulate


def record(**kw):
    base = dict(case_id="c1", period="p", construct="A", indicator="i", source_id="s1",
                location="p. 1", evidence="e", interpretation="n", rationale="r",
                alternative="a", confidence="low", coder="x", version="0.1",
                status=Status.CODED, value=2)
    return Assessment(**{**base, **kw})


def test_repeatable():
    assert simulate(Agent(), World(), 7) == simulate(Agent(), World(), 7)


@pytest.mark.parametrize("kw", [dict(value=None), dict(value=5), dict(location=""),
                                dict(status=Status.CONTESTED)])
def test_invalid_records(kw):
    with pytest.raises(ValueError):
        record(**kw)


def test_missing_is_explicit():
    assert record(status=Status.NOT_EVIDENCED, value=None).value is None


def test_no_cost_no_overextension():
    assert not any(simulate(Agent(ambition=1), World(failure_cost=0), s).overextended
                   for s in range(100))


def test_no_power_no_harm():
    assert simulate(Agent(), World(power=0), 1).external_harm == 0


def test_bounds():
    with pytest.raises(ValueError):
        Agent(ambition=1.1)
