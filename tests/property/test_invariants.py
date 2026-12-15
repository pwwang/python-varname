"""General property tests for python-varname.

Each test encodes a general invariant family restored by historical fixes.
Imports from ``varname`` are done inside tests so that collecting this file
never depends on a particular historical feature being present.
"""
from __future__ import annotations

import builtins
import hashlib
import importlib.util
import io
import keyword
import os
import sys
import sysconfig
from contextlib import redirect_stdout
from types import SimpleNamespace

import pytest
from hypothesis import HealthCheck, given, settings, strategies as st


def prop(max_examples=50):
    return settings(
        max_examples=max_examples,
        deadline=None,
        database=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture],
    )


RESERVED = set(keyword.kwlist) | set(dir(builtins)) | {
    "varname", "nameof", "argname", "will", "jsobj", "debug", "register",
    "exec_code", "Obj", "Node", "A", "C", "SimpleNamespace", "obj", "base",
    "result", "holder", "fn", "func", "get", "get_name", "wrapped", "wrapper",
    "target", "inner", "outer", "mod", "ignore", "caller", "extra", "extra_map",
    "kwargs", "args", "vars_only", "frame", "raise_exc", "other", "value",
    "values", "meta", "snapshot", "r1", "r2", "r3", "r4", "r5", "r_true",
    "r_false", "r_mixed", "r_wrap", "r_single", "r_multi", "r_expr", "r_attr",
    "r_full", "only", "captured", "none_result", "partial", "boom",
    "caught", "iwill", "i_will", "self", "method", "prefix", "sep", "merge",
    "True", "False", "None",
}

IDENT = st.from_regex(r"[A-Za-z_][A-Za-z0-9_]{0,5}", fullmatch=True).filter(
    lambda s: s.isidentifier()
    and not keyword.iskeyword(s)
    and s not in RESERVED
)

_TEXT = st.text(max_size=8)
_LITERAL = st.one_of(
    st.integers(min_value=-20, max_value=20), _TEXT, st.none(), st.booleans()
)
_ARG_LITERAL = st.one_of(
    st.integers(min_value=0, max_value=20), _TEXT, st.none(), st.booleans()
)


def run_sourced(tmp_path, code, ns=None):
    """Execute code from a real file under tmp_path so sources are visible."""
    digest = hashlib.sha256(code.encode("utf-8")).hexdigest()[:16]
    path = tmp_path / f"snippet_{digest}.py"
    path.write_text(code, encoding="utf-8")
    namespace = {
        "__name__": f"varname_snippet_{digest}",
        "__file__": str(path),
    }
    if ns:
        namespace.update(ns)
    exec(compile(code, str(path), "exec"), namespace)
    return namespace


def load_module(tmp_path, name, source):
    path = tmp_path / f"{name}.py"
    path.write_text(source, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return module


def _make_chain(base_obj, attrs):
    cur = base_obj
    for attr in attrs[:-1]:
        nxt = SimpleNamespace()
        setattr(cur, attr, nxt)
        cur = nxt
    return cur


@st.composite
def expr_spec(draw):
    """An expression either a variable reference or a literal; returns
    (source_text, expected_source, setup_lines)."""
    if draw(st.sampled_from(["var", "const"])) == "var":
        ident = draw(IDENT)
        value = draw(_ARG_LITERAL)
        return ident, ident, [f"{ident} = {value!r}"]
    value = draw(_ARG_LITERAL)
    text = repr(value)
    return text, text, []


@st.composite
def multi_target_case(draw):
    ids = draw(st.lists(IDENT, min_size=1, max_size=4, unique=True))
    if len(ids) == 1:
        style = draw(st.sampled_from(["name", "list", "tuple"]))
        if style == "list":
            target = f"[{ids[0]}]"
        elif style == "tuple":
            target = f"({ids[0]},)"
        else:
            target = ids[0]
    else:
        style = draw(st.sampled_from(["flat", "list", "tuple", "nested"]))
        if style == "flat":
            target = ", ".join(ids)
        elif style == "list":
            target = "[" + ", ".join(ids) + "]"
        elif style == "tuple":
            target = "(" + ", ".join(ids) + ")"
        else:
            split = draw(st.integers(min_value=1, max_value=len(ids) - 1))
            target = (
                f"({', '.join(ids[:split])}), "
                f"[{', '.join(ids[split:])}]"
            )
    return target, ids


@st.composite
def annotated_target_case(draw):
    base = draw(IDENT)
    is_attr = draw(st.booleans())
    attrs = (
        draw(st.lists(IDENT, min_size=1, max_size=2)) if is_attr else []
    )
    ann = draw(st.sampled_from(["int", "str", "list", "object", "list[int]"]))
    return base, attrs, ann


@st.composite
def subscript_slice_or_container_case(draw):
    base = draw(IDENT)
    kind = draw(st.sampled_from(["slice", "container"]))
    setup = []
    if kind == "slice":
        comps = []
        comp_ids = set()
        for _ in range(3):
            c = draw(st.one_of(
                st.none(),
                st.integers(min_value=-5, max_value=5).map(str),
                IDENT.filter(lambda s: s != base),
            ))
            comps.append(c)
            if c is not None and not c.lstrip("-").isdigit():
                comp_ids.add(c)
        for cid in comp_ids:
            setup.append(f"{cid} = 1")
        lower, upper, step = comps
        lo = "" if lower is None else lower
        up = "" if upper is None else upper
        expr = f"{lo}:{up}"
        if step is not None:
            expr += f":{step}"
        expected = expr
    else:
        # recursive nested list/tuple of literals/names
        def build(depth):
            choices = ["const", "var"]
            if depth < 2:
                choices += ["list", "tuple"]
            what = draw(st.sampled_from(choices))
            if what == "const":
                v = draw(_LITERAL)
                return repr(v), []
            if what == "var":
                ident = draw(IDENT.filter(lambda s: s != base))
                return ident, [ident]
            n = draw(st.integers(min_value=1, max_value=3))
            children = [build(depth + 1) for _ in range(n)]
            texts = [c[0] for c in children]
            ids = [i for c in children for i in c[1]]
            if what == "list":
                return "[" + ", ".join(texts) + "]", ids
            if len(texts) == 1:
                return f"({texts[0]},)", ids
            return "(" + ", ".join(texts) + ")", ids

        expr, var_ids = build(0)
        for vid in set(var_ids):
            setup.append(f"{vid} = 1")
        expected = expr
    return base, expr, setup, expected


@st.composite
def dynamic_subscript_case(draw):
    ids = draw(st.lists(IDENT, min_size=3, max_size=3, unique=True))
    base = draw(IDENT.filter(lambda s: s not in set(ids)))
    a, b, c = ids
    kind = draw(st.sampled_from(["binop", "compare", "boolop", "unary"]))
    setup = [f"{a} = 2", f"{b} = 3", f"{c} = 1"]
    if kind == "binop":
        op = draw(st.sampled_from(["+", "-", "*", "//", "%", "**", "<<", ">>", "&", "|", "^"]))
        expr = f"{a} {op} {b}"
    elif kind == "compare":
        op = draw(st.sampled_from(["==", "!=", "<", "<=", ">", ">=", "is", "is not"]))
        expr = f"{a} {op} {b}"
    elif kind == "boolop":
        op = draw(st.sampled_from(["and", "or"]))
        expr = f"{a} < {b} {op} {b} < {c}"
    else:
        kind2 = draw(st.sampled_from(["sym", "not"]))
        if kind2 == "not":
            expr = f"not {a}"
        else:
            op = draw(st.sampled_from(["-", "+", "~"]))
            expr = f"{op}{a}"
    return base, expr, setup


@st.composite
def argname_positional_case(draw):
    specs = [draw(expr_spec()) for _ in range(4)]
    requested = draw(
        st.lists(
            st.sampled_from(["a", "b", "c", "d"]),
            min_size=1,
            max_size=4,
            unique=True,
        )
    )
    return specs, requested


@st.composite
def walrus_case(draw):
    ids = draw(st.lists(IDENT, min_size=1, max_size=3, unique=True))
    style = draw(st.sampled_from(["list", "if", "assign"]))
    return ids, style


@st.composite
def dynamic_key_case(draw):
    base = draw(IDENT)
    key_expr, key_expected, key_setup = draw(expr_spec())
    val_expr, val_expected, val_setup = draw(expr_spec())
    return base, key_expr, key_expected, val_expr, val_expected, key_setup + val_setup


# ---------------------------------------------------------------------------
# varname() target naming and assignment contexts
# ---------------------------------------------------------------------------

@prop()
@given(case=multi_target_case())
def test_varname_multi_vars_target_shapes(tmp_path, case):
    target, ids = case
    code = (
        "from varname import varname\n"
        "def fn():\n"
        "    return varname(multi_vars=True)\n"
        f"{target} = fn()\n"
        "only = fn()\n"
    )
    ns = run_sourced(tmp_path, code)
    if len(ids) == 1 and target == ids[0]:
        assert ns[ids[0]] == (ids[0],)
    else:
        for ident in ids:
            assert ns[ident] == ident
    assert ns["only"] == ("only",)


@prop()
@given(
    ids=st.lists(IDENT, min_size=1, max_size=4, unique=True),
    star_idx=st.integers(min_value=0, max_value=3),
)
def test_varname_starred_target_names(tmp_path, ids, star_idx):
    star_idx = star_idx % len(ids)
    elems = [f"*{s}" if i == star_idx else s for i, s in enumerate(ids)]
    target = ", ".join(elems)
    if len(ids) == 1:
        target = f"*{ids[0]},"
    code = (
        "from varname import varname\n"
        "def fn():\n"
        "    return varname(multi_vars=True)\n"
        f"{target} = fn()\n"
    )
    ns = run_sourced(tmp_path, code)
    for i, ident in enumerate(ids):
        if i == star_idx:
            assert ns[ident] == [f"*{ident}"]
        else:
            assert ns[ident] == ident


@st.composite
def compound_target_case(draw):
    kind = draw(st.sampled_from(["attribute", "subscript"]))
    base = draw(IDENT)
    if kind == "attribute":
        attrs = draw(st.lists(IDENT, min_size=1, max_size=3))
        return ("attribute", base, attrs, None)
    key = draw(st.one_of(
        IDENT.filter(lambda s: s != base),
        st.integers(min_value=-9, max_value=9),
        st.text(max_size=5),
        st.none(),
        st.booleans(),
    ))
    if isinstance(key, str) and key.isidentifier() and not keyword.iskeyword(key):
        # ambiguous: treat generated identifier-like strings as variable keys
        return ("subscript", base, None, ("name", key))
    return ("subscript", base, None, ("const", key))


@prop()
@given(case=compound_target_case())
def test_varname_attribute_and_basic_subscript_naming(tmp_path, case):
    kind, base, attrs, key_info = case
    if kind == "attribute":
        root = SimpleNamespace()
        cur = _make_chain(root, attrs)
        code = (
            "from varname import varname\n"
            "def fn():\n"
            "    return varname()\n"
            f"{base}.{'.'.join(attrs)} = fn()\n"
        )
        run_sourced(tmp_path, code, {base: root})
        expected = ".".join([base, *attrs])
        assert getattr(cur, attrs[-1]) == expected
    else:
        key_type, key_val = key_info
        code = (
            "from varname import varname\n"
            "class C:\n"
            "    def __init__(self):\n"
            "        self.value = None\n"
            "    def __setitem__(self, k, v):\n"
            "        self.value = v\n"
            f"{base} = C()\n"
            "def fn():\n"
            "    return varname()\n"
        )
        if key_type == "name":
            code += f"{key_val} = 0\n"
            key_src = key_val
            expected_key = key_val
        else:
            key_src = repr(key_val)
            expected_key = repr(key_val)
        code += f"{base}[{key_src}] = fn()\n"
        ns = run_sourced(tmp_path, code)
        assert ns[base].value == f"{base}[{expected_key}]"


@prop()
@given(case=annotated_target_case())
def test_annotated_assignment_target(tmp_path, case):
    base, attrs, ann = case
    if attrs:
        root = SimpleNamespace()
        cur = _make_chain(root, attrs)
        code = (
            "from varname import varname\n"
            "def fn():\n"
            "    return varname()\n"
            f"{base}.{'.'.join(attrs)}: {ann} = fn()\n"
        )
        ns = run_sourced(tmp_path, code, {base: root})
        expected = ".".join([base, *attrs])
        assert getattr(cur, attrs[-1]) == expected
    else:
        code = (
            "from varname import varname\n"
            "def fn():\n"
            "    return varname()\n"
            f"{base}: {ann} = fn()\n"
        )
        ns = run_sourced(tmp_path, code)
        assert ns[base] == base


@prop()
@given(ids=st.lists(IDENT, min_size=2, max_size=4, unique=True))
def test_varname_walrus_assignment(tmp_path, ids):
    code = (
        "from varname import varname\n"
        "def fn():\n"
        "    return varname()\n"
        "holder = ["
        + ", ".join(f"{i} := fn()" for i in ids)
        + "]\n"
        f"if ({ids[0]} := fn()):\n"
        f"    captured = {ids[0]}\n"
        f"if True:\n"
        f"    (\"\" if False else None)\n"
        f"value = ({ids[-1]} := fn())\n"
    )
    ns = run_sourced(tmp_path, code)
    assert ns["holder"] == ids
    for ident in ids:
        assert ns[ident] == ident
    assert ns["captured"] == ids[0]
    assert ns["value"] == ids[-1]


@st.composite
def strict_case(draw):
    ids = draw(st.lists(IDENT, min_size=2, max_size=2, unique=True))
    res, lit = ids
    kind = draw(st.sampled_from(["list", "tuple", "call", "binop"]))
    return res, lit, kind


def _wrapped_expr(kind, lit):
    if kind == "list":
        return "[fn()]", lambda res: [res]
    if kind == "tuple":
        return "(fn(),)", lambda res: (res,)
    if kind == "call":
        return "identity(fn())", lambda res: res
    return f'fn() + "{lit}"', lambda res: res + lit


@prop()
@given(case=strict_case())
def test_strict_mode_direct_assignment(tmp_path, case):
    from varname import ImproperUseError

    res, lit, kind = case
    wrapped, expected_fn = _wrapped_expr(kind, lit)
    wrapper_def = "def identity(x):\n    return x\n" if kind == "call" else ""

    loose_code = (
        "from varname import varname\n"
        "def fn():\n"
        "    return varname(strict=False)\n"
        f"{wrapper_def}"
        f"{res} = {wrapped}\n"
    )
    ns = run_sourced(tmp_path, loose_code)
    assert ns[res] == expected_fn(res)

    strict_code = (
        "from varname import varname\n"
        "def fn():\n"
        "    return varname()\n"
        f"{wrapper_def}"
        f"{res} = {wrapped}\n"
    )
    with pytest.raises(ImproperUseError):
        run_sourced(tmp_path, strict_code)

    explicit_code = (
        "from varname import varname\n"
        "def fn():\n"
        "    return varname(strict=True)\n"
        f"{wrapper_def}"
        f"{res} = {wrapped}\n"
    )
    with pytest.raises(ImproperUseError):
        run_sourced(tmp_path, explicit_code)


@prop()
@given(ids=st.lists(IDENT, min_size=2, max_size=4, unique=True))
def test_multiple_target_assignment_rightmost(tmp_path, ids):
    from varname import MultiTargetAssignmentWarning

    code = (
        "from varname import varname\n"
        "def fn():\n"
        "    return varname()\n"
        f"{' = '.join(ids)} = fn()\n"
    )
    import warnings

    with warnings.catch_warnings(record=True) as rec:
        warnings.simplefilter("always")
        ns = run_sourced(tmp_path, code)
    last = ids[-1]
    for ident in ids:
        assert ns[ident] == last
    matching = [w for w in rec if issubclass(w.category, MultiTargetAssignmentWarning)]
    assert matching, "expected MultiTargetAssignmentWarning"
    assert any("Multiple targets" in str(w.message) for w in matching)


# ---------------------------------------------------------------------------
# Subscript naming (basic, dynamic expressions, slices/nested)
# ---------------------------------------------------------------------------

@prop()
@given(case=dynamic_subscript_case())
def test_varname_subscript_dynamic_expression_naming(tmp_path, case):
    base, expr, setup = case
    lines = [
        "from varname import varname",
        "class C:",
        "    def __init__(self):",
        "        self.value = None",
        "    def __setitem__(self, k, v):",
        "        self.value = v",
        f"{base} = C()",
        *setup,
        "def fn():",
        "    return varname()",
        f"{base}[{expr}] = fn()",
    ]
    ns = run_sourced(tmp_path, "\n".join(lines) + "\n")
    assert ns[base].value == f"{base}[{expr}]"


@prop()
@given(
    case=subscript_slice_or_container_case(),
    step=st.integers(min_value=1, max_value=9),
)
def test_varname_subscript_slice_and_nested_naming(tmp_path, case, step):
    base, expr, setup, expected = case
    lines = [
        "from varname import varname",
        "class C:",
        "    def __init__(self):",
        "        self.value = None",
        "    def __setitem__(self, k, v):",
        "        self.value = v",
        f"{base} = C()",
        *setup,
        "def fn():",
        "    return varname()",
        f"{base}[{expr}] = fn()",
    ]
    ns = run_sourced(tmp_path, "\n".join(lines) + "\n")
    assert ns[base].value == f"{base}[{expected}]"

    step_code = "\n".join(lines[:-1] + [f"{base}[::{step}] = fn()"]) + "\n"
    ns_step = run_sourced(tmp_path, step_code)
    assert ns_step[base].value == f"{base}[::{step}]"


# ---------------------------------------------------------------------------
# nameof()
# ---------------------------------------------------------------------------

@prop()
@given(ids=st.lists(IDENT, min_size=1, max_size=3, unique=True), base=IDENT)
def test_nameof_attribute_names(tmp_path, ids, base):
    from varname import nameof

    if base in ids:
        base = base + "_b"
    attrs = ids
    root = SimpleNamespace()
    cur = _make_chain(root, attrs)
    setattr(cur, attrs[-1], 0)
    expr = f"{base}.{'.'.join(attrs)}"
    code = (
        "from varname import nameof\n"
        f"r_one = nameof({expr})\n"
        f"r_full = nameof({expr}, vars_only=False)\n"
    )
    ns = run_sourced(tmp_path, code, {base: root})
    assert ns["r_one"] == attrs[-1]
    assert ns["r_full"] == expr


@prop()
@given(
    ids=st.lists(IDENT, min_size=4, max_size=4, unique=True),
)
def test_nameof_names_and_sources(tmp_path, ids):
    from varname import ImproperUseError, nameof

    v0, v1, attr, base = ids
    root = SimpleNamespace()
    setattr(root, attr, 0)
    code = (
        "from varname import nameof\n"
        f"{v0} = 1\n"
        f"{v1} = 2\n"
        f"r_single = nameof({v0})\n"
        f"r_multi = nameof({v0}, {v1})\n"
        f"r_attr = nameof({base}.{attr})\n"
        f"r_full = nameof({base}.{attr}, vars_only=False)\n"
        f"r_expr = nameof({v0} + {v1}, vars_only=False)\n"
    )
    ns = run_sourced(tmp_path, code, {base: root})
    assert ns["r_single"] == v0
    assert ns["r_multi"] == (v0, v1)
    assert ns["r_attr"] == attr
    assert ns["r_full"] == f"{base}.{attr}"
    assert ns["r_expr"] == f"{v0} + {v1}"

    bad_code = (
        "from varname import nameof\n"
        f"{v0} = 1\n"
        f"{v1} = 2\n"
        f"nameof({v0} == {v1})\n"
    )
    with pytest.raises(ImproperUseError):
        run_sourced(tmp_path, bad_code)


@prop()
@given(var=IDENT, attr=IDENT)
def test_bytecode_nameof_fallback(tmp_path, var, attr):
    from varname import VarnameRetrievingError, nameof

    if var == attr:
        attr = attr + "_a"
    obj = SimpleNamespace()
    setattr(obj, attr, 2)
    code = f"out = nameof({var})\nout2 = nameof(obj.{attr})\n"
    ns = {"nameof": nameof, var: 1, "obj": obj}
    exec(compile(code, "<string>", "exec"), ns)
    assert ns["out"] == var
    assert ns["out2"] == attr

    code_multi = f"x = nameof({var}, {var})\n"
    ns2 = {"nameof": nameof, var: 1}
    with pytest.raises(VarnameRetrievingError, match="exec/eval"):
        exec(compile(code_multi, "<string>", "exec"), ns2)


# ---------------------------------------------------------------------------
# argname()
# ---------------------------------------------------------------------------

@prop()
@given(case=argname_positional_case())
def test_argname_positional_sources(tmp_path, case):
    specs, requested = case
    setup = []
    srcs = []
    for src, _expected, lines in specs:
        srcs.append(src)
        setup.extend(lines)
    params = ["a", "b", "c", "d"]
    code = (
        "from varname import argname\n"
        "def func(a, b, c, d):\n"
        "    return argname("
        + ", ".join(repr(p) for p in requested)
        + ")\n"
        + "\n".join(setup)
        + ("\n" if setup else "")
        + "result = func("
        + ", ".join(srcs)
        + ")\n"
    )
    ns = run_sourced(tmp_path, code)
    exprs = dict(zip(params, [spec[1] for spec in specs]))
    expected = tuple(exprs[p] for p in requested)
    if len(requested) == 1:
        expected = expected[0]
    assert ns["result"] == expected


@prop()
@given(
    ids=st.lists(IDENT, min_size=2, max_size=5, unique=True),
    n=st.integers(min_value=1, max_value=4),
)
def test_argname_star_selection_and_expansion(tmp_path, ids, n):
    from varname import argname

    n = min(n, len(ids) - 1)
    pos_ids = ids[:n]
    other_id = ids[n]
    defs = "\n".join(f"{i} = {idx + 1}" for idx, i in enumerate(ids))
    pos_args = ", ".join(pos_ids)
    code = (
        "from varname import argname\n"
        f"{defs}\n"
        "def f1(*args, other=0):\n"
        '    return argname("*args", "other")\n'
        "def f2(*args):\n"
        '    return argname("*args")\n'
        "def f3(*args, **kwargs):\n"
        '    return argname("*args", "kwargs[kw]")\n'
        "def f4(*args):\n"
        '    return argname("args[0]")\n'
        f"r1 = f1({pos_args}, other={other_id})\n"
        f"r2 = f2({pos_args})\n"
        "r2_empty = f2()\n"
        f"r3 = f3({pos_args}, kw={other_id})\n"
        f"r4 = f4({pos_args})\n"
    )
    ns = run_sourced(tmp_path, code)
    assert ns["r1"] == tuple(pos_ids) + (other_id,)
    assert ns["r2"] == tuple(pos_ids)
    assert ns["r2_empty"] == ()
    assert ns["r3"] == tuple(pos_ids) + (other_id,)
    assert ns["r4"] == pos_ids[0]


@prop()
@given(
    kws=st.lists(IDENT, min_size=1, max_size=3, unique=True),
    vals=st.lists(IDENT, min_size=1, max_size=3, unique=True),
)
def test_argname_kwargs_unpacking(tmp_path, kws, vals):
    from varname import argname

    assign = "\n".join(
        f"{v} = {i}" for i, v in enumerate(vals)
    )
    explicit = []
    expected = {}
    for i, k in enumerate(kws):
        v = vals[i % len(vals)]
        explicit.append(f"{k}={v}")
        expected[k] = v
    extra_map = {"": 0, "a-b": 1, "ключ": 2, "x y": 3}
    code = (
        "from varname import argname\n"
        f"{assign}\n"
        "def func(**kwargs):\n"
        '    return argname("kwargs")\n'
        "result = func("
        + ", ".join(explicit)
        + ", **extra_map)\n"
    )
    ns = run_sourced(tmp_path, code, {"extra_map": extra_map})
    assert ns["result"] == expected


@prop()
@given(ids=st.lists(IDENT, min_size=2, max_size=2, unique=True))
def test_argname_ignore_wrapper(tmp_path, ids):
    v0, v1 = ids
    code = (
        "from varname import argname\n"
        f"{v0} = 1\n"
        f"{v1} = 2\n"
        "def target(*args):\n"
        '    return argname("*args", ignore=(wrapper, 0))\n'
        "def wrapper(*args):\n"
        "    return target(*args)\n"
        f"result = wrapper({v0}, {v1})\n"
    )
    ns = run_sourced(tmp_path, code)
    assert ns["result"] == (v0, v1)


@st.composite
def typed_value(draw):
    kind = draw(st.sampled_from(["int", "str", "float"]))
    if kind == "int":
        value = draw(st.integers(min_value=-50, max_value=50))
    elif kind == "str":
        value = draw(st.text(max_size=5))
    else:
        value = draw(st.floats(allow_nan=False, allow_infinity=False, width=32))
    return kind, value


@prop()
@given(
    ids=st.lists(IDENT, min_size=2, max_size=2, unique=True),
    v1=typed_value(),
    v2=typed_value(),
)
def test_argname_dispatch_resolution(tmp_path, ids, v1, v2):
    x, y = ids
    kind1, val1 = v1
    _kind2, val2 = v2
    code = (
        "from varname import argname\n"
        "from functools import singledispatch\n"
        "@singledispatch\n"
        "def add(a, b):\n"
        '    return argname("a", "b", func=add.dispatch(object)) + ("generic",)\n'
        "@add.register(int)\n"
        "def add_int(a, b):\n"
        '    return argname("a", "b", func=add_int) + ("int",)\n'
        "@add.register(str)\n"
        "def add_str(a, b):\n"
        '    return argname("a", "b", dispatch=str) + ("str",)\n'
        "@add.register(float)\n"
        "def add_float(a, b):\n"
        '    return argname("a", "b", dispatch=float) + ("float",)\n'
        f"{x} = {val1!r}\n"
        f"{y} = {val2!r}\n"
        f"result = add({x}, {y})\n"
    )
    ns = run_sourced(tmp_path, code)
    assert ns["result"] == (x, y, kind1)


@prop()
@given(case=dynamic_key_case())
def test_argname_attribute_item_operator_reconstruction(tmp_path, case):
    base, key_src, key_exp, val_src, val_exp, setup = case
    attr = base
    lines = [
        "from varname import argname",
        "class A:",
        "    def __init__(self):",
        '        self.__dict__["meta"] = {}',
        "    def __getattr__(self, name):",
        '        return argname("name")',
        "    def __setattr__(self, name, value):",
        '        self.__dict__["meta"]["name"] = argname("name")',
        '        self.__dict__["meta"]["name2"] = argname("name", vars_only=False)',
        '        self.__dict__["meta"]["value"] = argname("value")',
        "    def __getitem__(self, name):",
        '        return argname("name")',
        "    def __setitem__(self, name, value):",
        '        self.__dict__["meta"]["name"] = argname("name")',
        '        self.__dict__["meta"]["name2"] = argname("name", vars_only=False)',
        '        self.__dict__["meta"]["value"] = argname("value")',
        "    def __eq__(self, other):",
        '        self.__dict__["meta"]["eq"] = argname("other")',
        "        return True",
        "    def __add__(self, other):",
        '        self.__dict__["meta"]["add"] = argname("other")',
        "        return 1",
        *setup,
        "obj = A()",
        f"r_get = obj.{attr}",
        f"obj.{attr} = {val_src}",
        'snapshot = dict(obj.__dict__["meta"])',
        f"r_item = obj[{key_src}]",
        f"obj[{key_src}] = {val_src}",
        'item_snapshot = dict(obj.__dict__["meta"])',
        f"r_eq = (obj == {val_src})",
        f"r_add = (obj + {val_src})",
        'cmp_snapshot = dict(obj.__dict__["meta"])',
    ]
    ns = run_sourced(tmp_path, "\n".join(lines) + "\n")
    quoted_attr = repr(attr)
    assert ns["r_get"] == quoted_attr
    assert ns["snapshot"]["name"] == quoted_attr
    assert ns["snapshot"]["name2"] == quoted_attr
    assert ns["snapshot"]["value"] == val_exp
    assert ns["r_item"] == key_exp
    assert ns["item_snapshot"]["name"] == key_exp
    assert ns["item_snapshot"]["name2"] == key_exp
    assert ns["item_snapshot"]["value"] == val_exp
    assert ns["r_eq"] is True
    assert ns["r_add"] == 1
    assert ns["cmp_snapshot"]["eq"] == val_exp
    assert ns["cmp_snapshot"]["add"] == val_exp


# ---------------------------------------------------------------------------
# ignore system
# ---------------------------------------------------------------------------

_IGNORE_SPEC_SCRIPT = r'''
import sys, tempfile, pathlib, importlib.util
from varname import varname

variant = int(sys.argv[1])
tmp = pathlib.Path(tempfile.mkdtemp())
modname = "prop_ignore_mod_Wrap_Inner"
source = "def Wrap(ignore, inner):\n    return inner(ignore)\n"
module_path = tmp / f"{modname}.py"
module_path.write_text(source, encoding="utf-8")
spec = importlib.util.spec_from_file_location(modname, module_path)
module = importlib.util.module_from_spec(spec)
sys.modules[modname] = module
spec.loader.exec_module(module)
variants = [
    [module],
    [getattr(module, "Wrap")],
    [(module, "Wrap")],
    [(module, "*Wrap")],
]
ignore = variants[variant]
code = (
    "from varname import varname\n"
    "def Inner(ignore):\n"
    "    return varname(ignore=ignore)\n"
    "Result = mod.Wrap(ignore, Inner)\n"
)
snippet = tmp / "snippet.py"
snippet.write_text(code, encoding="utf-8")
ns = {"__name__": "varname_snippet", "__file__": str(snippet),
      "mod": module, "ignore": ignore}
exec(compile(code, str(snippet), "exec"), ns)
assert ns["Result"] == "Result", ns.get("Result")
print("OK")
'''


@pytest.mark.parametrize(
    "variant", [0, 1, 2, 3],
    ids=["module", "function", "module-qualname", "module-wildcard-qualname"],
)
def test_ignore_qualname_regex_function(tmp_path, variant):
    """Every supported ignore spec form (module, function, (module, qualname)
    and (module, wildcard qualname)) skips the wrapper frame uniformly and
    still names the caller assignment.

    The class of ignore spec shapes is finite (four forms), so this is
    parametrized; each form runs in a fresh interpreter because repeated
    dynamic module loading in one process trips a stale inspect/module cache
    unrelated to the invariant (tracked in NEW_BUGS.md).
    """
    import subprocess

    proc = subprocess.run(
        [sys.executable, "-c", _IGNORE_SPEC_SCRIPT, str(variant)],
        cwd=tmp_path, capture_output=True, text=True, timeout=60,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert proc.stdout.strip().endswith("OK")


@prop(max_examples=30)
@given(
    target=IDENT,
    kind=st.sampled_from(["file", "dir"]),
)
def test_ignore_pathlib_equivalence(tmp_path, target, kind):
    from pathlib import Path

    case_id = hashlib.sha256(
        f"{target}-{kind}".encode("utf-8")
    ).hexdigest()[:10]
    mod_dir = tmp_path / f"pkg_{case_id}"
    mod_dir.mkdir(exist_ok=True)
    modname = f"prop_path_mod_{case_id}"
    source = (
        "def outer(ignore, inner):\n"
        "    return inner(ignore)\n"
    )
    path = mod_dir / "probe.py"
    path.write_text(source, encoding="utf-8")
    spec = importlib.util.spec_from_file_location(modname, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[modname] = module
    try:
        spec.loader.exec_module(module)
        ignore_path = path if kind == "file" else mod_dir
        code = (
            "from varname import varname\n"
            "def inner(ignore):\n"
            "    return varname(ignore=ignore)\n"
            f"{target} = mod.outer(ignore, inner)\n"
        )
        for use_path in (False, True):
            ignore = Path(ignore_path) if use_path else str(ignore_path)
            ns = run_sourced(tmp_path, code, {"mod": module, "ignore": ignore})
            assert ns[target] == target
    finally:
        sys.modules.pop(modname, None)


@prop(max_examples=30)
@given(
    segments=st.lists(
        st.from_regex(r"[A-Za-z][A-Za-z0-9_-]{0,7}", fullmatch=True),
        min_size=1,
        max_size=3,
    )
)
def test_ignore_stdlib_site_packages_separation(segments):
    from varname.ignore import IgnoreList

    stdlib_dir = os.path.realpath(sysconfig.get_path("stdlib"))
    suffix = os.path.join(*segments, "mod.py")
    stdlib_file = os.path.join(stdlib_dir, suffix)
    site_file = os.path.join(stdlib_dir, "site-packages", suffix)

    def frame_for(filename):
        code = compile("pass", filename, "exec")
        frame = SimpleNamespace(f_code=code, f_globals={})
        return SimpleNamespace(frame=frame)

    assert IgnoreList.create().nextframe_to_check(0, [frame_for(stdlib_file)]) == 1
    assert IgnoreList.create().nextframe_to_check(0, [frame_for(site_file)]) == 0


# ---------------------------------------------------------------------------
# errors / exceptions / messages / frames
# ---------------------------------------------------------------------------

@prop()
@given(msg=st.text(max_size=30))
def test_rich_exc_message_fallback_no_source(tmp_path, msg):
    filename = f"<nosource-{hashlib.sha256(msg.encode()).hexdigest()[:8]}>"
    source = (
        "import sys, ast\n"
        "from varname.utils import rich_exc_message\n"
        "node = ast.Pass(lineno=1, col_offset=0)\n"
        "node.__frame__ = sys._getframe()\n"
        f"result = rich_exc_message({msg!r}, node)\n"
        f"plain = rich_exc_message({msg!r}, ast.Pass())\n"
    )
    ns = {"__name__": "prop_nosource"}
    exec(compile(source, filename, "exec"), ns)
    assert ns["result"] == f"{msg}\n"
    assert ns["plain"] == f"{msg}\n"


@prop()
@given(ident=IDENT)
def test_exception_warning_hierarchy_rich_message(tmp_path, ident):
    import varname as v

    assert issubclass(v.VarnameRetrievingError, v.VarnameException)
    assert issubclass(v.ImproperUseError, v.VarnameException)
    assert issubclass(v.QualnameNonUniqueError, v.VarnameException)
    for exc_cls in (v.VarnameRetrievingError, v.ImproperUseError, v.QualnameNonUniqueError):
        assert issubclass(exc_cls, Exception)
    for warn_cls in (
        v.MultiTargetAssignmentWarning,
        v.MaybeDecoratedFunctionWarning,
        v.UsingExecWarning,
    ):
        assert issubclass(warn_cls, v.VarnameWarning)
        assert issubclass(warn_cls, Warning)

    code = (
        "from varname import varname\n"
        "def fn():\n"
        "    return varname()\n"
        f"{ident} = [fn()]\n"
    )
    with pytest.raises(v.ImproperUseError) as excinfo:
        run_sourced(tmp_path, code)
    message = str(excinfo.value)
    assert f"{ident} = [fn()]" in message
    assert "^" in message


@prop()
@given(ids=st.lists(IDENT, min_size=4, max_size=4, unique=True))
def test_improper_use_error_classification(tmp_path, ids):
    from varname import ImproperUseError

    x, y, base, arg = ids
    code = (
        "from varname import varname\n"
        "def fn():\n"
        "    return varname()\n"
        f"{x}, {y} = fn()\n"
    )
    with pytest.raises(ImproperUseError):
        run_sourced(tmp_path, code)

    code2 = (
        "from varname import varname\n"
        f"{base} = {{}}\n"
        f"{arg} = 1\n"
        "def fn():\n"
        "    return varname()\n"
        "def keyfn(x):\n"
        "    return 1\n"
        f"{base}[keyfn({arg})] = fn()\n"
    )
    with pytest.raises(ImproperUseError, match="Node"):
        run_sourced(tmp_path, code2)


@prop(max_examples=30)
@given(
    frame=st.one_of(
        st.integers(min_value=-100, max_value=-1),
        st.integers(min_value=60, max_value=1000),
    )
)
def test_frame_index_out_of_range_errors(tmp_path, frame):
    from varname import VarnameRetrievingError

    code_v_false = (
        "from varname import varname\n"
        "def get(f, e):\n"
        "    return varname(frame=f, raise_exc=e)\n"
        f"result = get({frame}, False)\n"
    )
    ns = run_sourced(tmp_path, code_v_false)
    assert ns["result"] is None

    code_v_true = (
        "from varname import varname\n"
        "def get(f, e):\n"
        "    return varname(frame=f, raise_exc=e)\n"
        f"result = get({frame}, True)\n"
    )
    with pytest.raises(VarnameRetrievingError):
        run_sourced(tmp_path, code_v_true)

    code_nameof = (
        "from varname import nameof\n"
        "x = 1\n"
        f"result = nameof(x, frame={frame})\n"
    )
    with pytest.raises(VarnameRetrievingError):
        run_sourced(tmp_path, code_nameof)

    code_will_false = (
        "from varname import will\n"
        "def get(f, e):\n"
        "    return will(frame=f, raise_exc=e)\n"
        f"result = get({frame}, False)\n"
    )
    ns = run_sourced(tmp_path, code_will_false)
    assert ns["result"] is None

    code_will_true = (
        "from varname import will\n"
        "def get(f, e):\n"
        "    return will(frame=f, raise_exc=e)\n"
        f"result = get({frame}, True)\n"
    )
    with pytest.raises(VarnameRetrievingError):
        run_sourced(tmp_path, code_will_true)

    code_argname = (
        "from varname import argname\n"
        "def func(x):\n"
        f"    return argname('x', frame={frame})\n"
        "func(1)\n"
    )
    with pytest.raises(VarnameRetrievingError):
        run_sourced(tmp_path, code_argname)


# ---------------------------------------------------------------------------
# helpers: exec_code, jsobj, debug, register, will
# ---------------------------------------------------------------------------

@prop()
@given(target=IDENT, value=st.one_of(st.integers(), _TEXT, st.none(), st.booleans()))
def test_exec_code_visible_source(tmp_path, target, value):
    from varname import varname
    from varname.helpers import exec_code

    def get_name():
        return varname()

    code = f"{target} = get_name()\nother = {value!r}\n"
    locs = {"get_name": get_name}
    sourcefile = tmp_path / f"exec_case_{target}.py"
    exec_code(code, {}, locs, sourcefile=sourcefile)
    assert locs[target] == target
    assert locs["other"] == value
    assert not sourcefile.exists()

    err_path = tmp_path / "exec_err.py"
    with pytest.raises(ValueError):
        exec_code(
            "raise ValueError('boom')\n",
            {},
            {},
            sourcefile=err_path,
        )
    assert not err_path.exists()


@st.composite
def jsobj_case(draw):
    ids = draw(st.lists(IDENT, min_size=3, max_size=3, unique=True))
    base, attr, key = ids
    vals = draw(st.lists(_LITERAL, min_size=3, max_size=3))
    return base, attr, key, vals


@prop()
@given(case=jsobj_case())
def test_jsobj_vars_only_and_frame_wrapping(tmp_path, case):
    base, attr, key, vals = case
    v_attr, v_key, v_extra = vals
    code = (
        "from varname.helpers import jsobj\n"
        "class Obj:\n"
        "    pass\n"
        f"{base} = Obj()\n"
        f"{base}.{attr} = {v_attr!r}\n"
        f"{key} = {v_key!r}\n"
        f"r_true = jsobj({key}, {base}.{attr})\n"
        f"r_false = jsobj({key}, {base}.{attr}, vars_only=False)\n"
        f"r_mixed = jsobj({key}, {base}.{attr}, extra={v_extra!r})\n"
        "def wrapped(*args, **kwargs):\n"
        "    return jsobj(*args, vars_only=False, frame=2, **kwargs)\n"
        f"r_wrap = wrapped({base}.{attr})\n"
    )
    ns = run_sourced(tmp_path, code)
    assert ns["r_true"] == {key: v_key, attr: v_attr}
    assert ns["r_false"] == {key: v_key, f"{base}.{attr}": v_attr}
    assert ns["r_mixed"] == {key: v_key, attr: v_attr, "extra": v_extra}
    assert ns["r_wrap"] == {f"{base}.{attr}": v_attr}


@prop(max_examples=30)
@given(
    ids=st.lists(IDENT, min_size=2, max_size=2, unique=True),
    vals=st.lists(_TEXT, min_size=2, max_size=2),
    prefix=st.text(alphabet="ab =:->\u03b1", max_size=3),
    sep=st.text(alphabet=" =:->\u03b1", max_size=2),
)
def test_debug_name_value_rendering(tmp_path, ids, vals, prefix, sep):
    v1, v2 = ids
    val1, val2 = vals
    code = (
        "from varname.helpers import debug\n"
        f"{v1} = {val1!r}\n"
        f"{v2} = {val2!r}\n"
        f"debug({v1})\n"
        f"debug({v1}, {v2}, merge=True, prefix={prefix!r}, sep={sep!r}, repr=False)\n"
        f"debug({v1}, {v2})\n"
    )
    out = io.StringIO()
    with redirect_stdout(out):
        run_sourced(tmp_path, code)
    expected = (
        f"DEBUG: {v1}={val1!r}\n"
        f"{prefix}{v1}{sep}{val1}, {v2}{sep}{val2}\n"
        f"DEBUG: {v1}={val1!r}\n"
        f"DEBUG: {v2}={val2!r}\n"
    )
    assert out.getvalue() == expected


@prop(max_examples=40)
@given(ids=st.lists(IDENT, min_size=5, max_size=5, unique=True), val=st.integers(-5, 5))
def test_register_decorator_naming_cleanup(tmp_path, ids, val):
    cls_name, inst_var, func_name, func_target, boom_target = ids
    code = (
        "from varname.helpers import register\n"
        "@register\n"
        f"class {cls_name}:\n"
        "    def __init__(self, v=0):\n"
        "        self.v = v\n"
        f"{inst_var} = {cls_name}({val!r})\n"
        "@register\n"
        f"def {func_name}():\n"
        "    return __varname__\n"
        f"{func_target} = {func_name}()\n"
        "@register\n"
        "def boom():\n"
        "    raise ValueError(__varname__)\n"
        "caught = None\n"
        "try:\n"
        f"    {boom_target} = boom()\n"
        "except ValueError as err:\n"
        "    caught = str(err)\n"
    )
    ns = run_sourced(tmp_path, code)
    assert getattr(ns[inst_var], "__varname__") == inst_var
    assert ns[inst_var].v == val
    assert ns[func_target] == func_target
    assert ns["caught"] == boom_target
    assert "__varname__" not in ns


@prop(max_examples=30)
@given(ids=st.lists(IDENT, min_size=3, max_size=3, unique=True))
def test_will_attribute_name_contexts(tmp_path, ids):
    obj, method, attr2 = ids
    code = (
        "from varname import will\n"
        "class C:\n"
        "    def __init__(self):\n"
        "        self.will = None\n"
        "    @property\n"
        "    def iwill(self):\n"
        "        self.will = will(raise_exc=False)\n"
        "        return self\n"
        f"    def {method}(self):\n"
        '        return "done"\n'
        f"{obj} = C()\n"
        f"none_result = {obj}.iwill\n"
        f"result = {obj}.iwill.{method}()\n"
        "def i_will():\n"
        "    iwill = will()\n"
        "    func = lambda: 0\n"
        "    func.will = iwill\n"
        f"    setattr(func, {attr2!r}, func)\n"
        "    return func\n"
        f"holder = i_will().{attr2}\n"
    )
    ns = run_sourced(tmp_path, code)
    assert ns["result"] == "done"
    assert ns[obj].will == method
    assert ns["none_result"] is ns[obj]
    assert ns["holder"].will == attr2
