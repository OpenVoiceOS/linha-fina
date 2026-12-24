#!/usr/bin/env python3
"""Compare the tables and examples of README.md and docs/ with the source and the tests."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
errors = []


def text(name):
    return (ROOT / name).read_text(encoding="utf-8")


def tree(name):
    return ast.parse(text(name))


def check(label, got, want):
    if got != want:
        errors.append(f"{label}:\n  page:   {got}\n  source: {want}")
    print(f"compared {label}: {len(want)}")


def tables(page):
    """Each table of a page as (header cells, rows)."""
    out = []
    for block in re.findall(r"(?:^\|.*\|\n)+", text(page), re.M):
        rows = [[c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line)[1:-1]]
                for line in block.splitlines()]
        out.append((rows[0], rows[2:]))
    return out


def table(page, *header):
    found = [rows for head, rows in tables(page) if head[:len(header)] == list(header)]
    if len(found) != 1:
        errors.append(f"{page}: {len(found)} tables with the header {header}")
        return []
    return found[0]


def code(cell):
    return cell.strip("`")


def python_blocks(page):
    return re.findall(r"```python\n(.*?)```", text(page), re.S)


def calls(node, attr):
    return [n for n in ast.walk(node)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == attr]


def cls(name, module):
    return next(n for n in tree(module).body if isinstance(n, ast.ClassDef) and n.name == name)


def func(name, node):
    return next(n for n in node.body if isinstance(n, ast.FunctionDef) and n.name == name)


# plugin ids
entry_points = tomllib.loads(text("pyproject.toml"))["project"]["entry-points"]["opm.pipeline"]
for page in ("README.md", "docs/pipeline.md"):
    rows = table(page, "Plugin id", "Class")
    check(f"{page} plugins", {code(r[0]): code(r[1]) for r in rows}, entry_points)
check("docs/grouped.md plugin ids",
      {code(r[1]) for r in table("docs/grouped.md", "Engine", "Plugin id")},
      {i for i, c in entry_points.items() if "Domain" in c or "Hierarchical" in c})
for page in PAGES:
    name = str(page.relative_to(ROOT))
    ids = {re.sub(r"-(high|medium|low)$", "", i)
           for i in re.findall(r"ovos-linha-fina[a-z-]*-pipeline-plugin(?:-high|-medium|-low)?", text(name))}
    if ids - set(entry_points):
        errors.append(f"{name}: unknown plugin ids {ids - set(entry_points)}")

# settings and their defaults
defaults = {}
for module in ("linha_fina/opm.py", "linha_fina/hierarchical_opm.py"):
    for node in ast.walk(tree(module)):
        if isinstance(node, ast.BoolOp) and isinstance(node.values[0], ast.Call) \
                and getattr(node.values[0].func, "attr", "") == "get" \
                and isinstance(node.values[1], ast.Constant) \
                and str(node.values[0].args[0].value).startswith("conf_"):
            defaults[node.values[0].args[0].value] = node.values[1].value
        if isinstance(node, ast.Call) and getattr(node.func, "attr", "") == "get" and node.args \
                and isinstance(node.args[0], ast.Constant) and node.args[0].value == "domain_threshold":
            defaults["domain_threshold"] = node.args[1].value
check("docs/pipeline.md settings",
      {code(r[0]): float(code(r[1])) for r in table("docs/pipeline.md", "Key", "Default")},
      defaults)
check("README.md settings",
      {code(r[0]): float(code(r[1])) for r in table("README.md", "Key", "Default")},
      {k: v for k, v in defaults.items() if k.startswith("conf_")})
for page in PAGES:
    name = str(page.relative_to(ROOT))
    for block in re.findall(r"```json\n(.*?)```", text(name), re.S):
        for plugin, section in json.loads(block)["intents"].items():
            if plugin == "pipeline":
                continue
            wrong = {k: v for k, v in section.items() if defaults.get(k) != v}
            if plugin not in entry_points or wrong:
                errors.append(f"{name}: JSON section {plugin} has {wrong}")
            print(f"compared {name} JSON section {plugin}: {len(section)}")

# bus messages
topics = set()
for call in calls(tree("linha_fina/opm.py"), "on"):
    arg = call.args[0]
    if isinstance(arg, ast.Constant):
        topics.add(arg.value)
    else:  # SpecMessage.NAME.value
        topics.add("ovos." + arg.value.attr.lower().replace("_", "."))
check("docs/pipeline.md bus messages",
      {code(r[0]) for r in table("docs/pipeline.md", "Message")}, topics)

# confidence multipliers
predict = func("predict", cls("IntentEngine", "linha_fina/engine.py"))
factors = set()
for node in ast.walk(predict):
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
        factors.add(node.right.value)
check("docs/matching.md multipliers",
      {float(code(r[1])) for r in table("docs/matching.md", "Condition", "Multiplier")}, factors)


# method tables
def signatures(name, module):
    out = {}
    for node in cls(name, module).body:
        if not isinstance(node, ast.FunctionDef) or (node.name.startswith("_") and node.name != "__init__"):
            continue
        args = [a.arg for a in node.args.args[1:]]
        first = len(args) - len(node.args.defaults)
        for i, default in enumerate(node.args.defaults):
            args[first + i] += "=" + ast.unparse(default)
        out[node.name] = f"{name if node.name == '__init__' else node.name}({', '.join(args)})"
    return set(out.values())


def methods(page, index):
    return [{code(r[0]) for r in rows} for head, rows in tables(page) if head == ["Method", "Effect"]][index]


check("docs/engine.md IntentEngine methods", methods("docs/engine.md", 0),
      signatures("IntentEngine", "linha_fina/engine.py"))
domain = signatures("DomainIntentEngine", "linha_fina/domain_engine.py")
hierarchical = signatures("HierarchicalIntentEngine", "linha_fina/hierarchical_engine.py")
shared = {s for s in domain & hierarchical if not s.startswith(("DomainIntentEngine", "Hierarchical"))}
check("docs/grouped.md shared methods", methods("docs/grouped.md", 0), shared)
check("docs/grouped.md hierarchical methods", methods("docs/grouped.md", 1),
      {s for s in hierarchical - domain if not s.startswith("HierarchicalIntentEngine(")})


# README example against the CI test
def registered(node):
    out = {}
    consts = {t.id: ast.literal_eval(n.value) for n in tree("test/test_match_data_is_a_dict.py").body
              if isinstance(n, ast.Assign) for t in n.targets}
    for call in calls(node, "register_intent"):
        samples = call.args[1]
        out[call.args[0].value] = consts[samples.id] if isinstance(samples, ast.Name) else ast.literal_eval(samples)
    return out


test = func("test_engine_slots_are_a_flat_mapping", tree("test/test_match_data_is_a_dict.py"))
readme = python_blocks("README.md")[0]
check("README.md example samples", registered(ast.parse(readme)), registered(test))
asserted = {}
for node in ast.walk(test):
    if isinstance(node, ast.Assert) and isinstance(node.test, ast.Compare) \
            and isinstance(node.test.left, ast.Attribute):
        asserted[node.test.left.attr] = ast.literal_eval(node.test.comparators[0])
check("README.md example utterance",
      [c.args[0].value for c in calls(ast.parse(readme), "calc_intent")],
      [c.args[0].value for c in calls(test, "calc_intent")])
check("README.md example output",
      dict(re.findall(r"print\(match\.(\w+)\)\s+# (.*)", readme)),
      {"name": asserted["name"], "slots": str(asserted["slots"])})

# hierarchical example against the CI test
fixture = func("engine", tree("test/test_hierarchical_pipeline.py"))


def domain_intents(node):
    return [[ast.literal_eval(a) for a in c.args] for c in calls(node, "register_domain_intent")]


grouped = python_blocks("docs/grouped.md")[0]
check("docs/grouped.md example samples", domain_intents(ast.parse(grouped)), domain_intents(fixture))
test_source = text("test/test_hierarchical_pipeline.py")
outputs = re.findall(r'print\(engine\.(calc_\w+)\("([^"]+)"\)\.name\)\s+# (\w+)', grouped)
for method, utterance, name in outputs:
    pattern = rf'(\w+) = engine\.{method}\("{utterance}"\)\n(?:    assert .*\n)*?    assert \1\.name == "{name}"'
    if not re.search(pattern, test_source):
        errors.append(f"docs/grouped.md: no test asserts {method}({utterance!r}) -> {name}")
print(f"compared docs/grouped.md example outputs: {len(outputs)}")

# matches that the tests assert
rows = table("docs/matching.md", "Utterance", "Intent")
for utterance, intent, slots, path in ([code(c) for c in r] for r in rows):
    source = text(path)
    wanted = [f'"{intent}"', *(f'"{v}"' for v in re.findall(r"`?= `([^`]+)", slots))]
    at = [m.start() for m in re.finditer(re.escape(f'"{utterance}"'), source)]
    if not at or not all(any(w in source[i - 1500:i + 600] for i in at) for w in wanted):
        errors.append(f"docs/matching.md: {path} does not show {utterance!r} -> {intent} {slots}")
    direct = re.search(rf'calc_intent\("{utterance}"\)\.name == "([^"]+)"', source)
    if direct and direct.group(1) != intent:
        errors.append(f"docs/matching.md: {utterance!r} gives {direct.group(1)}, not {intent}")
print(f"compared docs/matching.md matches: {len(rows)}")

# benchmark datasets
datasets = next(ast.literal_eval(n.value) for n in tree("benchmark/dataset.py").body
                if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "DATASETS")
check("docs/benchmark.md datasets",
      {code(r[0]): re.search(r"`([^`]+)`", r[1]).group(1)
       for r in table("docs/benchmark.md", "Name", "Hugging Face repository")},
      datasets)

# word limit and missing-template multiplier in the prose
max_words = next(n.value.value for n in ast.walk(tree("linha_fina/opm.py"))
                 if isinstance(n, ast.Assign) and getattr(n.targets[0], "attr", "") == "max_words")
for page in ("docs/pipeline.md", "docs/troubleshooting.md"):
    check(f"{page} word limit",
          [int(x) for x in re.findall(r"(\d+) words or more", text(page))], [max_words])
check("docs/troubleshooting.md multiplier",
      [float(x) for x in re.findall(r"confidence by `([\d.]+)`", text("docs/troubleshooting.md"))],
      [min(factors)])

# method calls of the examples that print no output
params = {n.name: [a.arg for a in n.args.args[1:]]
          for n in cls("IntentEngine", "linha_fina/engine.py").body if isinstance(n, ast.FunctionDef)}
for page in ("docs/engine.md", "docs/troubleshooting.md"):
    found = [c for block in python_blocks(page) for c in ast.walk(ast.parse(block))
             if isinstance(c, ast.Call) and isinstance(c.func, ast.Attribute)
             and getattr(c.func.value, "id", "") == "engine"]
    if not found:
        errors.append(f"{page}: no engine calls in the Python examples")
    for c in found:
        names = params.get(c.func.attr)
        if names is None or len(c.args) > len(names) or any(k.arg not in names for k in c.keywords):
            errors.append(f"{page}: IntentEngine does not accept {ast.unparse(c)}")
    print(f"compared {page} example calls: {len(found)}")

for error in errors:
    print("DIFF", error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
