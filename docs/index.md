# linha-fina documentation
<!-- agent-hint
covers: the reading order of the docs pages
source: linha_fina/engine.py, linha_fina/dynamic.py
generated: no
verify: python3 docs/check_examples.py
see: ../README.md, pipeline.md
-->

`linha-fina` finds the intent and the slots of an utterance with one small classifier for each intent.

```mermaid
flowchart LR
    U[Utterance] --> A[Classifier of intent A]
    U --> B[Classifier of intent B]
    A --> S[Slot templates and keyword values]
    B --> S
    S --> M[Intent, slots and confidence]
```

For the install command and a first example, see the [README](../README.md).

| Page | What you get there |
|---|---|
| [OVOS pipeline plugins](pipeline.md) | Plugin ids, settings, bus messages and languages. |
| [What it matches](matching.md) | Utterances with their matches, and how the confidence is made. |
| [Group intents by skill](grouped.md) | The domain engine, the hierarchical engine and their plugins. |
| [Python API](engine.md) | The methods of `IntentEngine` and `IntentMatch`. |
| [Troubleshooting](troubleshooting.md) | The causes of a missing or wrong match. |
| [Benchmark](benchmark.md) | How to run the comparison script. |
