#!/usr/bin/env python3
"""Compare the tables of the documentation with the source files.

Standard library only. It reads files as text or AST and imports nothing
from the package.
"""
import ast
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "ovos_skill_pokepedia"
LOCALE = PKG / "locale"
INIT = (PKG / "__init__.py").read_text(encoding="utf-8")
API = (PKG / "api_client.py").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
INDEX = (ROOT / "docs" / "index.md").read_text(encoding="utf-8")
VOICE = (ROOT / "docs" / "voice-commands.md").read_text(encoding="utf-8")
ANSWERS = (ROOT / "docs" / "answers.md").read_text(encoding="utf-8")
LOCALES = sorted(p.name for p in LOCALE.iterdir() if p.is_dir())
UNSUPPORTED = {"hi-IN", "bn-IN", "mwr"}

errors = []
checked = 0


def check(ok, message):
    global checked
    checked += 1
    if not ok:
        errors.append(message)


def table(text, header):
    """Rows of the table whose header row starts with ``header``."""
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines) if line.startswith(header)), None)
    if start is None:
        errors.append(f"table {header!r} is missing")
        return []
    rows = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        rows.append([cell.strip() for cell in line.strip("|").split("|")])
    return rows


def lines_of(path):
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")]


def pattern(template):
    out = []
    for part in re.split(r"(\{\w+\}|[()\[\]|]|\s+)", template):
        if not part:
            continue
        if part.startswith("{"):
            out.append(r".+?")
        elif part in "([":
            out.append("(?:")
        elif part == ")":
            out.append(")")
        elif part == "]":
            out.append(")?")
        elif part == "|":
            out.append("|")
        elif part.isspace():
            out.append(r"\s*")
        else:
            out.append(re.escape(part))
    return re.compile("".join(out))


def intents_matching(lang, sentence):
    return sorted(path.stem for path in (LOCALE / lang / "intents").glob("*.intent")
                  if any(pattern(t).fullmatch(sentence) for t in lines_of(path)))


def dialog(name, lang="en-US"):
    path = LOCALE / lang / "dialog" / f"{name}.dialog"
    return lines_of(path) if path.is_file() else []


# the dialog file that each intent speaks
ANSWER = {"get_pokemon_info": "pokemon", "get_pokemon_type": "pokemon_type",
          "get_pokemon_moves": "moves", "get_pokemon_evolution": "evolution",
          "battle": "battle"}


def quoted(cell):
    return cell.strip('"')


def function(source, name):
    return next(n for n in ast.walk(ast.parse(source))
                if isinstance(n, ast.FunctionDef) and n.name == name)


# intents and their handlers
handlers = {}
for node in ast.walk(ast.parse(INIT)):
    if isinstance(node, ast.FunctionDef):
        for dec in node.decorator_list:
            if isinstance(dec, ast.Call) and getattr(dec.func, "id", "") == "intent_handler":
                intent = dec.args[0].value.removesuffix(".intent")
                handlers[intent] = ast.get_source_segment(INIT, node)

rows = table(VOICE, "| Intent |")
check(sorted(r[0].strip("`") for r in rows) == sorted(handlers), "intent table differs from the handlers")
for name, example, fallback in rows:
    name = name.strip("`")
    check(name in intents_matching("en-US", quoted(example)), f"{example} is not in {name}.intent")
    want = "yes" if "_pokemon_from_message" in handlers.get(name, "") else "no"
    check(fallback == want, f"{name}: fallback is {want}")

# README examples
for say, _, answer in table(README, "| You say |"):
    intents = intents_matching("en-US", quoted(say))
    check(bool(intents), f"README: {say} matches no en-US sentence")
    check(any(quoted(answer) in dialog(ANSWER[i]) for i in intents),
          f"README: {answer} is not the answer to {say}")
for line in dialog("evolution"):
    check(f'"{line}"' in README, f"README: the evolution answer {line!r} is missing")
for sentence, lang in re.findall(r'"([^"]+)" \((\w\w-\w\w)\)', README):
    check("battle" in intents_matching(lang, sentence), f"README: {sentence} is not in {lang}")

# sentences without a name
slot_free = {(lang, path.stem) for lang in LOCALES
             for path in (LOCALE / lang / "intents").glob("*.intent")
             if any("{" not in line for line in lines_of(path))}
rows = table(VOICE, "| Language | Sentence |")
check({(r[0], r[2].strip("`")) for r in rows} == slot_free, f"sentences without a name: {sorted(slot_free)}")
for lang, sentence, intent in rows:
    check(intent.strip("`") in intents_matching(lang, quoted(sentence)), f"{lang}: {sentence} is not in {intent}")

# failure answers, in the order of the table rows
rows = table(VOICE, "| Condition |")
failures = ["error_no_pokemon", "error_not_found"]
check(len(rows) == len(failures), "failure table has a different row count")
for (_, says), name in zip(rows, failures):
    check(dialog(name) == [says.strip("`")], f"{says} differs from {name}.dialog")

# languages
join = function(INIT, "_join_for_speech")
words = next(ast.literal_eval(n) for n in ast.walk(join) if isinstance(n, ast.Dict))
rows = table(VOICE, "| Language | A comparison question |")
listed = {r[0] for r in rows}
check(listed == set(LOCALES) | UNSUPPORTED, "language table differs from locale/")
for lang, sentence, evolution, word in rows:
    if lang not in LOCALES:
        check(sentence == "not supported", f"{lang} has no locale")
        continue
    check("battle" in intents_matching(lang, quoted(sentence)), f"{lang}: {sentence} is not in battle.intent")
    want = "yes" if (LOCALE / lang / "intents" / "get_pokemon_evolution.intent").is_file() else "no"
    check(evolution == want, f"{lang}: evolution is {want}")
    own = dialog("list_conjunction", lang)
    want = own[0] if own else words.get(lang.split("-")[0].lower(), "and")
    check(word == want, f"{lang}: list word is {want}")

check(f"{len(handlers)} intents" in INDEX and f"{len(LOCALES)} locales" in INDEX,
      f"index: {len(handlers)} intents, {len(LOCALES)} locales")

# stat words
tiers = []
node = next(s for s in function(API, "format_stat_childfriendly").body if isinstance(s, ast.If))
while isinstance(node, ast.If):
    tiers.append((node.test.comparators[0].value, node.body[0].value.value))
    last = node.orelse[0]
    node = last
merged = []
for limit, key in tiers:
    if merged and merged[-1][1] == key:
        merged[-1] = (limit, key)
    else:
        merged.append((limit, key))
if merged[-1][1] == last.value.value:
    merged.pop()
expected = []
upper = None
for limit, key in merged:
    expected.append([f"{limit} or more" if upper is None else f"{limit} to {upper - 1}", key])
    upper = limit
expected.append([f"less than {upper}", last.value.value])
rows = table(ANSWERS, "| Base stat |")
check([[r[0], r[1].strip("`")] for r in rows] == expected, f"stat table: {expected}")
for _, key, phrase in rows:
    check(dialog(key.strip("`")) == [quoted(phrase)], f"{key}: phrase differs")

# type phrases
type_map = next(ast.literal_eval(n.value) for n in
                ast.walk(function(INIT, "_get_type_advantages_for_pokemon"))
                if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "type_map")
chart = next(ast.literal_eval(n.value) for n in ast.parse(API).body
             if isinstance(n, ast.Assign) and n.targets[0].id == "TYPE_ADVANTAGES")
expected = {t: dialog(f"strong_against_{type_map.get(t, t)}")
            for t, v in chart.items() if v["strong_against"]}
rows = table(ANSWERS, "| Type |")
check({t: [quoted(p)] for t, p in rows} == {t: p for t, p in expected.items() if p},
      "type phrase table differs from the code and dialog files")

# numbers
numbers = {label: value for label, value in table(ANSWERS, "| Value |")}
found = [
    ("Timeout of a PokeAPI request, in seconds", API, r"TIMEOUT = (\d+)"),
    ("Pokémon records that stay in memory", API, r"lru_cache\(maxsize=(\d+)\)"),
    ("Similarity that a name needs to be replaced", INIT, r"score >= ([\d.]+)"),
    ("Moves in an answer", INIT, r'pokemon\["moves"\]\[:(\d+)\]'),
    ("Score for each type point", INIT, r"type_score_a \* (\d+)"),
    ("Score lead that a winner must exceed", INIT, r"score_b \+ (\d+)"),
    ("`turns_remaining` of the last Pokémon", INIT, r"turns_remaining=(\d+)"),
]
check(len(numbers) == len(found), "number table has a different row count")
for label, source, regex in found:
    match = re.search(regex, source)
    check(bool(match) and numbers.get(label) == match.group(1), f"number: {label}")
check(re.search(r'BASE_URL = "([^"]+)"', API).group(1) in ANSWERS, "base URL")

# package name, entry point, skill id
project = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
name = re.search(r'^name = "([^"]+)"', project, re.M).group(1)
check(f"uv pip install --prerelease=allow {name}\n" in README, "install line")
skill_id = json.loads((LOCALE / "en-US" / "skill.json").read_text(encoding="utf-8"))["skill_id"]
check(f"{skill_id}:prev_pokemon" in VOICE, "context key")
check(f'"{skill_id}" =' in project, "entry point")

for error in errors:
    print("FAIL", error)
print(f"{checked} checks, {len(errors)} failures")
sys.exit(1 if errors else 0)
