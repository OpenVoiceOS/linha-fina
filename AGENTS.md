# linha-fina

An intent engine and three OVOS intent pipeline plugins (`opm.pipeline`).
It trains one scikit-learn `MLPClassifier` for each intent.

## Map

| Path | Content |
|---|---|
| `linha_fina/engine.py` | `IntentEngine`, `IntentMatch` |
| `linha_fina/dynamic.py` | the classifiers and their negative samples |
| `linha_fina/keywords.py` | keyword values and features |
| `linha_fina/templates.py` | slot templates, `expand_slots` |
| `linha_fina/domain_engine.py` | one engine for each domain |
| `linha_fina/hierarchical_engine.py` | router, then domain engine |
| `linha_fina/opm.py` | the flat and domain plugins |
| `linha_fina/hierarchical_opm.py` | the hierarchical plugin |
| `test/` | unit tests. `test/end2end/`, `test/test_pipeline_ovoscope.py` and one test in `test/test_domain_pipeline.py` use MiniCroft |
| `benchmark/` | engine comparison, not part of the package |
| `docs/` | user documentation and `check_examples.py` |

## Setup and tests

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/python -m pytest test
uvx ruff check .
python3 docs/check_examples.py
```

`lint.yml` in `OpenVoiceOS/gh-automations` pins the ruff release that CI runs.
A different release can report different rules.

| Workflow in `.github/workflows/` | What it runs |
|---|---|
| `build-tests.yml` | `test/` with the `test` extra |
| `coverage.yml` | coverage of `linha_fina` on `test/` |
| `lint.yml` | ruff (report only) and actionlint on the workflow files (a finding fails the job) |
| `ovoscope.yml` | `test/test_pipeline_ovoscope.py` and `test/end2end/` |
| `opm-check.yml` | plugin discovery, interface and import checks |
| `license_check.yml`, `pip_audit.yml` | dependency licenses and known vulnerabilities |

## Rules that tests or workflows enforce

- `IntentMatch.slots` is one `{str: str}` map (`test/test_match_data_is_a_dict.py`).
- The flat plugin loads `{type:name}` as `{name}` (`test/test_pipeline.py`).
- Each engine has a `train()` method, because `mycroft.ready` calls it (`test_domain_pipeline.py`, `test_hierarchical_pipeline.py`).
- The `ovos-plugin-manager` range accepts 3.x prereleases (`test/test_requirements.py`).
- The release workflow writes `linha_fina/version.py` and `CHANGELOG.md`. Do not edit them by hand.

## Docs

`docs/check_examples.py` compares these parts of the pages with the source and the tests:

- plugin ids, settings, bus topics and confidence multipliers
- method signatures, the match table, the dataset table and the word limit
- the examples of `README.md` and `docs/grouped.md`
- the method calls in the examples of `docs/engine.md` and `docs/troubleshooting.md`

Check the other tables and statements by hand.
No workflow runs it. Run it after a change to the code or the docs.
