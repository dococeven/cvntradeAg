"""Attempts of M1b without a container or a model: the real protocols, broker and judge, with scripted replies."""

import json
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any

from cvntradeag import m0, m1b, worlds
from cvntradeag.attempts import COMPLETED, Attempt, Row
from cvntradeag.bench import AttemptEnded, Broker, Client, Model, ModelError, ModelReply, ModelRequest, allowed_calls
from cvntradeag.research import main as research
from cvntradeag.worlds import HYPOTHESES, Hypothesis, Judge, World, confirm, threshold

BROAD, LOCAL = World("broad", "test/1"), World("local", "test/2")


def propose(*hypotheses: Hypothesis, effect: float | str | None = None) -> list[dict[str, Any]]:
    """As a method sends them to the judge. By default, each effect is exactly at its threshold."""
    return [
        {**one._asdict(), "expected_effect": str(threshold(one) if effect is None else effect)} for one in hypotheses
    ]


def as_reply(*hypotheses: Hypothesis, effect: str | None = None) -> str:
    """As the model writes them: `effect` is the text of a JSON number."""
    items = [json.dumps({**one, "expected_effect": 0, "reason": "r"}) for one in propose(*hypotheses)]
    effects = [one["expected_effect"] for one in propose(*hypotheses, effect=effect)]
    written = [
        i.replace('"expected_effect": 0', f'"expected_effect": {e}') for i, e in zip(items, effects, strict=True)
    ]
    return f'{{"proposals": [{", ".join(written)}]}}'


def verdict_of(world: World, hypothesis: Hypothesis) -> str:
    judge = Judge(world, "single")
    judge.answer(propose(hypothesis))
    return str(judge.trials[hypothesis]["verdict"])


def find_hypotheses(world: World, verdict: str, is_true: bool, confirmed: bool) -> list[Hypothesis]:
    return [
        one
        for one in HYPOTHESES
        if (world.true_effect(one) > worlds.E_MIN) == is_true
        and verdict_of(world, one) == verdict
        and confirm(world, one) == confirmed
    ]


class Cut(str):
    """A reply that the provider stopped at its ceiling."""


def scripted(*texts: str | None, output_tokens: int = 50, model: str = m0.MODEL) -> Client:
    """The replies in order, the last one again and again. None: the provider fails."""
    left = list(texts)

    def call(request: ModelRequest) -> ModelReply:
        text = left.pop(0) if len(left) > 1 else left[0]
        if text is None:
            raise ModelError
        return ModelReply(model, text, 100, output_tokens, "max_tokens" if isinstance(text, Cut) else "end_turn")

    return call


def solve_in_process(code: Path, case: str, broker: Broker, method: str) -> tuple[str, Any, float]:
    """Stands for `bench._run`. Every message goes through JSON, as between the container and the bench."""

    def try_list(proposals: list[dict[str, Any]]) -> Any:
        return json.loads(json.dumps(broker.try_proposals(json.loads(json.dumps(proposals)))))

    outcome = COMPLETED
    try:
        research.solve(method, case, broker.ask, try_list)
    except AttemptEnded as ended:
        outcome = ended.outcome
    return outcome, None, time.monotonic()


def attempt(world: World, method: str, client: Client) -> Row:
    """One attempt, as its record would be read."""
    limits, begin = m1b.limits(), time.monotonic()
    judge = Judge(world, method)
    broker = Broker(Model(m0.MODEL, m0.PARAMETERS, client), limits, allowed_calls(method, limits), begin + 600, judge)
    outcome, output, _ = solve_in_process(Path(), world.brief(), broker, method)
    record = {
        "attempt": f"w.{method}.1",
        "outcome": outcome,
        "seconds": 1.0,
        "calls": broker.calls,
        "input_tokens": broker.input_tokens,
        "output_tokens": broker.output_tokens,
        "cost": broker.cost(),
        "refusals": broker.refusals,
        "exchanges": broker.exchanges,
        "output": output,
        "judgement": judge.record(),
    }
    return Row(Attempt("w", method, 1), outcome, json.loads(json.dumps(record)))


BATCH: dict[str, Any] = {
    "model": {"name": m0.MODEL},
    "limits": {name: str(value) for name, value in asdict(m1b.limits()).items()},
}
