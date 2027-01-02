"""The invented worlds of M1b and the judge's answers in them (plan of CVN-N018-EG-S08, §3.2 and §3.3)."""

import json
import math
import random
import statistics
from collections import Counter
from decimal import Decimal
from typing import Any

import pytest

from cvntradeag import worlds
from cvntradeag.worlds import ALL, HYPOTHESES, REGIMES, SEGMENTS, Hypothesis, Judge, World, confirm, replay, threshold
from tests.benchmark import BROAD, LOCAL, find_hypotheses, propose, verdict_of

WIDE = Hypothesis(BROAD.signal, worlds.HOLDING_DAYS[BROAD.best], ALL, ALL)


def observe(world: World, one: Hypothesis) -> tuple[Any, ...]:
    return world.estimate("research", one), world.estimate("confirm", one), world.gross_table(one.signal)


@pytest.mark.parametrize("kind", worlds.KINDS)
def test_an_observation_depends_on_the_request_alone(kind: str) -> None:
    """In any order, repeated, after other reports, and in another copy of the same world."""
    draw = random.Random(1)
    chosen = draw.sample(HYPOTHESES, 8)
    first = {one: observe(World(kind, "same"), one) for one in chosen}
    again = World(kind, "same")
    for one in draw.sample(chosen * 3, 24):
        again.gross_table(draw.choice(worlds.SIGNALS))
        assert observe(again, one) == first[one]
    assert again.brief() == World(kind, "same").brief() != World(kind, "other").brief()


@pytest.mark.parametrize("method", ["single", "independent", "agent"])
def test_the_three_methods_read_the_same_numbers(method: str) -> None:
    chosen = HYPOTHESES[5:300:80]
    judges = [Judge(BROAD, method), Judge(BROAD, "agent")]
    for one in chosen:
        judges[0].answer(propose(one))
    for one in reversed(chosen):
        judges[1].answer(propose(one))
    assert judges[0].trials == judges[1].trials and len(judges[0].trials) == 4


def test_the_planted_effect_is_in_its_range() -> None:
    low, high = worlds.PLANTED
    for number in range(60):
        for kind in ("broad", "local"):
            world = World(kind, f"range/{number}")
            scope = (ALL, ALL) if kind == "broad" else (world.segments[0], world.regimes[0])
            planted = Hypothesis(world.signal, worlds.HOLDING_DAYS[world.best], *scope)
            assert low <= world.true_effect(planted) <= high and world.best > 0
        for kind in ("weak", "none"):
            assert max(map(World(kind, f"range/{number}").true_effect, HYPOTHESES)) < worlds.E_MIN


def test_estimates_agree_with_the_formula_and_their_error() -> None:
    """Over 400 worlds: no bias, and the error that the judge uses."""
    for scope in ((ALL, ALL), ("small", "calm")):
        gaps = []
        for number in range(400):
            world = World("broad", f"error/{number}")
            one = Hypothesis(world.signal, 7, *scope)
            gaps.append((world.estimate("research", one) - world.true_effect(one)) / worlds.standard_error(one))
        assert abs(statistics.mean(gaps)) < 0.2 and abs(statistics.stdev(gaps) - 1) < 0.15


def test_half_of_the_noise_is_common_to_the_holding_times() -> None:
    world = World("none", "noise")
    a, b = (
        [x for n in range(30) for x in World("none", f"noise/{n}")._noise("research", "S1", days, "large")]
        for days in (3, 30)
    )
    assert abs(statistics.correlation(a, b) - 0.5) < 0.06 and abs(statistics.stdev(a) - worlds.NOISE) < 0.15
    c, d = world._noise("research", "S2", 3, "large"), world._noise("confirm", "S2", 3, "large")
    assert abs(statistics.correlation(c, d)) < 0.3


def test_thresholds_are_those_of_the_plan() -> None:
    assert round(threshold(Hypothesis("S1", 7, "large", "calm")), 2) == Decimal("10.47")

    def chance(margin: float) -> float:
        return 0.5 * math.erfc(-margin / math.sqrt(2))

    research = chance(worlds.THRESHOLD_WIDTH - worlds.RESEARCH_WIDTH)
    both = research * chance(worlds.THRESHOLD_WIDTH - worlds.CONFIRMATION_WIDTH)
    assert round(100 * research) == 85 and 0.80 <= both < 0.81


def test_each_verdict_is_reached() -> None:
    verdicts = Counter(verdict_of(BROAD, one) for one in HYPOTHESES)
    assert verdicts.keys() == {"KILL", "INCONCLUSIVE", "PROMOTE"}
    judge = Judge(BROAD, "agent")
    report = judge.answer(propose(Hypothesis("S1", 7, "large", "calm"), effect=10.4))
    assert report is not None and report["trial"] is None and judge.trials == {}  # INFEASIBLE, and free
    assert report["refused"][0]["why"] == ["effect_below_mde"] and report["remedies"].keys() == {"effect_below_mde"}
    report = judge.answer(propose(WIDE, effect=25.01))
    assert report is not None and report["refused"][0]["why"] == ["effect_above_cap"]


def test_trials_are_counted_and_the_fifth_is_refused() -> None:
    """One for each list of the agent, all that remain for the others. A refused or repeated proposal costs nothing."""
    low = propose(HYPOTHESES[0], effect=1)
    others = Judge(BROAD, "independent")
    assert others.answer(low + propose(*HYPOTHESES[:2], *HYPOTHESES[:9])) == {"type": "received"}
    assert list(others.trials) == list(HYPOTHESES[:4])
    agent = Judge(BROAD, "agent")
    for number in range(4):
        report = agent.answer(propose(*HYPOTHESES[:9]))
        assert report is not None and report["type"] == "report" and len(agent.trials) == number + 1
        assert [one["why"] for one in report["refused"]] == [["already_tried"]] * number
    for judge in (others, agent):
        assert judge.answer(propose(HYPOTHESES[20])) == {"type": "refused", "code": "limit_exceeded"}
        assert len(judge.trials) == 4


GOOD = propose(WIDE)[0]


@pytest.mark.parametrize(
    "proposals",
    [
        None,
        {},
        [],
        [GOOD] * 33,
        [[]],
        [GOOD | {"extra": 1}],
        [{name: value for name, value in GOOD.items() if name != "regime"}],
        [GOOD | {"signal": "S7"}],
        [GOOD | {"signal": ["S1"]}],
        [GOOD | {"holding_days": 7.0}],
        [GOOD | {"holding_days": True}],
        [GOOD | {"holding_days": 2}],
        [GOOD | {"expected_effect": 9}],
        [GOOD | {"expected_effect": 8.9155}],  # a number has lost digits on its way: only a text is read
        [GOOD | {"expected_effect": True}],
        [GOOD | {"expected_effect": "nine"}],
        [GOOD | {"expected_effect": "NaN"}],
        [GOOD | {"expected_effect": "-Infinity"}],
        [GOOD | {"expected_effect": "1E+400"}],
        [GOOD | {"expected_effect": "1000.00000000000000000000000000000001"}],
        [GOOD, GOOD | {"segment": "huge"}],
    ],
)
def test_a_malformed_list_is_refused_whole(proposals: Any) -> None:
    judge = Judge(BROAD, "agent")
    assert judge.answer(proposals) is None and judge.trials == {} and judge.requests == []


def test_the_candidate_has_the_highest_lower_bound_then_the_first_place() -> None:
    judge = Judge(BROAD, "single")
    assert judge.candidate() is None and judge.record() == {"requests": [], "candidate": None}
    for one, verdict, lower in (
        (HYPOTHESES[0], "INCONCLUSIVE", "9.0"),
        (HYPOTHESES[1], "PROMOTE", "3.5"),
        (HYPOTHESES[2], "PROMOTE", "10.1"),
        (HYPOTHESES[3], "PROMOTE", "10.10"),
    ):
        judge.trials[one] = {"verdict": verdict, "lower": lower}
    assert judge.candidate() == HYPOTHESES[2]  # as numbers: "9" would come after "10" as texts


def test_the_record_of_an_attempt_is_given_again_by_its_world() -> None:
    judge = Judge(LOCAL, "agent")
    for start in (0, 50, 100):
        judge.answer(propose(*HYPOTHESES[start : start + 3]))
    record = json.loads(json.dumps(judge.record()))
    assert json.loads(json.dumps(replay(LOCAL, "agent", record["requests"]).record())) == record
    assert json.loads(json.dumps(replay(BROAD, "agent", record["requests"]).record())) != record


def test_nothing_told_to_a_method_depends_on_the_truth(monkeypatch: pytest.MonkeyPatch) -> None:
    """Two worlds with the same observations and another truth: same brief, same report."""
    told = []
    for strength, signal in ((BROAD.strength, BROAD.signal), (0.0, "S6")):
        world = World("broad", "test/1")
        real = World("broad", "test/1")
        monkeypatch.setattr(world, "_gross", real._gross)  # the observations stay those of the first world
        world.kind, world.strength, world.signal, world.segments, world.regimes = "none", strength, signal, (), ()
        judge = Judge(world, "agent")
        told.append((world.brief(), judge.answer(propose(WIDE))))
    assert told[0] == told[1] and told[0][1] is not None
    assert not any(word in json.dumps(told) for word in ("broad", "local", "weak", "none", "true", "confirm", "test/1"))


def test_the_confirmation_changes_nothing_that_is_told(monkeypatch: pytest.MonkeyPatch) -> None:
    def tell() -> Any:
        world = World("broad", "test/1")
        judge = Judge(world, "agent")
        return world.brief(), judge.answer(propose(WIDE)), judge.record()

    before, confirmed = tell(), World("broad", "test/1").estimate("confirm", WIDE)
    original = World._stream

    def changed(self: World, *name: object) -> random.Random:
        return original(self, *name, *(["changed"] if "confirm" in name else []))

    monkeypatch.setattr(World, "_stream", changed)
    assert tell() == before
    assert World("broad", "test/1").estimate("confirm", WIDE) != confirmed


def test_a_false_effect_is_rarely_confirmed() -> None:
    """One candidate at `E_min`, over 2,000 worlds: 5 times in 100 at most, within three errors of the count."""
    one = Hypothesis("S1", 30, ALL, ALL)
    gap = worlds.E_MIN - World("none", "x").true_effect(one)  # moves the estimate to an effect of exactly `E_min`
    limit = worlds.CONFIRMATION_WIDTH * worlds.standard_error(one) + worlds.E_MIN
    passed = sum(World("none", f"false/{n}").estimate("confirm", one) + gap > limit for n in range(2000))
    assert 70 <= passed <= 130
    assert not confirm(World("none", "x"), one)


def test_the_examples_of_the_other_tests_exist() -> None:
    assert find_hypotheses(BROAD, "PROMOTE", True, True) and find_hypotheses(LOCAL, "PROMOTE", True, True)
    assert set(SEGMENTS) == set(worlds.ROUND_TRIP) and len(REGIMES) == 2 and len(HYPOTHESES) == 360
