# Jagadish-ai-sre-causal-hypothesis-search-lab

By Aventure Cloud

## Causal Hypothesis Search: Parallel Hypotheses and Evidence Elimination

A fictional NorthHarvest checkout-latency incident whose real cause sits four hops away: a pricing configuration change. Five root-cause hypotheses are scored in parallel against topology distance, change timing, and behaviour evidence. Strong contradicting evidence eliminates a hypothesis; supporting evidence ranks the survivors. The far cause wins on evidence, not on closeness to the symptom.

All data is fictional and offline. Standard library only; no keys, no live services, nothing is contacted or changed.

## Run it

```bash
python3 scripts/demo.py
python3 scripts/eval_gate.py
uv run --with pytest python -m pytest -q
```

## Layout

- `causal_hypothesis_search/core.py` — hypotheses, evidence, scoring, search, gate
- `tests/test_core.py` — the test suite
- `scripts/demo.py` — runnable demonstration
- `scripts/eval_gate.py` — evaluation gate (prints PASS only when every check holds)

## Honest limits

A deterministic teaching simulation over hand-supplied evidence. Real causal search must discover hypotheses and evidence from live telemetry at scale, handle missing and noisy signals, and prove accuracy on held-out incidents. The weights here are teaching choices, not measured probabilities, and a high score is a ranked diagnosis to verify, not proof of root cause.
