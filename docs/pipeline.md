# OVOS pipeline plugins
<!-- agent-hint
covers: plugin ids, stage ids, settings, bus messages, languages, session filters, training time
source: linha_fina/opm.py, linha_fina/hierarchical_opm.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: grouped.md, troubleshooting.md
-->

This page tells you how the plugins work inside the OpenVoiceOS intent service.

## Plugins

| Plugin id | Class | Settings section |
|---|---|---|
| `ovos-linha-fina-pipeline-plugin` | `linha_fina.opm:LinhaFinaPipeline` | `intents.ovos-linha-fina-pipeline-plugin` |
| `ovos-linha-fina-domain-pipeline-plugin` | `linha_fina.opm:DomainLinhaFinaPipeline` | `intents.ovos-linha-fina-domain-pipeline-plugin` |
| `ovos-linha-fina-hierarchical-pipeline-plugin` | `linha_fina.hierarchical_opm:HierarchicalLinhaFinaPipeline` | `intents.ovos-linha-fina-hierarchical-pipeline-plugin` |

[Group intents by skill](grouped.md) describes the domain and hierarchical plugins.

## Stage ids

Put a plugin id with a suffix in `intents.pipeline`.
The suffix selects the confidence limit.
The [README](../README.md#configuration) shows a full example.

| Suffix | Accepts a match when |
|---|---|
| `-high` | the confidence is above `conf_high` |
| `-medium` | the confidence is above `conf_med` |
| `-low` | the confidence is above `conf_low` |

An id without a suffix tries the three limits in turn, so it accepts each match above `conf_low`.

## Settings

| Key | Default | Plugins |
|---|---|---|
| `conf_high` | `0.8` | all |
| `conf_med` | `0.6` | all |
| `conf_low` | `0.4` | all |
| `domain_threshold` | `0.0` | hierarchical |

A value of `0` for `conf_high`, `conf_med` or `conf_low` selects the default.

## Match result

| Field | Content |
|---|---|
| `match_type` | The intent name, `<skill_id>:<intent_name>`. |
| `skill_id` | The part of the name before the first `:`. |
| `match_data` | The slot names and their text. |
| `utterance` | The utterance that gave the best result. |

## Bus messages

| Message | Fields that the plugin reads | Effect |
|---|---|---|
| `padatious:register_intent` | `name`, `samples` or `file_name`, `lang` | Adds samples to an intent. |
| `padatious:register_entity` | `name`, `samples` or `file_name`, `lang` | Stores an entity list. |
| `detach_intent` | `intent_name` | Removes the intent from all languages. |
| `detach_skill` | `skill_id` | Removes all intents of the skill. |
| `ovos.intent.register.template` | `skill_id`, `intent_name`, `lang`, `samples` | Adds samples to an intent. |
| `ovos.entity.register` | `skill_id`, `entity_name`, `lang`, `samples` | Stores an entity list. |
| `ovos.intent.deregister` | `skill_id`, `intent_name` | Removes the intent from all languages. |
| `ovos.entity.deregister` | `skill_id`, `entity_name`, `lang` | Removes the stored entity lists of that name in all languages. |
| `ovos.skill.deregister` | `skill_id` | Removes all intents of the skill. |
| `ovos.intent.enable` | `skill_id`, `intent_name` | Lets a disabled intent match again. |
| `ovos.intent.disable` | `skill_id`, `intent_name` | Stops matches of the intent. |
| `mycroft.ready` | none | Collects the negative samples of each engine. |

A second registration of an intent name adds its samples to the first ones.
The router of the hierarchical plugin uses only the samples of the last registration of each intent name.
The plugin does not read `ovos.intent.register.keyword`.
It does not read the `blacklist`, `required_keywords` or `slot_blacklist` fields.
The flat plugin reads a `{type:name}` slot as `{name}`. The domain and hierarchical plugins keep the sample as they get it.

Entity lists have no effect on a match.
The engines accept an entity value only for an intent that already has a value list, and the plugins give none.

## Disabled intents

The flat and domain plugins apply `ovos.intent.disable`.
They give no match for an utterance when its best intent is disabled.
The hierarchical plugin ignores the message.

## Languages

A plugin makes one engine for `lang` and one for each entry of `secondary_langs` in the OVOS configuration.
It ignores a registration for a language that is not in this set.
For an utterance, it uses the closest configured language, as `ovos_spec_tools.closest_lang` finds it.
When no language is close enough, the plugin gives no match.

The engine has no data for a specific language.
It learns only from the samples that skills register.

## Session filters

The flat plugin takes the three best intents and removes those that the session blacklists.
It also removes each intent with a confidence below `0.2`.
Then it picks the best of the rest.
The `ovos-core` intent service also refuses a match of a blacklisted skill or intent.

## Training time

`mycroft.ready` collects the negative samples.
Each classifier trains at its first prediction.
After a registration, the next utterance starts a new training:

- The flat plugin trains all classifiers of that language again.
- The domain plugin trains only the classifiers of the skill that registered.
- The hierarchical plugin trains its router again. It trains the classifiers of the skill when the router picks that skill.

## Long utterances

The plugins skip an utterance of 50 words or more.

---
[Home](index.md) · [What it matches →](matching.md)
