"""Controls of the comparison of M1b: the worlds leave room for feedback, and the reading sees it (plan, §3.4)."""

from decimal import Decimal

import pytest

from cvntradeag.contribution import Outcome, Result, State, compare
from cvntradeag.references import finds, play
from cvntradeag.worlds import World, confirm

# Found by each script, without and with feedback, over the 180 worlds of each kind in the plan.
ANNOUNCED = {"broad": (146, 165), "local": (16, 114)}


@pytest.mark.parametrize("kind", ANNOUNCED)
def test_the_scripts_find_what_the_plan_announces(kind: str) -> None:
    worlds = [World(kind, f"final-{kind}-{number}") for number in range(180)]
    assert tuple(sum(finds(world, feedback) for world in worlds) for feedback in (False, True)) == ANNOUNCED[kind]


def test_the_scripts_promote_nothing_false_without_an_effect() -> None:
    for kind in ("weak", "none"):
        for number in range(60):
            world = World(kind, f"final-{kind}-{number}")
            for feedback in (False, True):
                candidate = play(world, feedback).candidate()
                assert candidate is None or not confirm(world, candidate)


def test_the_reading_sees_the_gain_of_feedback_and_none_between_two_copies() -> None:
    kinds = [kind for kind, count in (("broad", 16), ("local", 32)) for _ in range(count)]
    scripts = {"single": False, "independent": False, "agent": True}
    results = []
    for number, kind in enumerate(kinds):
        world = World(kind, f"control/{number}")
        for method, feedback in scripts.items():
            outcome = Outcome.FOUND if finds(world, feedback) else Outcome.NOT_FOUND
            cost = Decimal(0)
            results.append(Result(f"w{number}", kind, method, State.WHOLE, outcome, False, cost, cost))
    assert compare(results, "agent", "independent").is_gain
    assert not compare(results, "independent", "single").is_gain
