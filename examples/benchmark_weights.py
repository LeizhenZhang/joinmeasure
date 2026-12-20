import pandas as pd

from joinmeasure import audit_join

predictions = pd.DataFrame({"task_id": ["first", "second"], "weight": [1, 1]})
labels = pd.DataFrame({"task_id": ["first", "first"]})
report = audit_join(predictions, labels, on="task_id", measures=["weight"])
assert report.measures["weight"].before == report.measures["weight"].after == 2
assert not report.preserved
print(report)
