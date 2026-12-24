# What it matches
<!-- agent-hint
covers: matches that tests assert, classifier features, negative samples, slot templates, keyword values, confidence
source: linha_fina/engine.py, linha_fina/dynamic.py, linha_fina/templates.py, linha_fina/keywords.py, test/test_engine.py, test/test_pipeline.py
generated: no
verify: python3 docs/check_examples.py
see: engine.md, troubleshooting.md
-->

This page shows utterances with their matches, and how the engine makes a match.

## Matches that the tests assert

| Utterance | Intent | Slots | Test file |
|---|---|---|---|
| `hello there` | `greet` | none | `test/test_engine.py` |
| `goodbye` | `bye` | none | `test/test_engine.py` |
| `thank you` | `thanks` | none | `test/test_engine.py` |
| `play africa` | `play` | `song` = `africa` | `test/test_engine.py` |
| `set the brightness to twenty five` | `demo:set_brightness` | `b` = `twenty five` | `test/test_match_data_is_a_dict.py` |
| `set an alarm in 5 minutes` | `demo:alarm_offset` | `offset` = `5` | `test/test_pipeline.py` |

The samples of each intent are in the test file.

## Classifier

Each intent has its own scikit-learn `MLPClassifier` with `random_state=42`.
It gives the probability that an utterance belongs to the intent.

- The features are the words of the samples of that intent. Each feature says if the word is in the utterance.
- The engine ignores a word of one or two characters.
- The classifier puts the utterance in lower case, but not the sample words. A sample word with a capital letter never matches.
- The order of the words has no effect.

The negative samples are the samples of the other intents.
A classifier keeps at most three negative samples for each positive sample.
It keeps those with the lowest `token_set_ratio` against its first positive sample.

The engine shuffles the training data with an unseeded random generator.
A confidence value can differ between two runs.

## Slot templates

A sample with `{name}` is a slot template.
[simplematch](https://github.com/tfeldmann/simplematch) fits each template to the utterance and captures the slot text.
The templates use the utterance as it is.
The words outside the slots must have the same upper and lower case as the words in the utterance.
When more than one template fits, `rapidfuzz.fuzz.token_set_ratio` picks the best one.

The engine does not expand `(a|b)` or `[a]`.
Register one sample for each variant.

`linha_fina.templates.expand_slots(template, slots)` expands those forms and fills the slots, before you register.

## Keyword values

`register_intent` accepts `entity_samples`, a list of values for each slot.
The engine uses them in two ways:

- It adds a copy of each template with the slot filled, as a training sample.
- It searches each value of three characters or more in the utterance, as a whole word.
  A value with a capital letter never matches.

The values give the slots when no template fits.
When a template fits, its captures replace the keyword values.

## Confidence

The confidence is the classifier probability, changed by these rules.

| Condition | Multiplier |
|---|---|
| The intent has a slot template, and a keyword value of the intent is in the utterance. The result is at most `1.0`. | `1.1` |
| The intent has a slot template, no template fits, and no keyword value is in the utterance. | `0.75` |

## Components

You can use the parts without `IntentEngine`.

| Class | Module |
|---|---|
| `DynamicClassifier`, `DynamicBinaryClassifier` | `linha_fina.dynamic` |
| `TemplateMatcher` | `linha_fina.templates` |
| `KeywordFeatures` | `linha_fina.keywords` |

`DynamicBinaryClassifier.init_model(model)` sets another scikit-learn model before training.
`KeywordFeatures(use_automatons=True)` uses Aho-Corasick search and needs `pyahocorasick`, which the package does not install.
`IntentEngine` does not use that option.

---
[← OVOS pipeline plugins](pipeline.md) · [Home](index.md) · [Group intents by skill →](grouped.md)
