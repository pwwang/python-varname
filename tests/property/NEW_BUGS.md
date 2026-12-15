# New bugs found while writing property tests

## `ignore=[module]` fails for modules loaded after `inspect.modulesbyfile` is first populated

Discovered while covering `de05e95300ab6a6eb8f3cec9e69473c2a9f03281` ("0.6.0 (#39)") with
the `ignore` property test (`tests/property/test_invariants.py::test_ignore_qualname_regex_function`).

`varname.utils.cached_getmodule` is a thin `lru_cache` wrapper around
`inspect.getmodule`. `inspect.getmodule` builds a filename -> module map
(`inspect.modulesbyfile`) once and never invalidates it. A module that is
dynamically loaded into `sys.modules` *after* the first `inspect.getmodule`
call is therefore invisible to `inspect.getmodule`, so
`IgnoreModule.match` / `IgnoreModuleQualname.match` cannot recognize frames
from it. `varname(ignore=[that_module])` then stops on the wrapper frame and
raises `ImproperUseError`.

Minimal reproducer (current `property-tests` branch, base master):

```python
# run from the repo root with the repo venv, e.g.
#   python /path/to/this_file.py   (one process, two iterations)
import sys, tempfile, pathlib, importlib.util
from varname import varname

tmp = pathlib.Path(tempfile.mkdtemp())

def run_once(i):
    modname = f"prop_ignore_mod_{i}"
    mp = tmp / f"{modname}.py"
    mp.write_text("def Wrap(ignore, inner):\n    return inner(ignore)\n")
    spec = importlib.util.spec_from_file_location(modname, mp)
    module = importlib.util.module_from_spec(spec)
    sys.modules[modname] = module
    spec.loader.exec_module(module)
    code = (
        "from varname import varname\n"
        "def Inner(ignore):\n    return varname(ignore=ignore)\n"
        "Result = mod.Wrap(ignore, Inner)\n"
    )
    sp = tmp / f"snippet_{i}.py"
    sp.write_text(code)
    ns = {"__name__": f"snippet_{i}", "__file__": str(sp),
          "mod": module, "ignore": [module]}
    exec(compile(code, str(sp), "exec"), ns)
    return ns.get("Result")

print("iteration 0:", run_once(0))  # Result
print("iteration 1:", run_once(1))  # raises ImproperUseError
```

Observed: iteration 0 prints `Result`, iteration 1 raises
`varname.utils.ImproperUseError: Caller doesn't assign the result directly to
variable(s).` (pointing at `return inner(ignore)` in the wrapper). After
iteration 0, `inspect.modulesbyfile` is already cached without
`prop_ignore_mod_1.py`.

Not patched here (library source is out of scope for the property-tests
branch). The property test isolates each ignore-spec shape in a fresh
subprocess so it is not affected by this unrelated cache-staleness bug; a
possible fix is to resolve a frame's module via `frame.f_globals["__name__"]`
/ `sys.modules` instead of relying on `inspect.modulesbyfile`, or to drop the
`lru_cache` and invalidate on miss.
