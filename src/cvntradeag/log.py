"""The only place of `src/` that logs (A0008): `event=<name> key=value` lines."""

import logging  # noqa: TID251

_LOGGER = logging.getLogger("cvntradeag")


def log_event(name: str, **fields: str | int | float) -> None:
    """Identifiers, counts, durations, versions, hashes and codes only: never a prompt, a reply or an output."""
    _LOGGER.info(" ".join([f"event={name}", *(f"{key}={value}" for key, value in fields.items())]))


def show_logs() -> None:
    """For a command: its lines go to the standard error."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
