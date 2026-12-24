# Voice commands

<!-- agent-hint
covers: intents, follow-up questions, failure answers and languages
source: ovos_skill_pokepedia/__init__.py, ovos_skill_pokepedia/locale/
generated: no
verify: python3 docs/check_examples.py
see: docs/answers.md
-->

This page tells you what you can say to the skill and in which languages.

## Intents

| Intent | Example (en-US) | Uses the last Pokémon when you say no name |
|---|---|---|
| `get_pokemon_info` | "pokedex entry for pikachu" | no |
| `get_pokemon_type` | "what type is the pokemon charizard" | yes |
| `get_pokemon_moves` | "what moves does pikachu have" | yes |
| `get_pokemon_evolution` | "what is the next evolution of charmander" | yes |
| `battle` | "who is stronger pikachu or charizard" | no |

Each intent has a sentence file in [`locale/en-US/intents/`](../ovos_skill_pokepedia/locale/en-US/intents/).

## Follow-up questions

Ask about one Pokémon, then ask about it again without its name:

1. "tell me about the pokemon pikachu"
2. "what are its moves"

The intents for facts, type, moves and evolution remember the Pokémon. The comparison does not change it. The name is in the intent context of your session, so a different session does not get it. The key is `ovos-skill-pokepedia.openvoiceos:prev_pokemon`, and the skill writes it with `turns_remaining` set to 3.

The sentence files with a line that has no name are these:

| Language | Sentence | Intent |
|---|---|---|
| en-US | "what are its moves" | `get_pokemon_moves` |
| en-US | "what does it evolve into" | `get_pokemon_evolution` |
| da-DK | "hvad udvikler den sig til" | `get_pokemon_evolution` |

In en-US and da-DK, a `pokemon.blacklist` file lists the pronouns that must not fill the name, such as "it" in en-US.

## Failure answers

| Condition | The skill says (en-US) |
|---|---|
| The question has no name, and there is no last Pokémon to use | `You didn't tell me which Pokemon you want to know about!` |
| PokeAPI does not give the Pokémon, or the request fails | `I couldn't find that Pokemon right now. Try again later!` |

A comparison needs two names from the `pokemon.voc` file of your language. With fewer than two, the skill says nothing.

## Languages

The "List word" column shows the word that the skill puts before the last item of a list of moves or types.

| Language | A comparison question | Evolution question | List word |
|---|---|---|---|
| pt-PT | "quem ganha entre pikachu e charizard" | no | e |
| pt-BR | "quem ganha entre pikachu e charizard" | no | e |
| es-CO | "quién gana entre pikachu y charizard" | no | y |
| fr-FR | "qui gagne entre pikachu et dracaufeu" | no | et |
| it-IT | "chi vince tra pikachu e charizard" | no | e |
| de-DE | "wer gewinnt zwischen pikachu und charizard" | no | and |
| nl-NL | "wie wint tussen pikachu en charizard" | no | and |
| da-DK | "hvem vinder mellem pikachu og charizard" | yes | and |
| kab | "anwa ara irebḥen gar pikachu d charizard" | no | and |
| hi-IN | not supported | - | - |
| bn-IN | not supported | - | - |
| mwr | not supported | - | - |
| ca-ES | "qui guanya entre pikachu i charizard" | no | and |
| en-US | "who wins between pikachu and charizard" | yes | and |
| es-ES | "quién gana entre pikachu y charizard" | no | y |
| eu-ES | "nork irabazten du pikachu eta charizard" | no | and |
| fa-IR | "چه کسی برنده می شود pikachu و charizard" | no | and |
| gl-ES | "quen gaña entre pikachu e charizard" | no | and |
| pl-PL | "kto wygra pikachu i charizard" | no | and |
| ru-RU | "который побеждает, pikachu и charizard" | no | and |
| sv-SE | "vem vinner mellan pikachu och charizard" | no | and |

A language other than en-US that shows "and" speaks this English word in its lists. See [issue #87](https://github.com/OpenVoiceOS/ovos-skill-pokepedia/issues/87).

Say the English name of a Pokémon. The fr-FR vocabulary also has French names, and the skill speaks French names in French. Move names are in English in all languages.

---

[Home](index.md) · [Next →](answers.md)
