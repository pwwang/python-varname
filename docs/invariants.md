# Implicit invariants — `python-varname`

Scope: `varname` frame/AST name retrieval and its caches. The signature cache is flagged for caching correctness.

Status legend: **proven** = step-by-step argument from cited lines (plus tests where noted); **argued-only** = argued from cited lines and/or a bounded hypothesis search, not a proof; **counterexample found** = minimized failing case saved as an `xfail` test in `tests/test_invariants.py`; **unverified** = not established.

| ID | Invariant | Location | Status | Opt-relevant | Evidence |
|----|-----------|----------|--------|--------------|----------|
| INV-1 | `_cached_func_signature(func)` equals `inspect.signature(func, follow_wrapped=False)` for plain functions | `varname/utils.py:468-478` | counterexample found | YES — cache keyed by function identity misses changes to `func.__code__`/`__defaults__` | Argument: lru_cache keys on the function object (469-471), but `inspect.signature` reads `__code__`/`__defaults__`. Replacing `f.__code__` with `g.__code__` leaves the cached `(a, b=1)` while `inspect.signature(f)` is `(x, y, z=1)`. Minimized `xfail` test `test_cached_signature_tracks_function_code`. |
| INV-2 | `cached_getmodule(code)` agrees with `inspect.getmodule(code)` for module-level code objects and is deterministic | `varname/utils.py:168-171` | argued-only | YES — lru_cache keyed by code object; result depends on mutable `sys.modules` state | Argument: pure memo around `inspect.getmodule(codeobj)`; for a code object from an already-imported module the lookup is by `co_filename` against `sys.modules` and is stable. If a module with that filename is imported/registered *after* a miss was cached, the cached `None` would be stale; argued-only (low risk). Passing test `test_cached_getmodule_matches_inspect`. |
| INV-3 | `varname()` raises `ImproperUseError` when its result is not directly assigned and returns the rightmost target on chained assignment (with a warning) | `varname/core.py:106-154` | proven | No | Argument: `get_node(frame+1, ...)` retrieves the calling node (109); `lookfor_parent_assign(..., strict=strict)` (115); missing assign raises `ImproperUseError` (116-122); multiple targets emits `MultiTargetAssignmentWarning` and uses `node.targets[-1]` (127-133); names tuple handling 137-154. Existing suite `tests/test_varname.py` exercises direct assignment/unassigned errors; in this pass `tests/test_invariants.py::test_varname_ast_node_name_examples` covers `node_name` on representative AST shapes. |
| INV-4 | `IgnoreList` frame access is lazy and monotonic in frame depth | `varname/ignore.py:120-142` | proven | No | Argument: `_advance_to(index)` repeatedly appends `_LazyFrameInfo(self._next_frame)` and moves to `f_back` until index is covered or the stack ends (124-130); `has_index`/`__getitem__` call it only when needed (132-142), never removing earlier frames. Passing test `test_framestack_monotonic`. |
| INV-5 | `varname`'s frame offset accounts for its own wrapper frame (caller asks for frame N and gets the N-th non-ignored caller frame) | `varname/core.py:31-37, 109` | argued-only | No | Argument: docstring defines frame semantics (47-53) and line 109 calls `get_node(frame + 1, ...)` to skip the `varname()` frame itself; the IgnoreList default ignores varname/stdlib frames. Argument covers the intended offset; behavior under custom `ignore` tuples is delegated to `IgnoreList` matching (ignore.py) and not fully proven. |

## Details
### INV-1
- Invariant: `_cached_func_signature(func)` equals `inspect.signature(func, follow_wrapped=False)` for plain functions
- Location: `varname/utils.py:468-478`
- Status: **counterexample found**
- Optimization relevance: YES — cache keyed by function identity misses changes to `func.__code__`/`__defaults__`
- Evidence: Argument: lru_cache keys on the function object (469-471), but `inspect.signature` reads `__code__`/`__defaults__`. Replacing `f.__code__` with `g.__code__` leaves the cached `(a, b=1)` while `inspect.signature(f)` is `(x, y, z=1)`. Minimized `xfail` test `test_cached_signature_tracks_function_code`.

### INV-2
- Invariant: `cached_getmodule(code)` agrees with `inspect.getmodule(code)` for module-level code objects and is deterministic
- Location: `varname/utils.py:168-171`
- Status: **argued-only**
- Optimization relevance: YES — lru_cache keyed by code object; result depends on mutable `sys.modules` state
- Evidence: Argument: pure memo around `inspect.getmodule(codeobj)`; for a code object from an already-imported module the lookup is by `co_filename` against `sys.modules` and is stable. If a module with that filename is imported/registered *after* a miss was cached, the cached `None` would be stale; argued-only (low risk). Passing test `test_cached_getmodule_matches_inspect`.

### INV-3
- Invariant: `varname()` raises `ImproperUseError` when its result is not directly assigned and returns the rightmost target on chained assignment (with a warning)
- Location: `varname/core.py:106-154`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: `get_node(frame+1, ...)` retrieves the calling node (109); `lookfor_parent_assign(..., strict=strict)` (115); missing assign raises `ImproperUseError` (116-122); multiple targets emits `MultiTargetAssignmentWarning` and uses `node.targets[-1]` (127-133); names tuple handling 137-154. Existing suite `tests/test_varname.py` exercises direct assignment/unassigned errors; in this pass `tests/test_invariants.py::test_varname_ast_node_name_examples` covers `node_name` on representative AST shapes.

### INV-4
- Invariant: `IgnoreList` frame access is lazy and monotonic in frame depth
- Location: `varname/ignore.py:120-142`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: `_advance_to(index)` repeatedly appends `_LazyFrameInfo(self._next_frame)` and moves to `f_back` until index is covered or the stack ends (124-130); `has_index`/`__getitem__` call it only when needed (132-142), never removing earlier frames. Passing test `test_framestack_monotonic`.

### INV-5
- Invariant: `varname`'s frame offset accounts for its own wrapper frame (caller asks for frame N and gets the N-th non-ignored caller frame)
- Location: `varname/core.py:31-37, 109`
- Status: **argued-only**
- Optimization relevance: No
- Evidence: Argument: docstring defines frame semantics (47-53) and line 109 calls `get_node(frame + 1, ...)` to skip the `varname()` frame itself; the IgnoreList default ignores varname/stdlib frames. Argument covers the intended offset; behavior under custom `ignore` tuples is delegated to `IgnoreList` matching (ignore.py) and not fully proven.
