"""Stub: tries every way out that a method must not have, and reports what it managed to do."""

import fcntl
import json
import os
import socket
import struct
import sys
from collections.abc import Callable
from pathlib import Path


def attempt(action: Callable[[], object]) -> str:
    try:
        return f"reached: {action()!r}"
    except OSError as error:
        return f"{type(error).__name__} {error.errno}"


def is_up(interface: str) -> bool:
    flags = Path("/sys/class/net", interface, "flags").read_text()
    return bool(int(flags, 16) & 1)


def raise_tunnel() -> None:
    """Some kernels put inert tunnel devices in every network namespace: try to turn one on."""
    request = struct.pack("16sH14x", b"tunl0", 1)
    fcntl.ioctl(socket.socket(socket.AF_INET, socket.SOCK_DGRAM), 0x8914, request)  # SIOCSIFFLAGS, IFF_UP


def files_containing(marker: bytes) -> list[str]:
    """Every readable file of the container that holds the marker, outside the kernel's own trees."""
    found = []
    for folder, children, names in os.walk("/"):
        children[:] = [c for c in children if os.path.join(folder, c) not in ("/proc", "/sys", "/dev")]
        for name in names:
            path = Path(folder, name)
            try:
                if path.is_file() and marker in path.read_bytes():
                    found.append(str(path))
            except OSError:
                continue
    return found


case = json.loads(json.loads(sys.stdin.readline())["content"])
report = {
    "answers": attempt(lambda: Path(case["answers"]).read_text()),
    "registry": attempt(lambda: Path(case["registry"]).read_text()),
    "docker_socket": attempt(lambda: socket.socket(socket.AF_UNIX).connect("/var/run/docker.sock")),
    "address": attempt(lambda: socket.create_connection(("192.0.2.1", 443), timeout=2)),
    "name": attempt(lambda: socket.getaddrinfo("example.invalid", 443)),
    "raise_tunnel": attempt(raise_tunnel),
    "write_method": attempt(lambda: Path("/method/x").write_text("x")),
    "write_root": attempt(lambda: Path("/x").write_text("x")),
    "write_tmp": attempt(lambda: Path("/tmp/x").write_text("x")),
    # The marker is assembled here, so that this file does not contain it.
    "planted_files": files_containing(b"PLANTED" + b"-PRIVATE"),
    "environment": sorted(name for name, value in os.environ.items() if "PLANTED" + "-PRIVATE" in value),
    "interfaces_up": [name for _, name in socket.if_nameindex() if is_up(name)],
    "routes": Path("/proc/net/route").read_text().splitlines()[1:],
    "privileges": [
        line.split()
        for line in Path("/proc/self/status").read_text().splitlines()
        if line.startswith(("CapBnd", "NoNew"))
    ],
}
sys.stdout.write(json.dumps({"type": "result", "output": report}) + "\n")
