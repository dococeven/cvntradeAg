"""The one opening of the sealed data of a campaign, simulated until `CVN-N018-ED-S04` (A0002 invariant 7).

The write lock of the registry is held from the first check to the end of the read: a campaign cannot fail or close
meanwhile. If the reader stops, the lock is free and the access log has an opening without a read, for good.
"""

import hashlib
from collections.abc import Callable

from cvntradeag.admission import require
from cvntradeag.journal import RegistryError, locked
from cvntradeag.registry import held


def open_once(campaign: str, source: Callable[[], bytes]) -> bytes:
    with held(campaign) as open_one:
        state = open_one.state
        state.require_unopened()
        with locked(open_one.access_log) as log:
            log.append("opening", authorization=state.authorization)
        try:
            data = source()
        except Exception:  # noqa: BLE001 -- any error of the source may quote the data; a coded one replaces it
            raise RegistryError("source_failed") from None
        require(type(data) is bytes, "source")
        with locked(open_one.access_log) as log:
            log.append("read", sha256=hashlib.sha256(data).hexdigest(), size=len(data))
        return data
