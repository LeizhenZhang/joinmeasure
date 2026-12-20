# Troubleshooting

## Float or missing measures are rejected

Use explicit integer minor units for additive measures. Missing values, booleans and numeric strings are rejected by the first-release contract.

## Net change is zero but preservation fails

Read duplicated_abs and dropped_abs together. Their effects can cancel in the net total.

## Null key behavior needs control

Choose null_keys="match" for pandas-style null matching or null_keys="error" to reject missing keys.

For a reproducible issue, include the installed version, relevant options, expected behavior and a small synthetic input.
