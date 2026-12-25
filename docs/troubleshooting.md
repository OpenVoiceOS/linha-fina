# Troubleshooting
<!-- agent-hint
covers: the causes of no match, a wrong intent, empty slots and a slow first answer
source: linha_fina/opm.py, linha_fina/engine.py, linha_fina/dynamic.py, linha_fina/keywords.py, linha_fina/templates.py
generated: no
verify: python3 docs/check_examples.py
see: pipeline.md, matching.md
-->

This page lists the causes of a missing or wrong match.

## The plugin does not load

List the installed pipeline plugins with the Python of your OpenVoiceOS environment.

```bash
python -c "from importlib.metadata import entry_points; print([e.name for e in entry_points(group='opm.pipeline')])"
```

The list must show `ovos-linha-fina-pipeline-plugin`.
Then make sure that `intents.pipeline` has a stage id of the plugin.

## No intent matches

- Count the intents. An engine needs two or more. In the domain and hierarchical plugins, each skill needs two or more.
- With the hierarchical plugin, count the skills. The router needs two or more.
- Check the language. The plugin ignores intents of a language that is not in `lang` or `secondary_langs`.
- Check the stage id. A `-high` stage needs a confidence above `conf_high`.
- Check the session. It can blacklist the skill or the intent.
- Count the words. The plugins skip an utterance of 50 words or more.

In Python, print the candidates:

```python
for match in engine.predict("put on africa", top_n=5):
    print(match.name, match.conf, match.slots)
```

## The confidence is low

- The intent has a slot template, but no template fits and no keyword value is in the utterance. The engine multiplies the confidence by `0.75`.
- The utterance uses words that the samples do not have. Add samples with those words.
- The samples have capital letters. Write them in lower case.
- The words that differ have one or two characters. The classifier does not see them.

## The wrong intent matches

Two intents with the same words and a different word order look the same to the classifier.
Give each intent a word that the other does not have.

## The slots are empty or wrong

- In OpenVoiceOS, slots come only from slot templates. Add a template that fits the utterance.
- A sample with `(a|b)` or `[a]` is not expanded. Write each variant as its own sample.
- A word outside the slots differs from the template in upper or lower case, so the template does not fit. Use the same case in both.
- A template captures more text than you want. Add a template that names the words around the slot.

## The first answer is slow

Each classifier trains at its first prediction, also after `mycroft.ready`.
After a registration, classifiers train again. [Training time](pipeline.md#training-time) tells you which ones, for each plugin.

---
[← Python API](engine.md) · [Home](index.md) · [Benchmark →](benchmark.md)
