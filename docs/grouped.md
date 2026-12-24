# Group intents by skill
<!-- agent-hint
covers: DomainIntentEngine, HierarchicalIntentEngine and the two plugins that use them
source: linha_fina/domain_engine.py, linha_fina/hierarchical_engine.py, linha_fina/opm.py, linha_fina/hierarchical_opm.py, test/test_hierarchical_pipeline.py
generated: no
verify: python3 docs/check_examples.py
see: pipeline.md, engine.md
-->

This page describes the two engines that keep one `IntentEngine` for each domain.
In the plugins, a domain is a skill.

The classifier of an intent gets negative samples only from the other intents of its domain.

| Engine | Plugin id | Selection |
|---|---|---|
| `DomainIntentEngine` | `ovos-linha-fina-domain-pipeline-plugin` | Each domain engine scores the utterance, and the best confidence wins. |
| `HierarchicalIntentEngine` | `ovos-linha-fina-hierarchical-pipeline-plugin` | A router engine picks one domain, and only that domain engine scores the utterance. |

## Minimum number of intents

- Each domain needs two intents or more. A domain that never had a second intent gives no match. If the `domain` argument of `DomainIntentEngine` names such a domain, the call raises `AttributeError`.
- Without the `domain` argument, the hierarchical engine also needs two domains or more, because its router is an `IntentEngine`. If the engine never had a second domain, `calc_intent` gives no match and `calc_domain` raises `AttributeError`.

## Example

```python
from linha_fina import HierarchicalIntentEngine

engine = HierarchicalIntentEngine()
engine.register_domain_intent("media", "play",
                              ["play music", "put on a song", "play africa",
                               "i want to hear something"])
engine.register_domain_intent("media", "stop",
                              ["stop", "stop the music", "halt playback",
                               "silence please"])
engine.register_domain_intent("media", "next",
                              ["next track", "skip song", "next please",
                               "skip this one"])
engine.register_domain_intent("home", "lights_on",
                              ["turn on the lights", "lights on",
                               "switch on the lamp", "illuminate the room"])
engine.register_domain_intent("home", "lights_off",
                              ["turn off the lights", "lights off",
                               "switch off the lamp", "darken the room"])
engine.register_domain_intent("home", "thermostat",
                              ["set temperature to twenty", "make it warmer",
                               "make it cooler", "thermostat to high"])

print(engine.calc_domain("turn on the lights").name)  # home
print(engine.calc_intent("play music").name)          # play
print(engine.calc_intent("lights on").name)           # lights_on
```

## Router threshold

`domain_threshold` is the lowest router confidence that the hierarchical engine accepts.
Below it, `calc_intent` returns a result with the name `None`.
The default `0.0` accepts each confidence.
In `mycroft.conf`:

```json
{
  "intents": {
    "ovos-linha-fina-hierarchical-pipeline-plugin": {
      "domain_threshold": 0.0
    }
  }
}
```

## Methods of both engines

| Method | Effect |
|---|---|
| `register_domain_intent(domain_name, intent_name, samples, entity_samples=None)` | Adds an intent to a domain. |
| `register_domain_entity(domain_name, entity_name, samples, intent_name=None)` | Adds keyword values in a domain. |
| `remove_domain_intent(domain_name, intent_name)` | Removes one intent. |
| `remove_domain(domain_name)` | Removes a domain. |
| `train()` | Calls `train()` of each engine. |
| `calc_intent(query, domain=None)` | Returns one `IntentMatch`. |
| `predict(query, domain=None, top_n=3)` | Returns a list of `IntentMatch`. |

A `domain` argument limits the search to that domain.
In the hierarchical engine, it also skips the router and the threshold.

## Methods of the hierarchical engine only

| Method | Effect |
|---|---|
| `calc_domain(query)` | Returns the router result, with the domain as the name. |
| `remove_domain_entity(domain_name, entity_name, intent_name=None)` | Removes keyword values. |

---
[← What it matches](matching.md) · [Home](index.md) · [Python API →](engine.md)
