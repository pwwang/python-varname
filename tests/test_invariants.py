import inspect
import pytest

from varname import varname
from varname.core import ImproperUseError
from varname.utils import cached_getmodule, _cached_func_signature
from varname.ignore import _LazyFrameList


def _somefunc():
    pass


def test_varname_ast_node_name_examples():
    import ast
    from varname.utils import node_name
    assert node_name(ast.parse("a").body[0].value) == "a"
    assert node_name(ast.parse("a.b").body[0].value) == "a.b"
    assert node_name(ast.parse("[a, b]").body[0].value) == ("a", "b")
    assert node_name(ast.parse("a + b").body[0].value) == "a + b"


def test_cached_getmodule_matches_inspect():
    import varname.utils as u
    assert cached_getmodule(_somefunc.__code__) is inspect.getmodule(_somefunc)
    assert cached_getmodule(_somefunc.__code__) is u.cached_getmodule(_somefunc.__code__)


def test_framestack_monotonic():
    import inspect as _inspect
    frame = _inspect.currentframe()
    fs = _LazyFrameList(frame)
    assert fs.has_index(0)
    first = fs[0]
    assert fs[0] is first
    assert fs.has_index(1)
    assert fs[0] is first


@pytest.mark.xfail(strict=True, reason=(
    "_cached_func_signature is an lru_cache keyed by function identity; "
    "replacing func.__code__ leaves the old signature cached and disagrees "
    "with inspect.signature(func, follow_wrapped=False)."
))
def test_cached_signature_tracks_function_code():
    def f(a, b=1): pass
    def g(x, y, z): pass
    _cached_func_signature(f)
    f.__code__ = g.__code__
    assert _cached_func_signature(f) == inspect.signature(f, follow_wrapped=False)
