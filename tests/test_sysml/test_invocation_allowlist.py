"""The invocation allowlist is one pure module both layers import (design review S8)."""

from __future__ import annotations

import subprocess
import sys
from uuid import UUID, uuid5

from agentic_mbse.sysml.invocation_allowlist import (
    STANDARD_SUM_FUNCTION_ID,
    SUPPORTED_INVOCATION_IDS,
    is_supported_invocation_id,
)

#: `NumericalFunctions::sum`, the one identity `reference_use.py:61` held before the move.
SUM = UUID("6d745ea3-e265-5ddd-aa6c-b3fe29dc4272")


def test_scalar_identity_and_arity_are_explicit() -> None:
    assert STANDARD_SUM_FUNCTION_ID == SUM
    from agentic_mbse.sysml.invocation_allowlist import REAL_FUNCTIONS

    assert set(REAL_FUNCTIONS.values()) == {("max", 2), ("min", 2), ("sqrt", 1), ("floor", 1)}
    assert SUPPORTED_INVOCATION_IDS == frozenset({SUM, *REAL_FUNCTIONS})
    assert len(SUPPORTED_INVOCATION_IDS) == 5
    for ident, (name, _) in REAL_FUNCTIONS.items():
        assert is_supported_invocation_id(ident)
        assert not is_supported_invocation_id(uuid5(ident, f"RealFunctions::{name}"))
    assert is_supported_invocation_id(SUM)
    assert not is_supported_invocation_id(uuid5(SUM, "NumericalFunctions::product"))


def test_reference_use_consults_the_same_allowlist() -> None:
    from agentic_mbse.sysml import invocation_allowlist, reference_use

    assert (
        reference_use.is_supported_invocation_id is invocation_allowlist.is_supported_invocation_id
    )
    assert not hasattr(reference_use, "_STANDARD_SUM_FUNCTION_ID")


def test_importing_the_allowlist_pulls_in_no_parser() -> None:
    code = (
        "import sys, agentic_mbse.sysml.invocation_allowlist;"
        "bad = [m for m in sys.modules if m == 'syside' or m.endswith('syside_adapter') "
        "or m.endswith('reference_use')];"
        "assert not bad, bad"
    )
    subprocess.run([sys.executable, "-c", code], check=True)


def test_scalars_require_arity_and_never_expand_collections() -> None:
    from types import SimpleNamespace

    import pytest

    from agentic_mbse.errors import SemanticEvidenceError
    from agentic_mbse.sysml import reference_use
    from agentic_mbse.sysml.invocation_allowlist import REAL_FUNCTIONS

    for ident, (name, arity) in REAL_FUNCTIONS.items():
        node = SimpleNamespace(function=SimpleNamespace(element_id=ident, name=name))
        assert not reference_use._is_plural_invocation(node)
        reference_use._require_supported_invocation(node, arity)
        for count in (0, arity + 1):
            with pytest.raises(SemanticEvidenceError, match="scalar operands"):
                reference_use._require_supported_invocation(node, count)
        node.function.element_id = uuid5(ident, name)
        with pytest.raises(SemanticEvidenceError, match="not supported"):
            reference_use._require_supported_invocation(node, arity)
