# Data With a Time Order

**Open when** the task computes something from data over time: a forecast, a backtest, a statistic per period, training data.

- No look-ahead: a value may use only what was known at its own time. Say which field is that time.
- State the exact order of events and what happens at equal times.
- Say which input leads to which output, and test it: a later record must not change an earlier result.
