# India-market reinforcement-learning research

This package is an isolated research extension under `india_ml4t/`. It does
not modify upstream ML4T chapters, the existing India security-master work, or
the separate AI_STOCK_ANALYZER project.

## First implementation slice

The initial component is a configurable NSE cash-equity order-cost model.
It is deliberately independent of TensorTrade so that the cost assumptions
can be unit-tested before an RL environment or training framework is connected.

The cost schedule requires explicit decimal rates and a dated source supplied
by the experiment. It does not silently assume brokerage, STT, stamp duty,
exchange charges, SEBI charges, GST, or DP charges. It returns a component
breakdown and net cash flow for each buy or sell order.

## Research boundaries

- Initial scope: NSE cash-equity long-only experiments.
- No live broker connection, order placement, or capital deployment.
- No derivatives, short selling, market impact, partial fills, or intraday
  product-specific settlement rules in this first slice.
- No current statutory or broker rates are hard-coded.
- No training result is accepted without chronological train/validation/test
  separation and a buy-and-hold baseline.
- TensorTrade remains an optional integration target. Its dependency and
  Python-version compatibility must be validated in a dedicated environment
  before it is installed or made a project dependency.

## Next slices

1. Add unit-tested portfolio accounting and position limits.
2. Define the Gymnasium-compatible market environment contract.
3. Add a TensorTrade adapter only after confirming supported versions and
   execution semantics.
4. Add chronological walk-forward experiments and baselines.
5. Record gross and net results, turnover, drawdown, trade count, and all
   transaction-cost assumptions.

## Python compatibility note

The ML4T repository currently requires Python `>=3.14,<3.15`. TensorTrade's
published compatibility material contains conflicting guidance: its current
README describes Python 3.12+, while its compatibility matrix lists Python
3.11/3.12 and says Python 3.14 is unsupported for the TensorFlow stack.
Therefore this foundation does not add TensorTrade or TensorFlow to the
repository's core dependencies. A separate environment decision is required
before framework integration.
