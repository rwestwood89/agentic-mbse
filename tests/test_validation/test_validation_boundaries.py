"""Exercise native diagnostics and the limits of design arithmetic on real files."""

from types import SimpleNamespace

from agentic_mbse.sysml.constraint_extraction import _inheritance_index
from agentic_mbse.sysml.types import ValidationCode
from agentic_mbse.validation.common import QualityCheckResult, print_result
from agentic_mbse.validation.level1_syntax import validate_syntax
from agentic_mbse.validation.level2_structure import validate_structure
from agentic_mbse.validation.level6_architecture import validate_architecture


def _write(path, body):
    path.mkdir(exist_ok=True)
    (path / "sample.sysml").write_text("package P { private import ScalarValues::*; " + body + " }")
    return str(path)


def test_unknown_type_fails_level_one(tmp_path):
    result = validate_syntax(_write(tmp_path, "part p : Missing;"))
    assert not result.success
    assert any("sema/reference-error" in x and "Missing" in x for x in result.issues)


def test_rename_binds_only_the_selected_formal(tmp_path):
    result = validate_structure(
        _write(
            tmp_path,
            """
        calc def Diff { in a : Real; in b : Real; return r : Real = a - b; }
        part p { calc only_b : Diff { in custom redefines b = 1.0; } }
    """,
        )
    )
    missing = [x for x in result.structured_issues if x.code == ValidationCode.UNBOUND_INPUT]
    assert len(missing) == 1 and "input 'a'" in missing[0].message
    assert any(
        x.code == ValidationCode.LITERAL_BINDING and "'b'" in x.message
        for x in result.structured_issues
    )


def test_no_matching_design_directory_is_visible(tmp_path):
    result = validate_architecture(_write(tmp_path, "part p { attribute x : Real; }"))
    assert result.metrics["Design attrs checked"] == 0
    assert any("designs/" in w for w in result.warnings)


def test_pure_chain_and_calc_input_alias_are_not_arithmetic(tmp_path):
    _write(
        tmp_path / "designs",
        """
        part p {
          part a { part b { attribute c : Real = 4.0; } }
          attribute relayed : Real = a.b.c;
          attribute another : Real = a.b.c * 2.0;
          calc apply : Lib::Copy { in attribute :>> x = a.b.c; }
        }""",
    )
    (tmp_path / "library").mkdir()
    (tmp_path / "library" / "calc.sysml").write_text(
        "package Lib { private import ScalarValues::*; calc def Copy { in attribute x : Real; return y : Real = x; } }"
    )
    assert validate_syntax(str(tmp_path)).success
    result = validate_architecture(str(tmp_path))
    assert sorted((i.code.value, i.element_name) for i in result.structured_issues) == [
        ("L6_DESIGN_ATTR_UNEXTRACTABLE", "P::p::another"),
        ("V2_DYNAMIC_EXPRESSION", "P::p::another"),
    ]


def test_formula_chain_needs_assigned_noncyclic_numeric_inputs(tmp_path):
    models = _write(
        tmp_path / "designs",
        """
        part p {
            attribute x : Real = 2.0;
            attribute y : Real = x * x;
            attribute area : Real = y + x;
            attribute zero : Real = x - x;
            attribute bad : Real = x / zero;
            attribute u : Real = v + x;
            attribute v : Real = u + x;
            attribute selfref : Real = selfref + x;
        }""",
    )
    result = validate_architecture(models)
    assert {
        i.element_name
        for i in result.structured_issues
        if i.code == ValidationCode.L6_DESIGN_ATTR_UNEXTRACTABLE
    } == {"P::p::bad", "P::p::u", "P::p::v", "P::p::selfref"}
    assert not any(i.code == ValidationCode.L6_CHECK_ERROR for i in result.structured_issues)


def test_verbose_shows_each_issue_and_warning(capsys):
    result = QualityCheckResult(
        1,
        "diagnostics",
        False,
        issues=[f"error {i}" for i in range(7)],
        warnings=[f"warn {i}" for i in range(5)],
    )
    print_result(result)
    preview = capsys.readouterr().out
    assert "error 6" not in preview and "warn 4" not in preview
    print_result(result, verbose=True)
    full = capsys.readouterr().out
    assert "error 6" in full and "warn 4" in full and "more" not in full


def test_inheritance_scan_is_once_per_context_and_uses_identity():
    class Context:
        reads = 0

        def __init__(self, name):
            self.qualified_name = name

        @property
        def features(self):
            self.reads += 1
            return [first, first, second]

    owner, z, a = Context("own"), Context("z"), Context("a")
    first = SimpleNamespace(owner=owner)
    second = SimpleNamespace(owner=z)
    equal_but_distinct = SimpleNamespace(owner=owner)
    assert _inheritance_index([first, second, equal_but_distinct], [owner, z, a]) == {
        id(first): ["a", "z"],
        id(second): ["a", "own"],
        id(equal_but_distinct): [],
    }
    assert [c.reads for c in (owner, z, a)] == [1, 1, 1]


def test_labels_can_be_declared_or_inherited(tmp_path):
    (tmp_path / "library").mkdir()
    (tmp_path / "library" / "unit.sysml").write_text(
        "package Lib { private import ScalarValues::*; part def Unit { attribute label : String; } }"
    )
    _write(
        tmp_path / "designs",
        """
        part aunit : Lib::Unit { attribute :>> label = "PV"; }
        part bunit : Lib::Unit { :>> label = "solar"; }
        part cunit {
            attribute serial : String = "021";
            attribute unused : String = "";
            attribute number : Real = 21.0;
        }
        """,
    )
    assert validate_syntax(str(tmp_path)).success
    result = validate_architecture(str(tmp_path))
    assert result.success, result.issues
    # Bare :>> is a ReferenceUsage. The four AttributeUsages are still counted.
    assert result.metrics["Design attrs checked"] == 4


def test_labels_are_never_numeric_operands(tmp_path):
    models = _write(
        tmp_path / "designs",
        """
        part p {
            attribute serial : String = "021";
            attribute missing : String;
            attribute bad : Real = "PV";
            attribute digits : Real = "12";
            attribute from_label : Real = serial * 2.0;
            attribute quoted : Real = "2" * 3.0;
            attribute good : Real = 2 * 3.0;
        }
        """,
    )
    issues = validate_architecture(models).structured_issues
    assert sorted((i.code.value, i.element_name) for i in issues) == [
        ("L6_DESIGN_ATTR_INCOMPLETE", "P::p::missing"),
        ("L6_DESIGN_ATTR_UNEXTRACTABLE", "P::p::bad"),
        ("L6_DESIGN_ATTR_UNEXTRACTABLE", "P::p::digits"),
        ("L6_DESIGN_ATTR_UNEXTRACTABLE", "P::p::from_label"),
        ("L6_DESIGN_ATTR_UNEXTRACTABLE", "P::p::quoted"),
    ]
