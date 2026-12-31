"""cvntradeAg: agentic quantitative research laboratory.

The modules of the judge are read once, here, before any of them is imported. Their version is the hash of these
bytes, and these bytes are what runs: neither a file changed since, nor a bytecode of Python, can give other rules.
"""

import hashlib
import sys
from collections.abc import Sequence
from importlib.abc import MetaPathFinder
from importlib.machinery import ModuleSpec, SourceFileLoader
from importlib.util import spec_from_file_location
from pathlib import Path
from types import CodeType

SOURCE = Path(__file__).read_bytes()
if sys._getframe().f_code != compile(SOURCE, __file__, "exec"):  # a stale bytecode of this file, the only one used
    raise ImportError("code=judge_stale")
MODULES = ("admission", "anchors", "charter", "journal", "reader", "registry", "replay", "verdict")
SOURCES = {f"{__name__}.{name}": Path(__file__).with_name(f"{name}.py").read_bytes() for name in MODULES}
# With this file, which says how they are run. `repr` keeps the limits between the modules.
JUDGE = hashlib.sha256(repr((SOURCE, SOURCES)).encode()).hexdigest()


class _Loader(SourceFileLoader):
    def get_code(self, fullname: str) -> CodeType:
        return self.source_to_code(SOURCES[fullname], self.path)


class _Finder(MetaPathFinder):
    def find_spec(self, fullname: str, path: Sequence[str] | None, target: object = None) -> ModuleSpec | None:
        if fullname not in SOURCES:
            return None
        file = str(Path(__file__).with_name(f"{fullname.rpartition('.')[2]}.py"))
        return spec_from_file_location(fullname, file, loader=_Loader(fullname, file))


sys.meta_path.insert(0, _Finder())
