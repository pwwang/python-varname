# Property tests for python-varname

These property tests express general invariants restored by historical bug
fixes in `python-varname`: assignment target naming, subscript rendering,
`nameof`/`argname`, ignore rules, helpers, and error/warning classification.

Run from the repository/worktree root:

    /home/pwwang/github/python-varname/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q

Properties use Hypothesis `@settings(max_examples=50, deadline=None,
database=None)` (a few module/file-heavy properties reduce `max_examples` to
25-40) and suppress only the `function_scoped_fixture` health check for
`tmp_path`. Tests are offline, deterministic, write only under `tmp_path`, and
do not modify package sources.
