# Examples

## `benchmark_weights.py`

[Source](https://github.com/LeizhenZhang/joinmeasure/blob/main/examples/benchmark_weights.py)

```sh
python examples/benchmark_weights.py
```

```python
import pandas as pd

from joinmeasure import audit_join

predictions = pd.DataFrame({"task_id": ["first", "second"], "weight": [1, 1]})
labels = pd.DataFrame({"task_id": ["first", "first"]})
report = audit_join(predictions, labels, on="task_id", measures=["weight"])
assert report.measures["weight"].before == report.measures["weight"].after == 2
assert not report.preserved
print(report)
```

## `orders.py`

[Source](https://github.com/LeizhenZhang/joinmeasure/blob/main/examples/orders.py)

```sh
python examples/orders.py
```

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
