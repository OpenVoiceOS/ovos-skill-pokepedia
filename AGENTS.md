# AGENTS.md

`ovos-skill-pokepedia` is an OpenVoiceOS skill that answers spoken questions about Pokémon with data from PokeAPI. Entry point group `opm.skill`, name `ovos-skill-pokepedia.openvoiceos`.

## Map

| Path | Content |
|---|---|
| `ovos_skill_pokepedia/__init__.py` | `PokemonSkill`: five intent handlers, name matching, last Pokémon in the session |
| `ovos_skill_pokepedia/api_client.py` | `PokeAPIClient`, `TYPE_ADVANTAGES`, stat words, `find_next_evolution` |
| `ovos_skill_pokepedia/data/pokemon_names/` | name aliases, and French display names |
| `ovos_skill_pokepedia/locale/<lang>/intents/` | `.intent` sentences and `.entity` slot samples (`pokemon_a` and `pokemon_b` are copies or symlinks of the vocabulary) |
| `ovos_skill_pokepedia/locale/<lang>/vocab/` | `pokemon.voc` (the closed set for `battle`), `pokemon.blacklist` |
| `ovos_skill_pokepedia/locale/<lang>/dialog/` | answers, type names, stat phrases |
| `test/test_pokepedia.py` | unit tests |
| `test/test_entity_registration.py` | entity registration; no workflow runs it |
| `test/end2end/` | ovoscope tests, golden and negative utterances |
| `docs/` | user documentation, checked by `docs/check_examples.py` |

## Setup, test, lint

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/python -m pytest test/test_pokepedia.py    # build-tests.yml, coverage.yml
.venv/bin/python -m pytest test/end2end/             # ovoscope.yml, serial
ruff check .                                         # lint.yml
python3 docs/check_examples.py
```

To test without the network, set `skill.api_client` to a mock after the skill loads, as `test/end2end/_helpers.py` does.

## Rules that the tests and workflows enforce

- Each locale with `.intent` files has a `test/end2end/golden_utterances_<lang>.jsonl` (`test_golden_utterances.py`).
- A golden row must reach its intent, and a negative row must reach no intent of this skill. The share of correct routing checks must be `ovoscope_min_routing_rate` (`pyproject.toml`) or more.
- A `.dialog` file name uses only `a-z`, `0-9` and `_` (`test_pokepedia.py`).
- `locale/` holds no `.value` file (`test_pokepedia.py`).
- `battle` answers only when the utterance has two names from `pokemon.voc` (`test_battle_closed_set_guard.py`).
- `locale/en-US/skill.json` exists (`skill-check.yml`).
- A dependency with a copyleft license fails `license_check.yml`.

## Versions

The release workflows write `ovos_skill_pokepedia/version.py`. Do not edit it.
