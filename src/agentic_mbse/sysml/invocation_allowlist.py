"""The invocation capability boundary: which callables the executable subset supports.

One pure module that imports no SysIDE. The reference walk (`reference_use`) refuses every
invocation of a callable outside `SUPPORTED_INVOCATION_IDS`, as the generator's ES-005 refusal
does.
"""

from __future__ import annotations

from types import MappingProxyType
from uuid import UUID

__all__ = [
    "REAL_FUNCTIONS",
    "STANDARD_SUM_FUNCTION_ID",
    "SUPPORTED_INVOCATION_IDS",
    "is_supported_invocation_id",
]

#: Reload-stable declaration identity of ``NumericalFunctions::sum`` in the SysML standard
#: library. Its spelling is not authority: a different declaration called ``sum`` is still a
#: different function and must not gain collection semantics.
STANDARD_SUM_FUNCTION_ID = UUID("6d745ea3-e265-5ddd-aa6c-b3fe29dc4272")

#: Pinned KerML RealFunctions declarations. Keep scalar arities separate from sum.
REAL_FUNCTIONS = MappingProxyType(
    {
        UUID("14dfcb86-2b2c-5777-9b55-d8a2afd77177"): ("max", 2),
        UUID("2fd02517-d997-51ea-b0a1-3900eabcc474"): ("min", 2),
        UUID("71d54bfc-1653-5d4a-b9eb-a9f1a99d000c"): ("sqrt", 1),
        UUID("0796e12c-e537-5b12-8b8d-8e597dca94f6"): ("floor", 1),
    }
)

#: Every callable an ordinary invocation may resolve to. Identity, never name, decides.
SUPPORTED_INVOCATION_IDS: frozenset[UUID] = frozenset({STANDARD_SUM_FUNCTION_ID, *REAL_FUNCTIONS})


def is_supported_invocation_id(callable_id: UUID) -> bool:
    """Whether an invocation of this declaration is inside the executable subset."""
    return callable_id in SUPPORTED_INVOCATION_IDS
