# Validation and limits

## Maintainer acceptance

Python 3.12 was used for this local release. The full suite passed 28 tests on pandas 3.1.2 and pandas 2.3.3. This includes 1,000 real merge comparisons and the nonmaterializing 2,500,000,000-row prediction.

Ruff checks passed. Wheel and source metadata passed twine checks. The wheel was installed into a clean environment outside this repository, both examples passed, and the imported module path was confirmed inside that environment. Exact installation outputs are retained locally in tmp/wheel-acceptance.json and tmp/pandas2-acceptance.json.

The large-input audit measurement is in tmp/large-prediction.json. Its traced memory value measures Python allocations during the audit after constructing the input DataFrames. It excludes input storage and native allocations.

Other Python interpreters, composite keys, noninteger measures and non-pandas backends were not exercised.

Licensed under MIT. These checks were run locally before GitHub publication. PyPI upload remains pending.


## Public validation

[Open the test workflow](https://github.com/LeizhenZhang/joinmeasure/actions/workflows/test.yml) and [its source](https://github.com/LeizhenZhang/joinmeasure/blob/main/.github/workflows/test.yml). The workflow status is independent from publishing and documentation deployment.

The full [user guide](guide.md) defines supported inputs and first-release limitations. A successful synthetic test or documentation build does not establish every third-party integration.
