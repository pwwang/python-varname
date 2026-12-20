"""Dark magics about variable names in python"""

__version__ = "1.1.1"

__all__ = [
    "varname",
    "nameof",
    "will",
    "argname",
    "config",
    "VarnameException",
    "VarnameRetrievingError",
    "ImproperUseError",
    "QualnameNonUniqueError",
    "VarnameWarning",
    "MultiTargetAssignmentWarning",
    "MaybeDecoratedFunctionWarning",
    "UsingExecWarning",
]

_CORE_NAMES = ("varname", "nameof", "will", "argname")
_UTILS_NAMES = (
    "config",
    "VarnameException",
    "VarnameRetrievingError",
    "ImproperUseError",
    "QualnameNonUniqueError",
    "VarnameWarning",
    "MultiTargetAssignmentWarning",
    "MaybeDecoratedFunctionWarning",
    "UsingExecWarning",
)
_SUBMODULES = ("core", "utils", "ignore", "helpers")


def __getattr__(name):
    # Imported lazily: varname.core/utils pull in executing, ast, inspect and
    # dis (~15ms), none of which are needed just to import the package.
    from importlib import import_module

    if name in _CORE_NAMES:
        core = import_module(f"{__name__}.core")
        for attr in _CORE_NAMES:
            globals()[attr] = getattr(core, attr)
        return globals()[name]
    if name in _UTILS_NAMES:
        utils = import_module(f"{__name__}.utils")
        for attr in _UTILS_NAMES:
            globals()[attr] = getattr(utils, attr)
        return globals()[name]
    if name in _SUBMODULES:
        module = import_module(f"{__name__}.{name}")
        globals()[name] = module
        return module
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
