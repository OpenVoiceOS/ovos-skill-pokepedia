# Pokepedia

<!-- agent-hint
covers: what the skill does, how to install it, what to say, and its settings
source: ovos_skill_pokepedia/__init__.py, ovos_skill_pokepedia/api_client.py, ovos_skill_pokepedia/locale/en-US/, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) skill answers spoken questions about Pokémon in short sentences for children. It tells the type, the moves and the next evolution of a Pokémon. It also compares two Pokémon. The data comes from the public [PokeAPI](https://pokeapi.co).

## Install

```bash
uv pip install --prerelease=allow ovos-skill-pokepedia
```

The flag is necessary because the stable release on PyPI does not have the evolution question or the follow-up questions. Run the command in the environment that runs OpenVoiceOS, and restart OpenVoiceOS. The skill needs internet access. It needs no API key.

## What to say

| You say | Result | It answers |
|---|---|---|
| "tell me about the pokemon pikachu" | Facts | "{pokemon_name} number {pokedex_number} in the Pokedex, is a {types} type Pokemon! It has {attack_desc}! It's very {speed_desc}!" |
| "what type is the pokemon charizard" | Type | "{pokemon_name} is a {types} type. {explanation}!" |
| "what moves does pikachu have" | Moves | "{pokemon_name} knows these moves: {moves}!" |
| "what does pikachu evolve into" | Next evolution | "{pokemon} evolves into {evolution}" |
| "who wins between pikachu and charizard" | Comparison | "{pokemon_a} is a {type_a} type, while {pokemon_b} is a {type_b} type. The winner would be {winner}!" |
| "what are its moves" | Moves of the last Pokémon | "{pokemon_name} knows these moves: {moves}!" |

The skill fills in the words in braces. The evolution answer can also be "the next evolution of {pokemon} is {evolution}". Each en-US sentence for facts has the word "pokemon" or "pokedex". Each en-US sentence for a type has the word "pokemon".

Sentences in other languages include "quem ganha entre pikachu e charizard" (pt-PT), "qui gagne entre pikachu et dracaufeu" (fr-FR) and "wer gewinnt zwischen pikachu und charizard" (de-DE). Say the English name of a Pokémon. In fr-FR you can also say the French name.

## Settings

The skill has no settings.

## Documentation

| Page | What you get there |
|---|---|
| [Voice commands](docs/voice-commands.md) | Intents, follow-up questions, failure answers and languages |
| [Answers](docs/answers.md) | Name matching, stat words, type sentences and the comparison score |
| [OpenVoiceOS technical manual](https://openvoiceos.github.io/beta-technical-manual/ecosystem-index/) | The entry for this skill in the repository index |

## Credits

[denix](https://codeberg.org/denix/ovos-skill-pokepedia) wrote the original skill. OpenVoiceOS maintains this fork.

## License

MIT. See [LICENSE](LICENSE).
