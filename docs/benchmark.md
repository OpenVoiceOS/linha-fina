# Benchmark
<!-- agent-hint
covers: how to run benchmark/compare.py, its engines, datasets and metrics
source: benchmark/compare.py, benchmark/dataset.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: matching.md
-->

This page tells you how to compare `linha-fina` with other intent engines.

## Run it

The script is not in the installed package. Run it from a clone of this repository.

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[benchmark]'
.venv/bin/python -m benchmark.compare intents-for-eval
```

With no dataset name, the script runs both datasets.
The `--ci` flag prints the report of each engine and the summary table as Markdown.
The dataset header and the threshold table stay plain text.
The script downloads each dataset from the Hugging Face Hub and uses its `en-US` configurations.

## Datasets

| Name | Hugging Face repository |
|---|---|
| `intents-for-eval` | [`OpenVoiceOS/intents-for-eval`](https://huggingface.co/datasets/OpenVoiceOS/intents-for-eval) |
| `massive` | [`OpenVoiceOS/massive-templates`](https://huggingface.co/datasets/OpenVoiceOS/massive-templates) |

Each engine trains on the `<lang>-templates` configuration and answers the `<lang>-test` configuration.

## Engines

The script runs `padaos`, `padatious` and `nebulento` with the Damerau-Levenshtein strategy.
It also runs `IntentEngine`, `DomainIntentEngine` and `HierarchicalIntentEngine` of this repository.
Each engine with a confidence value uses the threshold `0.5`.
The script then finds the threshold with the best F_0.5 for each of these engines.

## Metrics

| Metric | Definition in the script |
|---|---|
| Accuracy | (TP + TN) / all cases |
| Precision | TP / (TP + FP) |
| Recall | TP / cases that expect an intent |
| F1 | 2 · precision · recall / (precision + recall) |
| F_0.5 | 1.25 · precision · recall / (0.25 · precision + recall) |
| R@P99 | The best recall of a threshold that keeps precision at 0.99 or more |

- TP: the engine returns the expected intent.
- FN: the engine returns no intent or another intent, when an intent is expected.
- TN: the engine returns no intent, when none is expected.
- FP: the engine returns an intent, when none is expected.

A wrong intent counts as FN, not as FP.

---
[← Troubleshooting](troubleshooting.md) · [Home](index.md)
