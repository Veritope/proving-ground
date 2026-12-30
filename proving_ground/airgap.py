"""Process-wide CPython sys.addaudithook firewall for zero-network, leak-free evaluation.

During model inference inside `run_airgapped(...)`, any attempt to open a network
socket or read benchmark reference-label / existing-submission files raises
`ProvingGroundAirgapViolation`.
"""
from __future__ import annotations

from contextlib import contextmanager
import sys
import threading
from typing import Callable, Iterator, TypeVar

T = TypeVar("T")

_STATE = threading.local()
_HOOK_INSTALLED = False
_HOOK_LOCK = threading.Lock()

_FORBIDDEN_PATH_TOKENS = (
    "reference_labels.jsonl",
    "dev_val_81_labels.jsonl",
    "sealed_outcomes",
    "submissions/",
)

_FORBIDDEN_SOCKET_EVENTS = frozenset(
    {
        "socket.connect",
        "socket.getaddrinfo",
        "socket.gethostbyname",
        "socket.sendto",
        "urllib.Request",
        "http.client.connect",
    }
)


class ProvingGroundAirgapViolation(RuntimeError):
    """Raised when an evaluated pipeline attempts network access or label-file peeking."""


def _audit_hook(event: str, args: tuple[object, ...]) -> None:
    if not getattr(_STATE, "active", False):
        return

    if event in _FORBIDDEN_SOCKET_EVENTS or event.startswith("socket.connect"):
        violations: list[str] = getattr(_STATE, "violations", [])
        msg = f"Outbound network event blocked during air-gapped inference: {event}"
        violations.append(msg)
        raise ProvingGroundAirgapViolation(msg)

    if event == "open" and args:
        path_str = str(args[0]).replace("\\", "/")
        for tok in _FORBIDDEN_PATH_TOKENS:
            if tok in path_str:
                violations = getattr(_STATE, "violations", [])
                msg = f"Forbidden label file access blocked during inference: {path_str}"
                violations.append(msg)
                raise ProvingGroundAirgapViolation(msg)


def _ensure_hook_installed() -> None:
    global _HOOK_INSTALLED
    with _HOOK_LOCK:
        if not _HOOK_INSTALLED:
            sys.addaudithook(_audit_hook)
            _HOOK_INSTALLED = True


@contextmanager
def airgapped_inference() -> Iterator[None]:
    """Context manager blocking network sockets and reference-label reads."""
    _ensure_hook_installed()
    prev = getattr(_STATE, "active", False)
    _STATE.active = True
    _STATE.violations = []
    try:
        yield
    finally:
        _STATE.active = prev


def run_airgapped(fn: Callable[..., T], *args: object, **kwargs: object) -> T:
    """Execute `fn(*args, **kwargs)` inside the zero-network, zero-label-peek sandbox."""
    with airgapped_inference():
        return fn(*args, **kwargs)
