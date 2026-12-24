# Answers

<!-- agent-hint
covers: the PokeAPI requests, name matching, stat words, type sentences, moves, evolution and the comparison score
source: ovos_skill_pokepedia/__init__.py, ovos_skill_pokepedia/api_client.py, ovos_skill_pokepedia/data/pokemon_names/, ovos_skill_pokepedia/locale/en-US/dialog/
generated: no
verify: python3 docs/check_examples.py
see: docs/voice-commands.md
-->

This page explains how the skill finds a Pokémon and builds each answer.

## Data

The skill sends requests to `https://pokeapi.co/api/v2`. It reads `/pokemon/<name>` for a Pokémon. For an evolution it also reads `/pokemon-species/<name>` and the evolution chain that the species links to. It keeps Pokémon records in memory. A repeated question does not request a record that is in memory.

## Names

In a question about one Pokémon, the skill looks for the name in this order:

1. The alias tables in [`data/pokemon_names/`](../ovos_skill_pokepedia/data/pokemon_names/). `aliases.json` is for all languages, and `fr-FR.json` adds French names.
2. The closest name in the `pokemon.voc` file of your language, when the similarity is 0.6 or more.
3. The name as the intent engine heard it.

A comparison does not guess. It takes only names that are in `pokemon.voc`, in the order that you say them.

## Facts

The answer gives the Pokédex number, the types, and one phrase each for attack and speed.

| Base stat | Dialog file | en-US phrase |
|---|---|---|
| 120 or more | `very_strong` | "very strong attack" |
| 100 to 119 | `strong` | "strong attack" |
| 80 to 99 | `normal` | "average attack" |
| 60 to 79 | `weak` | "weak attack" |
| less than 60 | `very_weak` | "very weak attack" |

Speed uses the same files as attack. In en-US the speed sentence thus contains the word "attack", for example "It's very average attack!". See [issue #87](https://github.com/OpenVoiceOS/ovos-skill-pokepedia/issues/87).

## Type

The answer gives the types, then an explanation. These types have an explanation in the locale files:

| Type | en-US phrase |
|---|---|
| fire | "strong against Grass types" |
| water | "strong against Fire types" |
| grass | "strong against Water types" |
| electric | "strong against Water types" |
| ice | "strong against Grass types" |
| fighting | "strong against Normal types" |

The normal type has no phrase. A Pokémon with only the normal type gets "no specific type advantages". For each other type, the locale files have no explanation, and the skill speaks an internal name, for example `strong_against_psychic`. See [issue #87](https://github.com/OpenVoiceOS/ovos-skill-pokepedia/issues/87).

## Moves

The answer names the first five moves in the list that PokeAPI returns.

## Evolution

The answer names the next stage in the evolution chain. When there is more than one next stage, the skill names the first one that PokeAPI gives. The last stage gets "{pokemon} does not evolve any further" or "{pokemon} is a final evolution".

## Comparison

Each Pokémon gets a score:

1. Add all its base stats.
2. Compare each of its types with each type of the other Pokémon. Add one type point for a type in the `strong_against` list of the attacker. If the type is not in that list but is in the `weak_to` list, subtract one.
3. Add 20 for each type point.

A Pokémon wins when its score is more than 30 above the other score. If not, `{winner}` is "it depends on the moves used".

The type lists are `TYPE_ADVANTAGES` in [`api_client.py`](../ovos_skill_pokepedia/api_client.py). They are a simple table for children, not the full type chart of the games.

## Numbers in the code

| Value | Number |
|---|---|
| Timeout of a PokeAPI request, in seconds | 10 |
| Pokémon records that stay in memory | 100 |
| Similarity that a name needs to be replaced | 0.6 |
| Moves in an answer | 5 |
| Score for each type point | 20 |
| Score lead that a winner must exceed | 30 |
| `turns_remaining` of the last Pokémon | 3 |

---

[← Prev](voice-commands.md) · [Home](index.md)
