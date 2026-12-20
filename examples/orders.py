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
