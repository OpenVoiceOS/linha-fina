# Python API
<!-- agent-hint
covers: IntentEngine methods, IntentMatch, training, errors
source: linha_fina/__init__.py, linha_fina/engine.py, linha_fina/dynamic.py
generated: no
verify: python3 docs/check_examples.py
see: matching.md, grouped.md
-->

This page lists the public methods of `IntentEngine`.

```python
from linha_fina import IntentEngine

engine = IntentEngine()
engine.register_intent("play", ["play {song}", "put on {song}"],
                       entity_samples={"song": ["africa", "hey jude"]})
engine.register_intent("stop", ["stop", "shut up", "pause"])
engine.register_entity("song", ["wonderwall"], intent_name="play")
engine.train()

for match in engine.predict("put on africa", top_n=2):
    print(match.name, match.conf, match.slots)
```

## Methods

| Method | Effect |
|---|---|
| `IntentEngine(instant_train=False)` | Makes an engine. With `True`, each `register_intent` also trains. |
| `register_intent(name, samples, entity_samples=None)` | Adds samples to an intent. |
| `remove_intent(name)` | Removes the intent, its templates and its keyword values. |
| `register_entity(name, samples, intent_name=None)` | Adds keyword values for a slot. |
| `remove_entity(name, intent_name=None)` | Removes the keyword values of a slot. |
| `train()` | Collects the negative samples. |
| `calc_intent(query)` | Returns the best `IntentMatch`. |
| `predict(query, top_n=3)` | Returns the `top_n` best matches, best first. |

`register_entity` without `intent_name` reaches only the intents that already have keyword values.
It adds no training samples.

`remove_intent` does not remove the samples of that intent from the negative samples of the other classifiers.

## IntentMatch

| Field | Type | Content |
|---|---|---|
| `name` | `str` | The intent name. |
| `slots` | `dict[str, str]` | The slot names and their text. |
| `conf` | `float` | The confidence. |

`calc_intent` has no minimum confidence.
Set your own limit on `conf`.

## Training

With `instant_train=False`, each classifier trains at its first prediction.
`train()` only collects the negative samples.

## Errors

| State of the engine | `calc_intent` |
|---|---|
| No intent | raises `IndexError` |
| One intent that never had a second intent beside it | raises `AttributeError` |

The engine writes `Not enough intents registered` to the log when `train()` finds fewer than two intents.

---
[← Group intents by skill](grouped.md) · [Home](index.md) · [Troubleshooting →](troubleshooting.md)
