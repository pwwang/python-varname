# Property Test Mapping - python-varname

- **Repo:** python-varname
- **Branch:** property-tests
- **Base:** origin/master
- **Command:** `/home/pwwang/github/python-varname/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q`
- **Test count:** 30

## Tests

### `tests/property/test_invariants.py::test_varname_multi_vars_target_shapes`

- **Invariant:** With multi_vars=True, varname returns every left-hand-side name in assignment-target order and shape for nested list/tuple targets, while a lone simple target still yields a one-element tuple.
- **Primary fix:** `09498d86a440e6b49af3016e9d6b290110fab524` (2020-11-26 - Allow `varname.varname` to receive multiple variables on the left-hand side (#29))
- **Pre-fix commit:** `6a1e8bd16a0ff498959d288d2059d394fc704800`
- **Pre-fix buggy behaviour the test should expose:** multi_vars=True and multi-variable LHS target names/shapes were not supported by varname.
- **Related commits:** `09498d86a440e6b49af3016e9d6b290110fab524` (2020-11-26 - Allow `varname.varname` to receive multiple variables on the left-hand side (#29))

### `tests/property/test_invariants.py::test_varname_starred_target_names`

- **Invariant:** Starred assignment targets preserve the star marker on the corresponding captured name while all other target names remain unstarred.
- **Primary fix:** `350c6c54c4c0013606fa7c3ccfad9d5bb2cc7efa` (2023-04-23 - ✨ Support starred variable for varname() (#96))
- **Pre-fix commit:** `362a8a9ee06ae477b223752229c3cff003b30ce1`
- **Pre-fix buggy behaviour the test should expose:** Starred target nodes were unsupported in node_name, so varname raised an error or lost the *name entry.
- **Related commits:** `350c6c54c4c0013606fa7c3ccfad9d5bb2cc7efa` (2023-04-23 - ✨ Support starred variable for varname() (#96))

### `tests/property/test_invariants.py::test_varname_attribute_and_basic_subscript_naming`

- **Invariant:** varname names an attribute target by its full dotted path and a basic constant/name subscript target by its bracketed expression.
- **Primary fix:** `ea1ec82fa608d13cb6d44f849b9df3c6a7c90501` (2024-02-04 - 0.13.0 (#105))
- **Pre-fix commit:** `be560cc2947413790c9a85302254de6cf239433c`
- **Pre-fix buggy behaviour the test should expose:** Attribute targets returned only the final attribute segment and basic subscript assignment targets were rejected as unsupported nodes.
- **Related commits:** `529a90b6e8bc090117ba617424abb9e1a2d0c002` (2020-08-11 - Support attributes in varname and nameof (#14)); `ea1ec82fa608d13cb6d44f849b9df3c6a7c90501` (2024-02-04 - 0.13.0 (#105))

### `tests/property/test_invariants.py::test_annotated_assignment_target`

- **Invariant:** An annotated assignment target is recovered by varname as the assigned plain or dotted attribute name, never losing the annotation context.
- **Primary fix:** `bd6b2d5e5f394afdfc6fef36b7ce1180c43b6a09` (2020-12-23 - Allow varname to play with type annotation context (#32))
- **Pre-fix commit:** `e00c0716adc4f0b188218a7533ff499537f3ea26`
- **Pre-fix buggy behaviour the test should expose:** AnnAssign targets were not treated as assignments, so varname could not recover the annotated target name.
- **Related commits:** `bd6b2d5e5f394afdfc6fef36b7ce1180c43b6a09` (2020-12-23 - Allow varname to play with type annotation context (#32))

### `tests/property/test_invariants.py::test_varname_walrus_assignment`

- **Invariant:** Named-expression assignment targets (walrus :=) yield the assigned variable name in list, conditional and value expression contexts.
- **Primary fix:** `7e42e8a5523a259a277d7e397536f4f2705e77d6` (2026-04-16 - fix: fix named expressions in assignment types)
- **Pre-fix commit:** `dd1146ecc6235e053ff3587bb321abd75e2754a7`
- **Pre-fix buggy behaviour the test should expose:** ast.NamedExpr was missing from assignment node types, so walrus assignments failed with ImproperUseError.
- **Related commits:** `d3182fd1deefc89c079100de986fdf5034616c5e` (2021-08-10 - 0.7.2 (#59)); `7e42e8a5523a259a277d7e397536f4f2705e77d6` (2026-04-16 - fix: fix named expressions in assignment types)

### `tests/property/test_invariants.py::test_strict_mode_direct_assignment`

- **Invariant:** strict=True rejects indirect assignment wrappers with ImproperUseError while strict=False returns the enclosing target name, and explicit strict values control that distinction.
- **Primary fix:** `d3182fd1deefc89c079100de986fdf5034616c5e` (2021-08-10 - 0.7.2 (#59))
- **Pre-fix commit:** `867e4aeec892915c496a31a19cfd933a6d67fc8a`
- **Pre-fix buggy behaviour the test should expose:** varname did not accept or enforce the strict assignment mode, so indirect assignments could not be rejected.
- **Related commits:** `d3182fd1deefc89c079100de986fdf5034616c5e` (2021-08-10 - 0.7.2 (#59)); `059f7f748b3dd5eb6d08d7ecca92d026ba4b11d6` (2021-08-13 - 0.8.0 (#63))

### `tests/property/test_invariants.py::test_multiple_target_assignment_rightmost`

- **Invariant:** For a chained assignment a = b = ... = expr, varname selects the rightmost target and emits MultiTargetAssignmentWarning.
- **Primary fix:** `059f7f748b3dd5eb6d08d7ecca92d026ba4b11d6` (2021-08-13 - 0.8.0 (#63))
- **Pre-fix commit:** `67ee70ff477109324beebfea21663a156160760b`
- **Pre-fix buggy behaviour the test should expose:** Chained assignments selected the leftmost/first target and did not emit MultiTargetAssignmentWarning.
- **Related commits:** `059f7f748b3dd5eb6d08d7ecca92d026ba4b11d6` (2021-08-13 - 0.8.0 (#63))

### `tests/property/test_invariants.py::test_varname_subscript_dynamic_expression_naming`

- **Invariant:** Subscript assignment targets containing dynamic binary, comparison, boolean or unary index expressions preserve the full normalized expression text.
- **Primary fix:** `d7b67e4549b084cdddfdff9334a209c1e4e58157` (2025-12-01 - feat: enhanced Subscript Support for Dynamic Indexing for varname (#119))
- **Pre-fix commit:** `577c803af1d919bf20ae2a4da170d8536b795c84`
- **Pre-fix buggy behaviour the test should expose:** Dynamic index expressions in subscript assignment targets were not supported by node_name.
- **Related commits:** `d7b67e4549b084cdddfdff9334a209c1e4e58157` (2025-12-01 - feat: enhanced Subscript Support for Dynamic Indexing for varname (#119))

### `tests/property/test_invariants.py::test_varname_subscript_slice_and_nested_naming`

- **Invariant:** Subscript naming preserves slice components including step-only slices and recursively renders nested list/tuple container subscripts.
- **Primary fix:** `fc923dd5209b3c71dc06558980781f76950271f5` (2026-12-01 - fix: correct slice naming, argname star handling and frame errors; 6x speedup (#122))
- **Pre-fix commit:** `578a9fe6ee0a8423f5fc22c7e461b894fb69595a`
- **Pre-fix buggy behaviour the test should expose:** Step-only slices dropped the step (for example c[::2] was named c[:]) and nested list/tuple subscripts raised TypeError or were rejected.
- **Related commits:** `fc923dd5209b3c71dc06558980781f76950271f5` (2026-12-01 - fix: correct slice naming, argname star handling and frame errors; 6x speedup (#122))

### `tests/property/test_invariants.py::test_nameof_attribute_names`

- **Invariant:** nameof on a dotted attribute returns the final attribute name by default and the full dotted source when vars_only=False.
- **Primary fix:** `529a90b6e8bc090117ba617424abb9e1a2d0c002` (2020-08-11 - Support attributes in varname and nameof (#14))
- **Pre-fix commit:** `1319c549f75b599d78108572cdb54a1d6e054f3c`
- **Pre-fix buggy behaviour the test should expose:** nameof lacked attribute support and vars_only full-source retrieval for dotted attribute expressions.
- **Related commits:** `529a90b6e8bc090117ba617424abb9e1a2d0c002` (2020-08-11 - Support attributes in varname and nameof (#14)); `e63db96accee4b661d9d0fb2c2779efa5d3d91c0` (2021-02-02 - Using argname to reimplement nameof (#44)); `ea1ec82fa608d13cb6d44f849b9df3c6a7c90501` (2024-02-04 - 0.13.0 (#105))

### `tests/property/test_invariants.py::test_nameof_names_and_sources`

- **Invariant:** nameof returns variable names for single and multiple variables, full source under vars_only=False, and rejects unsupported expression forms with ImproperUseError.
- **Primary fix:** `821bb86c81f516246c8d43c672383625032a81e1` (2025-06-20 - revert: bring nameof back (#117))
- **Pre-fix commit:** `86236b62f12dc5b7840009dd32c50fb550d491de`
- **Pre-fix buggy behaviour the test should expose:** The public varname.nameof API was absent after the 0.14 deprecation, so importing and calling it failed.
- **Related commits:** `41f25414a71ae69879cc12ae0586da63b8636ae3` (2020-07-17 - Fix #5 and fit nameof in more cases); `e63db96accee4b661d9d0fb2c2779efa5d3d91c0` (2021-02-02 - Using argname to reimplement nameof (#44)); `821bb86c81f516246c8d43c672383625032a81e1` (2025-06-20 - revert: bring nameof back (#117))

### `tests/property/test_invariants.py::test_bytecode_nameof_fallback`

- **Invariant:** When source is unavailable in exec/<string>, nameof falls back to bytecode inspection to recover variable and attribute names and raises VarnameRetrievingError for multi-argument expressions it cannot reconstruct.
- **Primary fix:** `4cdd1dd295214119467cea728bcbdef6bbf05f26` (2022-09-26 - Python 3.11 support (#89))
- **Pre-fix commit:** `6a9d9d95d84505d8078616c75d2ddd4439f726d9`
- **Pre-fix buggy behaviour the test should expose:** bytecode_nameof did not handle Python 3.11/3.12 bytecode/caches and fallback validation, so nameof in exec/<string> failed or raised incorrectly.
- **Related commits:** `aff7a917209120bca857efec4ce7f8b7345ae3ec` (2020-08-03 - Alternative way of testing bytecode nameof (#10)); `c58d3d8e4ce8658cb19c764e7b1ace880bb6c8da` (2020-08-10 - Drop support for pytest, don't try to find node when executing fails (#15)); `a54d3b759d2e32e955f300f724fd8e09917e19cf` (2020-11-02 - Move source check in _bytecode_nameof to nameof. #24); `4cdd1dd295214119467cea728bcbdef6bbf05f26` (2022-09-26 - Python 3.11 support (#89))

### `tests/property/test_invariants.py::test_argname_positional_sources`

- **Invariant:** argname with string argument names returns the exact source text of each requested positional argument in call order, whether variables or constants.
- **Primary fix:** `28f86246d4ad675682f35da6c844e3e9bd93aa48` (2021-01-28 - Add argname to retrieve argument names/sources passed to a function (#42))
- **Pre-fix commit:** `de05e95300ab6a6eb8f3cec9e69473c2a9f03281`
- **Pre-fix buggy behaviour the test should expose:** argname did not yet exist with argument-name source retrieval (and later string-name arguments were introduced by the argname/argname2 switch).
- **Related commits:** `28f86246d4ad675682f35da6c844e3e9bd93aa48` (2021-01-28 - Add argname to retrieve argument names/sources passed to a function (#42)); `059f7f748b3dd5eb6d08d7ecca92d026ba4b11d6` (2021-08-13 - 0.8.0 (#63))

### `tests/property/test_invariants.py::test_argname_star_selection_and_expansion`

- **Invariant:** argname expands *args to its element source names, handles empty varargs, and does not leak star expansion into subsequent arguments or subscripted arguments.
- **Primary fix:** `fc923dd5209b3c71dc06558980781f76950271f5` (2026-12-01 - fix: correct slice naming, argname star handling and frame errors; 6x speedup (#122))
- **Pre-fix commit:** `578a9fe6ee0a8423f5fc22c7e461b894fb69595a`
- **Pre-fix buggy behaviour the test should expose:** A star-expansion flag leaked from *args to following argname arguments, expanding the next argument value characters instead of returning its source name.
- **Related commits:** `e63db96accee4b661d9d0fb2c2779efa5d3d91c0` (2021-02-02 - Using argname to reimplement nameof (#44)); `fc923dd5209b3c71dc06558980781f76950271f5` (2026-12-01 - fix: correct slice naming, argname star handling and frame errors; 6x speedup (#122))

### `tests/property/test_invariants.py::test_argname_kwargs_unpacking`

- **Invariant:** argname on **kwargs returns only explicitly named keyword arguments mapped to their source names and ignores keys arriving via **mapping unpacking.
- **Primary fix:** `867e4aeec892915c496a31a19cfd933a6d67fc8a` (2021-07-07 - Add `ignore` argument to `argname2()` (#55))
- **Pre-fix commit:** `a39f4c9cbe3cbaf8b4988f62bf0a8da9f4b77b1c`
- **Pre-fix buggy behaviour the test should expose:** get_argument_sources mishandled **kwargs: explicit keyword arguments plus **mapping unpacking could error or include bogus keys.
- **Related commits:** `e63db96accee4b661d9d0fb2c2779efa5d3d91c0` (2021-02-02 - Using argname to reimplement nameof (#44)); `867e4aeec892915c496a31a19cfd933a6d67fc8a` (2021-07-07 - Add `ignore` argument to `argname2()` (#55)); `059f7f748b3dd5eb6d08d7ecca92d026ba4b11d6` (2021-08-13 - 0.8.0 (#63))

### `tests/property/test_invariants.py::test_argname_ignore_wrapper`

- **Invariant:** argname's ignore parameter skips a decorated wrapper frame when resolving the source names of variadic arguments at the target call site.
- **Primary fix:** `867e4aeec892915c496a31a19cfd933a6d67fc8a` (2021-07-07 - Add `ignore` argument to `argname2()` (#55))
- **Pre-fix commit:** `a39f4c9cbe3cbaf8b4988f62bf0a8da9f4b77b1c`
- **Pre-fix buggy behaviour the test should expose:** argname lacked ignore support for wrapper frames and/or the string/star argument API needed to select those sources.
- **Related commits:** `867e4aeec892915c496a31a19cfd933a6d67fc8a` (2021-07-07 - Add `ignore` argument to `argname2()` (#55)); `059f7f748b3dd5eb6d08d7ecca92d026ba4b11d6` (2021-08-13 - 0.8.0 (#63))

### `tests/property/test_invariants.py::test_argname_dispatch_resolution`

- **Invariant:** argname resolution works with singledispatch dispatch functions and explicit func/dispatch targets, returning each argument's source text regardless of registered type implementation.
- **Primary fix:** `a39f4c9cbe3cbaf8b4988f62bf0a8da9f4b77b1c` (2021-07-06 - 0.7.0 (#54))
- **Pre-fix commit:** `54075dbb1617702d63edecd92bb5417debed7890`
- **Pre-fix buggy behaviour the test should expose:** argname lacked singledispatch func/dispatch resolution and wrong-frame argument handling.
- **Related commits:** `a39f4c9cbe3cbaf8b4988f62bf0a8da9f4b77b1c` (2021-07-06 - 0.7.0 (#54)); `059f7f748b3dd5eb6d08d7ecca92d026ba4b11d6` (2021-08-13 - 0.8.0 (#63))

### `tests/property/test_invariants.py::test_argname_attribute_item_operator_reconstruction`

- **Invariant:** argname reconstructs argument sources for dunder attribute/item access and binary/comparison operators using both vars_only forms.
- **Primary fix:** `219a18dc30d438152135be557eddd4db6a14f2c2` (2022-07-25 - 0.9.0 (#84))
- **Pre-fix commit:** `8ec7a869364a1016a482c6143752afeba3a7f8d4`
- **Pre-fix buggy behaviour the test should expose:** argname did not reconstruct dunder attribute/item/operator argument sources and did not support constants with vars_only.
- **Related commits:** `219a18dc30d438152135be557eddd4db6a14f2c2` (2022-07-25 - 0.9.0 (#84))

### `tests/property/test_invariants.py::test_ignore_qualname_regex_function`

- **Invariant:** Ignore lists accept a module, a function, a (module, qualname) pair, and a wildcard qualname pair to skip the wrapper frame uniformly and still name the caller frame assignment.
- **Primary fix:** `de05e95300ab6a6eb8f3cec9e69473c2a9f03281` (2021-01-25 - 0.6.0 (#39))
- **Pre-fix commit:** `a9c86fcbe97c78c1f86d77a6980ea62529029cd4`
- **Pre-fix buggy behaviour the test should expose:** The ignore system did not accept module, function, (module, qualname) or wildcard qualname entries to skip wrapper frames.
- **Related commits:** `de05e95300ab6a6eb8f3cec9e69473c2a9f03281` (2021-01-25 - 0.6.0 (#39))

### `tests/property/test_invariants.py::test_ignore_pathlib_equivalence`

- **Invariant:** pathlib.Path and string forms of file or directory ignore entries are equivalent, skipping a frame from that module in both representations.
- **Primary fix:** `c31b9b5adf9ac80bc3ffdcfde3ca678be727c4bf` (2021-03-01 - Allow pathlib.Path object to be used in ignore items (#48))
- **Pre-fix commit:** `a149ab3c336bfe0595ca04815134d395e17f2c28`
- **Pre-fix buggy behaviour the test should expose:** pathlib.Path ignore entries were not recognized as file/directory ignore items, so the wrapper frame was not skipped.
- **Related commits:** `c31b9b5adf9ac80bc3ffdcfde3ca678be727c4bf` (2021-03-01 - Allow pathlib.Path object to be used in ignore items (#48))

### `tests/property/test_invariants.py::test_ignore_stdlib_site_packages_separation`

- **Invariant:** Default ignore rules treat standard-library module files as ignored while third-party files under site-packages inside the stdlib directory are not ignored.
- **Primary fix:** `a149ab3c336bfe0595ca04815134d395e17f2c28` (2021-03-01 - 0.6.3 (#47))
- **Pre-fix commit:** `e63db96accee4b661d9d0fb2c2779efa5d3d91c0`
- **Pre-fix buggy behaviour the test should expose:** IgnoreStdlib treated third-party modules under stdlib/site-packages as standard-library files and ignored them.
- **Related commits:** `a149ab3c336bfe0595ca04815134d395e17f2c28` (2021-03-01 - 0.6.3 (#47))

### `tests/property/test_invariants.py::test_rich_exc_message_fallback_no_source`

- **Invariant:** rich_exc_message degrades gracefully to the plain message plus newline when source lines cannot be retrieved or no frame is attached.
- **Primary fix:** `b9bdf2237da63bb2fef7371a854197d4d19e8b00` (2021-08-30 - 0.8.1 (#65))
- **Pre-fix commit:** `017c1f24952281aada86705d4c419e4677c58a29`
- **Pre-fix buggy behaviour the test should expose:** rich_exc_message called inspect source lookup without catching OSError, leaking an exception when source was unavailable.
- **Related commits:** `4733a576887d10bbc2ae65728762c7b06d799214` (2021-08-10 - 0.7.3 (#61)); `b9bdf2237da63bb2fef7371a854197d4d19e8b00` (2021-08-30 - 0.8.1 (#65))

### `tests/property/test_invariants.py::test_exception_warning_hierarchy_rich_message`

- **Invariant:** varname exception and warning classes share their documented root hierarchy, and rich ImproperUseError messages include the offending source line and caret.
- **Primary fix:** `4733a576887d10bbc2ae65728762c7b06d799214` (2021-08-10 - 0.7.3 (#61))
- **Pre-fix commit:** `d3182fd1deefc89c079100de986fdf5034616c5e`
- **Pre-fix buggy behaviour the test should expose:** VarnameException/VarnameWarning root classes and rich source/caret ImproperUseError messages were missing.
- **Related commits:** `4733a576887d10bbc2ae65728762c7b06d799214` (2021-08-10 - 0.7.3 (#61))

### `tests/property/test_invariants.py::test_improper_use_error_classification`

- **Invariant:** Improper varname usage (multi-target LHS without multi_vars and unsupported assignment target nodes) consistently raises ImproperUseError rather than node-retrieval errors.
- **Primary fix:** `218cbf0e3fbec5c001994598ff313440a880411f` (2021-04-28 - 0.6.4 (#50))
- **Pre-fix commit:** `c31b9b5adf9ac80bc3ffdcfde3ca678be727c4bf`
- **Pre-fix buggy behaviour the test should expose:** Improper uses raised VarnameRetrievingError (or no ImproperUseError class was exported) instead of distinguishing ImproperUseError.
- **Related commits:** `218cbf0e3fbec5c001994598ff313440a880411f` (2021-04-28 - 0.6.4 (#50))

### `tests/property/test_invariants.py::test_frame_index_out_of_range_errors`

- **Invariant:** Out-of-range negative or too-high frame indexes yield None when raise_exc=False and VarnameRetrievingError for varname, will, nameof and argname when raise_exc=True.
- **Primary fix:** `fc923dd5209b3c71dc06558980781f76950271f5` (2026-12-01 - fix: correct slice naming, argname star handling and frame errors; 6x speedup (#122))
- **Pre-fix commit:** `578a9fe6ee0a8423f5fc22c7e461b894fb69595a`
- **Pre-fix buggy behaviour the test should expose:** Out-of-range or negative frame indexes leaked AttributeError/IndexError from executing instead of returning None or raising VarnameRetrievingError as documented.
- **Related commits:** `fc923dd5209b3c71dc06558980781f76950271f5` (2026-12-01 - fix: correct slice naming, argname star handling and frame errors; 6x speedup (#122))

### `tests/property/test_invariants.py::test_exec_code_visible_source`

- **Invariant:** exec_code makes runtime source available to varname so names resolve from compiled code, and leaves no temporary source file behind on success or failure.
- **Primary fix:** `be560cc2947413790c9a85302254de6cf239433c` (2023-11-28 - 0.12.2 (#103))
- **Pre-fix commit:** `84320c6b7e06d57b170932e999531ca72116ca6d`
- **Pre-fix buggy behaviour the test should expose:** helpers.exec_code did not exist, and temporary source cleanup on execution failure was later missing.
- **Related commits:** `be560cc2947413790c9a85302254de6cf239433c` (2023-11-28 - 0.12.2 (#103)); `fc923dd5209b3c71dc06558980781f76950271f5` (2026-12-01 - fix: correct slice naming, argname star handling and frame errors; 6x speedup (#122))

### `tests/property/test_invariants.py::test_jsobj_vars_only_and_frame_wrapping`

- **Invariant:** jsobj builds keys from argument sources, honors vars_only to keep or drop attribute parents, preserves extra keyword keys, and supports frame= wrapping.
- **Primary fix:** `5256347e224b1b9c55a9afcf109ae8b05448a5e9` (2024-07-18 - feat: support frame to allow wrapping for `helpers.jsobj()` (#111))
- **Pre-fix commit:** `14b5c41960d1dd3f01d1e722e601c7b852b7c30f`
- **Pre-fix buggy behaviour the test should expose:** helpers.jsobj lacked the frame keyword for wrapped calls (and earlier lacked vars_only attribute-parent preservation).
- **Related commits:** `e4a01530dd2670ee401beddf72edf59ed0c59318` (2024-07-18 - feat: support vars_only to keep parents of an attribute for `helpers.jsobj()` (#110)); `5256347e224b1b9c55a9afcf109ae8b05448a5e9` (2024-07-18 - feat: support frame to allow wrapping for `helpers.jsobj()` (#111))

### `tests/property/test_invariants.py::test_debug_name_value_rendering`

- **Invariant:** debug renders default name=value lines with repr, supports merged multi-variable lines with custom prefix/sep and repr=False, and prints separate lines for multiple variables.
- **Primary fix:** `1e8f051bd564c77c61924c3cabd504d2ebcabb36` (2020-11-06 - Add a debug function to print variable name and value together. (#27))
- **Pre-fix commit:** `692803386a57e5f75da7570a47f2714846572214`
- **Pre-fix buggy behaviour the test should expose:** helpers.debug did not exist (and later, sep customization for merged lines was missing).
- **Related commits:** `1e8f051bd564c77c61924c3cabd504d2ebcabb36` (2020-11-06 - Add a debug function to print variable name and value together. (#27)); `81a137328233a8a546ad4be54f3b25347b20e5a4` (2021-06-21 - 0.6.5 (#52))

### `tests/property/test_invariants.py::test_register_decorator_naming_cleanup`

- **Invariant:** register decorates classes and functions to bind __varname__ to the assigned target and always cleans up a function's injected global even when it raises.
- **Primary fix:** `de05e95300ab6a6eb8f3cec9e69473c2a9f03281` (2021-01-25 - 0.6.0 (#39))
- **Pre-fix commit:** `a9c86fcbe97c78c1f86d77a6980ea62529029cd4`
- **Pre-fix buggy behaviour the test should expose:** helpers.register did not exist with the register decorator API and cleanup semantics (register was still inject/inject_varname or lived outside varname.helpers).
- **Related commits:** `e00c0716adc4f0b188218a7533ff499537f3ea26` (2020-12-11 - Deprecate inject and introduce register to register classes (#30)); `2e720feaf1fa32746d54445935227c1bc55b4f5e` (2020-12-23 - Pump to 0.5.6 (#38)); `de05e95300ab6a6eb8f3cec9e69473c2a9f03281` (2021-01-25 - 0.6.0 (#39))

### `tests/property/test_invariants.py::test_will_attribute_name_contexts`

- **Invariant:** will returns the attribute name immediately following a property/function call expression and also works for attribute access outside methods.
- **Primary fix:** `c6df53e08e8de6cb4331b32aee271be2b0beb74a` (2020-06-05 - Fix will from a property call)
- **Pre-fix commit:** `e406494594fcc740a747b553a5d16d9eb4233b6b`
- **Pre-fix buggy behaviour the test should expose:** will misidentified the attribute following a property call and could not be used outside properties/methods.
- **Related commits:** `c6df53e08e8de6cb4331b32aee271be2b0beb74a` (2020-06-05 - Fix will from a property call); `1e442e258175faf6520a4945c85a493158c547a9` (2020-08-10 - Fix #17; Fix #18); `1319c549f75b599d78108572cdb54a1d6e054f3c` (2020-08-11 - Allow using will() outside properties/methods (#20))

## Commits

| SHA | Date | Module | Subject | Test / Reason |
|---|---|---|---|---|
| `fc923dd5209b3c71dc06558980781f76950271f5` | 2026-12-01 | `varname/utils.py` | fix: correct slice naming, argname star handling and frame errors; 6x speedup (#122) | `tests/property/test_invariants.py::test_varname_subscript_slice_and_nested_naming` |
| `4893f1b9c7c00708b64d9a87b1335b93a777c0d0` | 2026-04-16 | `varname/core.py` | style: fix type annotations | typing/lint/style only - no runtime behavior change |
| `7e42e8a5523a259a277d7e397536f4f2705e77d6` | 2026-04-16 | `varname/utils.py` | fix: fix named expressions in assignment types | `tests/property/test_invariants.py::test_varname_walrus_assignment` |
| `d7b67e4549b084cdddfdff9334a209c1e4e58157` | 2025-12-01 | `varname/utils.py` | feat: enhanced Subscript Support for Dynamic Indexing for varname (#119) | `tests/property/test_invariants.py::test_varname_subscript_dynamic_expression_naming` |
| `546b57cf6e1819b73f112abe78822f712f18a595` | 2025-06-20 | `varname/utils.py` | fix: update TypeAlias import for compatibility with Python 3.9 | Python 3.9-specific TypeAlias import compatibility - no behavior change on current Python |
| `821bb86c81f516246c8d43c672383625032a81e1` | 2025-06-20 | `varname/core.py` | revert: bring nameof back (#117) | `tests/property/test_invariants.py::test_nameof_names_and_sources` |
| `5c2715ad7865ca2a7683fa83b4502016ea8baf7c` | 2024-10-11 | - | deps: bump up executing to ^2.1 to fix issues with python3.13 | dependency bump only (executing ^2.1, poetry lock/config) - no runtime source change |
| `ef2179cbd02b40d1e5c0dc668186aa5234279f94` | 2024-10-09 | `varname/utils.py` | style: fix mypy error | typing/mypy style fix only - no runtime behavior change |
| `91cb4d65f8166c75b6d2ed23c2d859d87b3c0ab4` | 2024-10-09 | `varname/utils.py` | feat: support python 3.13 (#116) | Python 3.13-specific AST/bytecode compatibility - no behavior change on current Python 3.12 |
| `18d59ff33ff2c29a587605653f82c0ee8001aa2f` | 2024-09-17 | - | switch to poetry-core (#113) | packaging/build backend switch only (poetry-core) - no runtime behavior change |
| `1e07fcecef2d15c6802b76fe45bf9230a77d4832` | 2024-07-18 | `varname/__init__.py` | feat: support frame to allow wrapping for `helpers.jsobj()` (#111) | version/changelog bump to 0.13.3 only - no runtime behavior change |
| `5256347e224b1b9c55a9afcf109ae8b05448a5e9` | 2024-07-18 | `varname/helpers.py` | feat: support frame to allow wrapping for `helpers.jsobj()` (#111) | `tests/property/test_invariants.py::test_jsobj_vars_only_and_frame_wrapping` |
| `e4a01530dd2670ee401beddf72edf59ed0c59318` | 2024-07-18 | `varname/helpers.py` | feat: support vars_only to keep parents of an attribute for `helpers.jsobj()` (#110) | `tests/property/test_invariants.py::test_jsobj_vars_only_and_frame_wrapping` |
| `306992cc29b0d036c38fba3de317939a6fa73ee2` | 2024-05-03 | - | Create py.typed for mypy compatibility (#109) | typing marker (py.typed), README and contributor metadata only - no runtime behavior change |
| `ea1ec82fa608d13cb6d44f849b9df3c6a7c90501` | 2024-02-04 | `varname/utils.py` | 0.13.0 (#105) | `tests/property/test_invariants.py::test_varname_attribute_and_basic_subscript_naming` |
| `be560cc2947413790c9a85302254de6cf239433c` | 2023-11-28 | `varname/helpers.py` | 0.12.2 (#103) | `tests/property/test_invariants.py::test_exec_code_visible_source` |
| `84320c6b7e06d57b170932e999531ca72116ca6d` | 2023-11-27 | `varname/__init__.py` | 0.12.1 (#101) | dependency bump (executing 2.0.1), version and changelog only - no runtime behavior change |
| `fe17e67d063d045a80e0461afaab08ae6a07fc55` | 2023-10-05 | `varname/utils.py` | Fix linting for flake8 in python3.12 | lint/style only for flake8/Python 3.12 - no runtime behavior change |
| `0a0f77be2315f2a286d12f31e77c101604d0c4d0` | 2023-10-05 | `varname/utils.py` | Fix linting for flake8 in python3.12 | lint/style only for flake8/Python 3.12 - no runtime behavior change |
| `ae8fb8f1eb995a4627d2737ae40064cb3b943508` | 2023-06-30 | - | 🔧 Fix typo in deploy job condition | CI workflow typo fix only - no runtime behavior change |
| `add9cd810a753fac721fe4465721e8749b15cbfb` | 2023-06-30 | `varname/helpers.py` | 🚨 Fix type annotation | type annotation fix only - no runtime behavior change |
| `9b28d7d91cd7a25aefb5783ba8d7e20cf447cf72` | 2023-04-23 | - | ✅ Fix tests | tests only - no library runtime change |
| `350c6c54c4c0013606fa7c3ccfad9d5bb2cc7efa` | 2023-04-23 | `varname/utils.py` | ✨ Support starred variable for varname() (#96) | `tests/property/test_invariants.py::test_varname_starred_target_names` |
| `362a8a9ee06ae477b223752229c3cff003b30ce1` | 2023-02-16 | `varname/core.py` | 0.11.0 (#92) | typing overloads, version bump, dependency/CI/docs metadata and Python support drop only - no runtime behavior change |
| `5095f2cf310573aeedd3a82894ce4ce19ed1b0c4` | 2022-12-23 | `varname/core.py` | Update README for shields badges (#91) | commented-out type overloads, dependency/CI/README updates and lint only - no runtime behavior change |
| `4cdd1dd295214119467cea728bcbdef6bbf05f26` | 2022-09-26 | `varname/utils.py` | Python 3.11 support (#89) | `tests/property/test_invariants.py::test_bytecode_nameof_fallback` |
| `6a9d9d95d84505d8078616c75d2ddd4439f726d9` | 2022-09-19 | `varname/__init__.py` | 0.9.1 (#87) | dependency bump (executing 1.0), version and changelog only - no runtime behavior change |
| `25adb713520ea69ef108ec70ea086bf9d704696d` | 2022-07-25 | - | Fix CI docs building for 0.9.0 (#85) | CI docs build configuration only - no runtime behavior change |
| `219a18dc30d438152135be557eddd4db6a14f2c2` | 2022-07-25 | `varname/utils.py` | 0.9.0 (#84) | `tests/property/test_invariants.py::test_argname_attribute_item_operator_reconstruction` |
| `8ec7a869364a1016a482c6143752afeba3a7f8d4` | 2022-03-17 | `varname/utils.py` | 0.8.3 (#74) | typing/lint/style, dependency upgrade and version/docs updates only - no runtime behavior change |
| `47f2852c11a04c13c05b6bdf5dd97ffdce2146d3` | 2022-03-06 | `varname/ignore.py` | 0.8.2 (#72) | Python-version-specific deprecation/import cleanup (distutils.sysconfig -> sysconfig) - no runtime invariant change |
| `2ebc654af72b4e6c338c83ba58237e5c523bfa83` | 2022-02-23 | `varname/core.py` | update and correct documentation of nameof (#70) | documentation/docstring only - no runtime behavior change |
| `d5eade2698284cf27ae0659b0bab1fcdee833b78` | 2021-10-13 | - | Create LICENSE (#67) | LICENSE file only - no runtime behavior change |
| `b9bdf2237da63bb2fef7371a854197d4d19e8b00` | 2021-08-30 | `varname/utils.py` | 0.8.1 (#65) | `tests/property/test_invariants.py::test_rich_exc_message_fallback_no_source` |
| `b64cf23e6ff550cc325640ebf1a67f775a46c65d` | 2021-08-24 | - | Add requirements.txt back (GH lost used-by tracking without it) (#64) | requirements/packaging metadata only - no runtime behavior change |
| `059f7f748b3dd5eb6d08d7ecca92d026ba4b11d6` | 2021-08-13 | `varname/core.py` | 0.8.0 (#63) | `tests/property/test_invariants.py::test_multiple_target_assignment_rightmost` |
| `67ee70ff477109324beebfea21663a156160760b` | 2021-08-10 | `varname/__init__.py` | Update versionand change log for 0.7.3 (#62) | version and changelog bump only - no runtime behavior change |
| `4733a576887d10bbc2ae65728762c7b06d799214` | 2021-08-10 | `varname/core.py` | 0.7.3 (#61) | `tests/property/test_invariants.py::test_exception_warning_hierarchy_rich_message` |
| `d3182fd1deefc89c079100de986fdf5034616c5e` | 2021-08-10 | `varname/core.py` | 0.7.2 (#59) | `tests/property/test_invariants.py::test_strict_mode_direct_assignment` |
| `867e4aeec892915c496a31a19cfd933a6d67fc8a` | 2021-07-07 | `varname/utils.py` | Add `ignore` argument to `argname2()` (#55) | `tests/property/test_invariants.py::test_argname_kwargs_unpacking` |
| `a39f4c9cbe3cbaf8b4988f62bf0a8da9f4b77b1c` | 2021-07-06 | `varname/core.py` | 0.7.0 (#54) | `tests/property/test_invariants.py::test_argname_dispatch_resolution` |
| `81a137328233a8a546ad4be54f3b25347b20e5a4` | 2021-06-21 | `varname/helpers.py` | 0.6.5 (#52) | `tests/property/test_invariants.py::test_debug_name_value_rendering` |
| `218cbf0e3fbec5c001994598ff313440a880411f` | 2021-04-28 | `varname/utils.py` | 0.6.4 (#50) | `tests/property/test_invariants.py::test_improper_use_error_classification` |
| `c31b9b5adf9ac80bc3ffdcfde3ca678be727c4bf` | 2021-03-01 | `varname/ignore.py` | Allow pathlib.Path object to be used in ignore items (#48) | `tests/property/test_invariants.py::test_ignore_pathlib_equivalence` |
| `a149ab3c336bfe0595ca04815134d395e17f2c28` | 2021-03-01 | `varname/ignore.py` | 0.6.3 (#47) | `tests/property/test_invariants.py::test_ignore_stdlib_site_packages_separation` |
| `e63db96accee4b661d9d0fb2c2779efa5d3d91c0` | 2021-02-02 | `varname/core.py` | Using argname to reimplement nameof (#44) | `tests/property/test_invariants.py::test_argname_star_selection_and_expansion` |
| `bfad7f6dfc2f28241b95c3021574c2af8a498f35` | 2021-01-29 | `varname/core.py` | Add todos for argname (#43) | comments/TODO notes only - no runtime behavior change |
| `28f86246d4ad675682f35da6c844e3e9bd93aa48` | 2021-01-28 | `varname/core.py` | Add argname to retrieve argument names/sources passed to a function (#42) | `tests/property/test_invariants.py::test_argname_positional_sources` |
| `de05e95300ab6a6eb8f3cec9e69473c2a9f03281` | 2021-01-25 | `varname/ignore.py` | 0.6.0 (#39) | `tests/property/test_invariants.py::test_ignore_qualname_regex_function` |
| `a9c86fcbe97c78c1f86d77a6980ea62529029cd4` | 2021-01-21 | - | Update README.md (#41) | README only - no runtime behavior change |
| `2e720feaf1fa32746d54445935227c1bc55b4f5e` | 2020-12-23 | `varname.py` | Pump to 0.5.6 (#38) | `tests/property/test_invariants.py::test_register_decorator_naming_cleanup` |
| `bd6b2d5e5f394afdfc6fef36b7ce1180c43b6a09` | 2020-12-23 | `varname.py` | Allow varname to play with type annotation context (#32) | `tests/property/test_invariants.py::test_annotated_assignment_target` |
| `e00c0716adc4f0b188218a7533ff499537f3ea26` | 2020-12-11 | `varname.py` | Deprecate inject and introduce register to register classes (#30) | `tests/property/test_invariants.py::test_register_decorator_naming_cleanup` |
| `09498d86a440e6b49af3016e9d6b290110fab524` | 2020-11-26 | `varname.py` | Allow `varname.varname` to receive multiple variables on the left-hand side (#29) | `tests/property/test_invariants.py::test_varname_multi_vars_target_shapes` |
| `1e8f051bd564c77c61924c3cabd504d2ebcabb36` | 2020-11-06 | `varname.py` | Add a debug function to print variable name and value together. (#27) | `tests/property/test_invariants.py::test_debug_name_value_rendering` |
| `c2564ae42b5b000c4fca52c93a3c5d7da5663277` | 2020-11-03 | `varname.py` | pump to 0.5.2 (#26) | version bump, changelog and docs workflow metadata only - no runtime behavior change |
| `8af95584dfffc21a58ddad724f2d8f0ff98e77bc` | 2020-11-03 | - | Update docs workflow to run only on master. (#25) | CI docs workflow configuration only - no runtime behavior change |
| `a54d3b759d2e32e955f300f724fd8e09917e19cf` | 2020-11-02 | `varname.py` | Move source check in _bytecode_nameof to nameof. #24 | `tests/property/test_invariants.py::test_bytecode_nameof_fallback` |
| `56e2007d38c25c03a552273bbda19622bdd387cd` | 2020-08-25 | `varname.py` | Fix linting | lint/style fix only (exception chaining syntax in removed helper) - no surviving runtime behavior change |
| `a886277be83f30691ab53b55d6beddefcd9ccf1f` | 2020-08-13 | `varname.py` | Pump to 0.3.0 (#21) | version bump, docs, typing annotations and internal function reordering only - no runtime behavior change |
| `529a90b6e8bc090117ba617424abb9e1a2d0c002` | 2020-08-11 | `varname.py` | Support attributes in varname and nameof (#14) | `tests/property/test_invariants.py::test_nameof_attribute_names` |
| `1319c549f75b599d78108572cdb54a1d6e054f3c` | 2020-08-11 | `varname.py` | Allow using will() outside properties/methods (#20) | `tests/property/test_invariants.py::test_will_attribute_name_contexts` |
| `69761249476523251e1812158bb162f50e7d0a54` | 2020-08-10 | - | Fix dimension of icon for executing in README | README only - no runtime behavior change |
| `0542d7e9bcd935a4209b285c7feab79ffe45124e` | 2020-08-10 | - | Close #19 | README only - no runtime behavior change |
| `7793f9ca4b22535a4791481cb01e471f9eba0249` | 2020-08-10 | `varname.py` | Fix #18 and add examples for other APIs. | docstrings/examples only - no runtime behavior change |
| `1e442e258175faf6520a4945c85a493158c547a9` | 2020-08-10 | `varname.py` | Fix #17; Fix #18 | `tests/property/test_invariants.py::test_will_attribute_name_contexts` |
| `c58d3d8e4ce8658cb19c764e7b1ace880bb6c8da` | 2020-08-10 | `varname.py` | Drop support for pytest, don't try to find node when executing fails (#15) | `tests/property/test_invariants.py::test_bytecode_nameof_fallback` |
| `0a7370e04528c72010d011781339272d25e05324` | 2020-08-03 | `varname.py` | Use github actions (#13) | CI workflow switch and lint-only variable rename - no runtime behavior change |
| `aff7a917209120bca857efec4ce7f8b7345ae3ec` | 2020-08-03 | `varname.py` | Alternative way of testing bytecode nameof (#10) | `tests/property/test_invariants.py::test_bytecode_nameof_fallback` |
| `165c54aaec0c98ea14b7b74216d11819d636ee95` | 2020-08-03 | `varname.py` | Use sys._getframe instead of inspect.stack for efficiency (#9) | performance-only refactor (inspect.stack -> sys._getframe) with no intended observable behavior change |
| `41f25414a71ae69879cc12ae0586da63b8636ae3` | 2020-07-17 | `varname.py` | Fix #5 and fit nameof in more cases | `tests/property/test_invariants.py::test_nameof_names_and_sources` |
| `b9a04b2e203322dfce450b665211184161ed88d5` | 2020-06-29 | - | Fix typo in README | README typo fix only - no runtime behavior change |
| `a39c5d49d09d90a23d3065a577b9936aa28d9411` | 2020-06-26 | - | Fix typos in README. | README typo fixes only - no runtime behavior change |
| `c6df53e08e8de6cb4331b32aee271be2b0beb74a` | 2020-06-05 | `varname.py` | Fix will from a property call | `tests/property/test_invariants.py::test_will_attribute_name_contexts` |
| `60be9db298730fc4de8fb8facd20de88f44fbcc2` | 2020-04-21 | - | Add python3.8 in .travis.yml (#4) | Travis CI configuration only - no runtime behavior change |

## New bugs discovered

See `tests/property/NEW_BUGS.md`: while covering the `ignore` spec forms this suite uncovered a stale `inspect.modulesbyfile` cache issue in `varname.utils.cached_getmodule` that makes `ignore=[module]` fail for dynamically loaded modules (minimal reproducer in that file). The test isolates each spec form in a fresh subprocess so it stays deterministic.

## Pre-fix verification (parent run)

Each test's `pre_fix_commit` was checked out in a temporary git worktree, `tests/property/` was copied there, and the test was run with the repository venv (`PYTHONPATH=<worktree>`). "failed" = an assertion failed on pre-fix code; "errored" = collection/import error because a symbol or API used by the test did not exist yet at the pre-fix commit. Raw results: `tests/property/verification.json`.

| test nodeid | pre-fix commit | result at pre-fix | observed |
|---|---|---|---|
| `tests/property/test_invariants.py::test_varname_multi_vars_target_shapes` | `6a1e8bd16a0ff498959d288d2059d394fc704800` | failed (assertion) at pre-fix | raise ValueError( |
| `tests/property/test_invariants.py::test_varname_starred_target_names` | `362a8a9ee06ae477b223752229c3cff003b30ce1` | failed (assertion) at pre-fix | E   Failing test case: test_varname_starred_target_names( |
| `tests/property/test_invariants.py::test_varname_attribute_and_basic_subscript_naming` | `be560cc2947413790c9a85302254de6cf239433c` | failed (assertion) at pre-fix | 1 failed in 4.57s |
| `tests/property/test_invariants.py::test_annotated_assignment_target` | `e00c0716adc4f0b188218a7533ff499537f3ea26` | failed (assertion) at pre-fix | raise VarnameRetrievingError( |
| `tests/property/test_invariants.py::test_varname_walrus_assignment` | `dd1146ecc6235e053ff3587bb321abd75e2754a7` | failed (assertion) at pre-fix | E   Failing test case: test_varname_walrus_assignment( |
| `tests/property/test_invariants.py::test_strict_mode_direct_assignment` | `867e4aeec892915c496a31a19cfd933a6d67fc8a` | errored at pre-fix |  |
| `tests/property/test_invariants.py::test_multiple_target_assignment_rightmost` | `67ee70ff477109324beebfea21663a156160760b` | errored at pre-fix |  |
| `tests/property/test_invariants.py::test_varname_subscript_dynamic_expression_naming` | `577c803af1d919bf20ae2a4da170d8536b795c84` | failed (assertion) at pre-fix | E     - ast.Subscript with slice of the above nodes (e.g. x[y]) |
| `tests/property/test_invariants.py::test_varname_subscript_slice_and_nested_naming` | `578a9fe6ee0a8423f5fc22c7e461b894fb69595a` | failed (assertion) at pre-fix | 1 failed in 32.07s |
| `tests/property/test_invariants.py::test_nameof_attribute_names` | `1319c549f75b599d78108572cdb54a1d6e054f3c` | failed (assertion) at pre-fix | E   varname.VarnameRetrievingError: Only variables should be passed to nameof. |
| `tests/property/test_invariants.py::test_nameof_names_and_sources` | `86236b62f12dc5b7840009dd32c50fb550d491de` | failed (assertion) at pre-fix | E   Failing test case: test_nameof_names_and_sources( |
| `tests/property/test_invariants.py::test_bytecode_nameof_fallback` | `6a9d9d95d84505d8078616c75d2ddd4439f726d9` | failed (assertion) at pre-fix | E   Failing test case: test_bytecode_nameof_fallback( |
| `tests/property/test_invariants.py::test_argname_positional_sources` | `de05e95300ab6a6eb8f3cec9e69473c2a9f03281` | errored at pre-fix |  |
| `tests/property/test_invariants.py::test_argname_star_selection_and_expansion` | `578a9fe6ee0a8423f5fc22c7e461b894fb69595a` | failed (assertion) at pre-fix | E   Failing test case: test_argname_star_selection_and_expansion( |
| `tests/property/test_invariants.py::test_argname_kwargs_unpacking` | `a39f4c9cbe3cbaf8b4988f62bf0a8da9f4b77b1c` | errored at pre-fix |  |
| `tests/property/test_invariants.py::test_argname_ignore_wrapper` | `a39f4c9cbe3cbaf8b4988f62bf0a8da9f4b77b1c` | errored at pre-fix |  |
| `tests/property/test_invariants.py::test_argname_dispatch_resolution` | `54075dbb1617702d63edecd92bb5417debed7890` | errored at pre-fix |  |
| `tests/property/test_invariants.py::test_argname_attribute_item_operator_reconstruction` | `8ec7a869364a1016a482c6143752afeba3a7f8d4` | failed (assertion) at pre-fix | E   Failing test case: test_argname_attribute_item_operator_reconstruction( |
| `tests/property/test_invariants.py::test_ignore_qualname_regex_function[module]` | `a9c86fcbe97c78c1f86d77a6980ea62529029cd4` | PASSED at pre-fix (not demonstrated) | passed at the parent of de05e953: the module and (module, qualname) ignore forms already worked in that version; the 0.6.0 release commit added the function and |
| `tests/property/test_invariants.py::test_ignore_qualname_regex_function[function]` | `a9c86fcbe97c78c1f86d77a6980ea62529029cd4` | failed (assertion) at pre-fix | E   assert 1 == 0 |
| `tests/property/test_invariants.py::test_ignore_qualname_regex_function[module-qualname]` | `a9c86fcbe97c78c1f86d77a6980ea62529029cd4` | PASSED at pre-fix (not demonstrated) | passed at the parent of de05e953: the module and (module, qualname) ignore forms already worked in that version; the 0.6.0 release commit added the function and |
| `tests/property/test_invariants.py::test_ignore_qualname_regex_function[module-wildcard-qualname]` | `a9c86fcbe97c78c1f86d77a6980ea62529029cd4` | failed (assertion) at pre-fix | E   assert 1 == 0 |
| `tests/property/test_invariants.py::test_ignore_pathlib_equivalence` | `a149ab3c336bfe0595ca04815134d395e17f2c28` | errored at pre-fix |  |
| `tests/property/test_invariants.py::test_ignore_stdlib_site_packages_separation` | `e63db96accee4b661d9d0fb2c2779efa5d3d91c0` | errored at pre-fix |  |
| `tests/property/test_invariants.py::test_rich_exc_message_fallback_no_source` | `017c1f24952281aada86705d4c419e4677c58a29` | errored at pre-fix |  |
| `tests/property/test_invariants.py::test_exception_warning_hierarchy_rich_message` | `d3182fd1deefc89c079100de986fdf5034616c5e` | errored at pre-fix |  |
| `tests/property/test_invariants.py::test_improper_use_error_classification` | `c31b9b5adf9ac80bc3ffdcfde3ca678be727c4bf` | errored at pre-fix |  |
| `tests/property/test_invariants.py::test_frame_index_out_of_range_errors` | `578a9fe6ee0a8423f5fc22c7e461b894fb69595a` | failed (assertion) at pre-fix | E   AttributeError: 'NoneType' object has no attribute 'f_lineno' |
| `tests/property/test_invariants.py::test_exec_code_visible_source` | `84320c6b7e06d57b170932e999531ca72116ca6d` | failed (assertion) at pre-fix | E   Failing test case: test_exec_code_visible_source( |
| `tests/property/test_invariants.py::test_jsobj_vars_only_and_frame_wrapping` | `14b5c41960d1dd3f01d1e722e601c7b852b7c30f` | failed (assertion) at pre-fix | E       tmp_path=PosixPath('/tmp/pytest-of-pwwang/pytest-852/test_jsobj_vars_only_and_frame0'), |
| `tests/property/test_invariants.py::test_debug_name_value_rendering` | `692803386a57e5f75da7570a47f2714846572214` | failed (assertion) at pre-fix | raise ValueError( |
| `tests/property/test_invariants.py::test_register_decorator_naming_cleanup` | `a9c86fcbe97c78c1f86d77a6980ea62529029cd4` | failed (assertion) at pre-fix | raise ValueError( |
| `tests/property/test_invariants.py::test_will_attribute_name_contexts` | `e406494594fcc740a747b553a5d16d9eb4233b6b` | failed (assertion) at pre-fix | AssertionError: assert None == 'D' |

Summary: 33 mapped tests; PASSED: 2, errored: 11, failed (assertion): 20.
