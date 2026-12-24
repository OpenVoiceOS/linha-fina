# Linha Fina
<!-- agent-hint
covers: what linha-fina is, how to install it, the OVOS pipeline config, one Python example, the main limits
source: pyproject.toml, linha_fina/opm.py, linha_fina/hierarchical_opm.py, linha_fina/engine.py, test/test_match_data_is_a_dict.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

`linha-fina` is an intent engine for [OpenVoiceOS](https://github.com/OpenVoiceOS).
It is a Python library and a set of intent pipeline plugins.
It trains one small neural network for each intent, so skills can add and remove intents while the assistant runs.
It follows the design of [padatious](https://github.com/MycroftAI/padatious) and is a baseline for intent benchmarks, not the recommended default.

## Install

```bash
uv pip install --prerelease=allow linha-fina
```

The hierarchical plugin and the OVOS-INTENT-4 messages are not in the stable release 0.1.0, so the command allows prereleases.
Install the package in the environment that runs OpenVoiceOS, then restart OpenVoiceOS.

## Configuration

Add the stages to `intents.pipeline` in `mycroft.conf`.
Your list replaces the default list, so keep each other stage that you use.

```json
{
  "intents": {
    "pipeline": [
      "ovos-stop-pipeline-plugin-high",
      "ovos-converse-pipeline-plugin",
      "ovos-linha-fina-pipeline-plugin-high",
      "ovos-adapt-pipeline-plugin-high",
      "ovos-fallback-pipeline-plugin-high",
      "ovos-linha-fina-pipeline-plugin-medium",
      "ovos-fallback-pipeline-plugin-medium",
      "ovos-linha-fina-pipeline-plugin-low",
      "ovos-fallback-pipeline-plugin-low"
    ],
    "ovos-linha-fina-pipeline-plugin": {
      "conf_high": 0.8,
      "conf_med": 0.6,
      "conf_low": 0.4
    }
  }
}
```

The settings section has the name of the plugin, without `-high`, `-medium` or `-low`.

| Key | Default | Effect |
|---|---|---|
| `conf_high` | `0.8` | The `-high` stage accepts a confidence above this value. |
| `conf_med` | `0.6` | The `-medium` stage accepts a confidence above this value. |
| `conf_low` | `0.4` | The `-low` stage accepts a confidence above this value. |

The package has three plugins.

| Plugin id | Class | How it matches |
|---|---|---|
| `ovos-linha-fina-pipeline-plugin` | `linha_fina.opm:LinhaFinaPipeline` | All intents are in one engine. |
| `ovos-linha-fina-domain-pipeline-plugin` | `linha_fina.opm:DomainLinhaFinaPipeline` | Each skill has an engine, and the best result of all engines wins. |
| `ovos-linha-fina-hierarchical-pipeline-plugin` | `linha_fina.hierarchical_opm:HierarchicalLinhaFinaPipeline` | A router picks one skill, and then that skill's engine picks the intent. |

## Example

```python
from linha_fina import IntentEngine

engine = IntentEngine()
engine.register_intent("demo:set_brightness",
                       ["set the brightness to {b}", "brightness {b}"])
engine.register_intent("demo:volume",
                       ["set the volume to {v}", "volume {v}"])

match = engine.calc_intent("set the brightness to twenty five")
print(match.name)   # demo:set_brightness
print(match.slots)  # {'b': 'twenty five'}
```

## Limits

- An engine needs two intents or more. With the domain and hierarchical plugins, each skill needs two intents or more.
- The engine does not expand `(a|b)` or `[a]` in a sample.
- In OpenVoiceOS, the entity lists that skills register have no effect. Slot values come from the templates.
- The classifier does not use the order of the words.
- A word of one or two characters is not a feature.
- Each classifier trains again at the first utterance after a registration.

## Documentation

| Page | What you get there |
|---|---|
| [OVOS pipeline plugins](docs/pipeline.md) | Plugin ids, settings, bus messages and languages. |
| [What it matches](docs/matching.md) | Utterances with their matches, and how the confidence is made. |
| [Group intents by skill](docs/grouped.md) | The domain and hierarchical engines. |
| [Python API](docs/engine.md) | The methods of `IntentEngine`. |
| [Troubleshooting](docs/troubleshooting.md) | The causes of a missing or wrong match. |
| [Benchmark](docs/benchmark.md) | How to run the comparison script. |
| [OVOS intent pipeline](https://openvoiceos.github.io/beta-technical-manual/pipelines-overview/) | The stages and stage ids of the OpenVoiceOS intent pipeline. |

## Related projects

- [ovos-intent-benchmark](https://github.com/OpenVoiceOS/ovos-intent-benchmark) compares `linha-fina` with other intent engines.
- [OVOS Plugin Manager](https://github.com/OpenVoiceOS/OVOS-plugin-manager) defines the `opm.pipeline` plugin interface.

## Credits

[**TigreGótico Lda**](https://tigregotico.pt) started this as an experimental research project, polished it and donated it to
[OpenVoiceOS](https://openvoiceos.org).
The NGI0 Commons Fund paid for its modernization, its integration into OpenVoiceOS and its intent benchmarks.

[![NGI0 Commons Fund](./ngi.png)](https://nlnet.nl/project/OpenVoiceOS)

This project was funded through the [NGI0 Commons Fund](https://nlnet.nl/commonsfund),
a fund established by [NLnet](https://nlnet.nl) with financial support from the
European Commission's [Next Generation Internet](https://ngi.eu) programme, under
the aegis of [DG Communications Networks, Content and Technology](https://commission.europa.eu/about-european-commission/departments-and-executive-agencies/communications-networks-content-and-technology_en)
under grant agreement No [101135429](https://cordis.europa.eu/project/id/101135429).

## License

Apache License 2.0. See [LICENSE](./LICENSE).
