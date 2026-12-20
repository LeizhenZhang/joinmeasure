# joinmeasure

<picture>
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/LeizhenZhang/joinmeasure/main/docs/assets/banner-mobile.svg">
  <img src="https://raw.githubusercontent.com/LeizhenZhang/joinmeasure/main/docs/assets/banner.svg" alt="joinmeasure: See what a join will duplicate or lose.">
</picture>

[![Documentation Status](https://github.com/LeizhenZhang/joinmeasure/actions/workflows/docs.yml/badge.svg)](https://leizhenzhang.github.io/joinmeasure/) [![Tests](https://github.com/LeizhenZhang/joinmeasure/actions/workflows/test.yml/badge.svg)](https://github.com/LeizhenZhang/joinmeasure/actions/workflows/test.yml) [![PyPI version](https://img.shields.io/pypi/v/joinmeasure?color=0369a1)](https://pypi.org/project/joinmeasure/) [![Python requirement](https://img.shields.io/badge/Python-%3E%3D3.10-3776AB?logo=python&logoColor=white)](https://github.com/LeizhenZhang/joinmeasure/blob/main/pyproject.toml) [![License](https://img.shields.io/github/license/LeizhenZhang/joinmeasure)](https://github.com/LeizhenZhang/joinmeasure/blob/main/LICENSE)

[![Release History](https://img.shields.io/badge/%E2%9C%8D%EF%B8%8F_Release_History%21--None.svg?style=social&logo=github)](https://github.com/LeizhenZhang/joinmeasure/releases) [![GitHub stars](https://img.shields.io/github/stars/LeizhenZhang/joinmeasure?style=social)](https://github.com/LeizhenZhang/joinmeasure/stargazers)

[Documentation](https://leizhenzhang.github.io/joinmeasure/) · [Quick start](#quick-start) · [User guide](https://leizhenzhang.github.io/joinmeasure/guide/) · [API reference](https://leizhenzhang.github.io/joinmeasure/reference/) · [Examples](https://leizhenzhang.github.io/joinmeasure/examples/) · [Release history](https://github.com/LeizhenZhang/joinmeasure/releases)

Quantify per-key duplication and loss before a pandas equality join.

## What it does

- Audit additive measures before a pandas join.
- Keep duplication and omission visible separately.
- Predict expanded row counts without materializing them.

## Install

```sh
python -m pip install joinmeasure==0.1.0
```

Python >=3.10 is declared by the package metadata. See [validation](https://leizhenzhang.github.io/joinmeasure/validation/) for the interpreters and integrations actually tested.

## Quick start

```python
import json

import pandas as pd

from joinmeasure import audit_join

orders = pd.DataFrame({"order_id": ["A", "B"], "amount": [100, 20]})
tags = pd.DataFrame({"order_id": ["A", "A"], "tag": ["VIP", "Premium"]})
report = audit_join(orders, tags, on="order_id", how="inner", measures=["amount"])
print(report)
assert report.input_rows == report.expected_rows == 2
assert report.extra_rows == report.dropped_rows == 1
assert report.measures["amount"].before == 120
assert report.measures["amount"].after == 200
assert report.measures["amount"].net_delta == 80
assert report.measures["amount"].duplicated_abs == 100
assert report.measures["amount"].dropped_abs == 20
assert json.loads(report.to_json())["expected_rows"] == 2
assert len(report.to_dataframe()) == 2
```

An executable version is available in `examples/orders.py`.

## How it works

<picture>
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/LeizhenZhang/joinmeasure/main/docs/assets/workflow-mobile.svg">
  <img src="https://raw.githubusercontent.com/LeizhenZhang/joinmeasure/main/docs/assets/workflow.svg" alt="joinmeasure workflow">
</picture>

## Documentation

| Start here | What you will find |
|---|---|
| [Getting started](https://leizhenzhang.github.io/joinmeasure/getting-started/) | Installation, first run and environment requirements |
| [User guide](https://leizhenzhang.github.io/joinmeasure/guide/) | Project-specific behavior, options and supported inputs |
| [API and CLI reference](https://leizhenzhang.github.io/joinmeasure/reference/) | Source-derived interfaces and command entry points |
| [Examples](https://leizhenzhang.github.io/joinmeasure/examples/) | Runnable examples and configuration recipes |
| [Validation and limits](https://leizhenzhang.github.io/joinmeasure/validation/) | Actual checks and compatibility boundaries |
| [Troubleshooting](https://leizhenzhang.github.io/joinmeasure/troubleshooting/) | Common failure states and what to inspect |
| [Release history](https://github.com/LeizhenZhang/joinmeasure/blob/main/CHANGELOG.md) | Published version history and unreleased changes |

## Release status

Current PyPI release: **0.1.0**. Install from PyPI with the command above.

Documentation follows the current `main` branch. Version-tagged source is available from [GitHub Releases](https://github.com/LeizhenZhang/joinmeasure/releases).

## Contributing

See [CONTRIBUTING.md](https://github.com/LeizhenZhang/joinmeasure/blob/main/CONTRIBUTING.md) for local checks, documentation builds and issue guidance.

## License

[MIT License](https://github.com/LeizhenZhang/joinmeasure/blob/main/LICENSE). Copyright (c) 2026 Leizhen Zhang.
