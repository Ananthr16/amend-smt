"""Parser for Notation A.  Text -> shared tree form (see shared_tree.md in README).

Conditions reuse Python's own expression parser (the `ast` module), because
Notation A conditions are written to be valid Python expressions:
`and`, `or`, `not`, `==`, `!=`, `<`, `<=`, `>`, `>=`, parentheses.
We only split off `rule ID:` and `if ... then ...` ourselves, then walk the
Python tree and reject anything that is not in the small allowed subset.
"""
import ast, io, re, tokenize

RULE_RE = re.compile(r"^rule\s+(\w+)\s*:\s*(.+)$")
IFTHEN_RE = re.compile(r"^if\s+(.+?)\s+then\s+(.+)$")
OPS = {ast.Eq: "==", ast.NotEq: "!=", ast.Lt: "<", ast.LtE: "<=", ast.Gt: ">", ast.GtE: ">="}


class ParseError(Exception):
    pass


# Limits checked before parsing, so hostile or runaway answers fail fast and cleanly.
MAX_ANSWER_CHARS = 5000   # the longest real answer (hard tier) is about 660 characters
MAX_RULES = 30
MAX_DEPTH = 12            # parentheses plus consecutive "not"s; real answers use 3 or less


def parse_condition(text, facts):
    try:
        tree = ast.parse(text.strip(), mode="eval").body
    except SyntaxError as e:
        raise ParseError(f"bad condition {text!r}: {e.msg}")
    return _walk(tree, facts)


def _walk(node, facts):
    if isinstance(node, ast.BoolOp):
        kind = "and" if isinstance(node.op, ast.And) else "or"
        return (kind, [_walk(v, facts) for v in node.values])
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        return ("not", _walk(node.operand, facts))
    if isinstance(node, ast.Name):                       # bare true/false fact
        f = node.id
        if facts.get(f, {}).get("type") != "bool":
            raise ParseError(f"{f!r} is not a true/false fact")
        return ("cmp", f, "==", True)
    if isinstance(node, ast.Compare):
        if len(node.ops) != 1 or not isinstance(node.left, ast.Name):
            raise ParseError("write one comparison at a time: fact OP value")
        f, op = node.left.id, OPS.get(type(node.ops[0]))
        if f not in facts or op is None:
            raise ParseError(f"unknown fact or operator near {f!r}")
        return ("cmp", f, op, _value(node.comparators[0], facts[f], op))
    raise ParseError(f"not allowed in a condition: {ast.dump(node)[:60]}")


def _value(node, spec, op):
    t = spec["type"]
    if t == "int" and isinstance(node, ast.Constant) and type(node.value) is int:
        return node.value
    if op in ("==", "!=") and isinstance(node, ast.Name):
        if t == "bool" and node.id in ("true", "false"):
            return node.id == "true"
        if t == "enum" and node.id in spec["values"]:
            return node.id
    raise ParseError(f"bad value {ast.unparse(node)!r} for a {t} fact with {op}")


def parse_rule(line, facts):
    m = RULE_RE.match(line.strip())
    if not m:
        raise ParseError(f"not a rule line: {line!r}")
    rid, body = m.groups()
    m2 = IFTHEN_RE.match(body)
    if m2:
        return (rid, parse_condition(m2.group(1), facts), parse_condition(m2.group(2), facts))
    return (rid, None, parse_condition(body, facts))


FACT_RE = re.compile(r"^fact\s+(\w+)\s*:\s*(.+)$")


def parse_facts(text):
    """`fact NAME: bool` | `fact NAME: int LO..HI` | `fact NAME: one of a, b, c`"""
    facts = {}
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        m = FACT_RE.match(line)
        if not m or m.group(1) in facts:
            raise ParseError(f"bad or duplicate fact line: {line!r}")
        name, t = m.groups()
        rng = re.fullmatch(r"int\s+(\d+)\.\.(\d+)", t)
        if t == "bool":
            facts[name] = {"type": "bool"}
        elif rng and int(rng.group(1)) <= int(rng.group(2)):
            facts[name] = {"type": "int", "min": int(rng.group(1)), "max": int(rng.group(2))}
        elif t.startswith("one of "):
            vals = [v.strip() for v in t[len("one of "):].split(",")]
            if len(set(vals)) != len(vals) or not all(v.isidentifier() for v in vals):
                raise ParseError(f"bad option list: {line!r}")
            facts[name] = {"type": "enum", "values": vals}
        else:
            raise ParseError(f"unknown fact type: {line!r}")
    return facts


def parse_rules(text, facts):
    rules = [parse_rule(l, facts) for l in text.splitlines()
             if l.strip() and not l.strip().startswith("#")]
    ids = [r[0] for r in rules]
    if len(ids) != len(set(ids)):
        raise ParseError("duplicate rule id")
    return rules


def check_limits(text):
    """Cheap checks on the raw text, done before any parsing."""
    if not isinstance(text, str):
        raise ParseError("answer is not text")
    if len(text) > MAX_ANSWER_CHARS:
        raise ParseError(f"answer longer than {MAX_ANSWER_CHARS} characters")
    if any(not (ch.isprintable() or ch in "\n\t") for ch in text):
        raise ParseError("answer contains control characters (for example a null byte)")
    lines = [l for l in text.splitlines() if l.strip() and not l.strip().startswith("#")]
    if len(lines) > MAX_RULES:
        raise ParseError(f"more than {MAX_RULES} rules")
    for line in lines:
        depth = max_depth = run = 0
        for tok in re.findall(r"\(|\)|\w+", line):
            if tok == "(":
                depth += 1
            elif tok == ")":
                depth -= 1
            run = run + 1 if tok == "not" else (run if tok == "(" else 0)
            max_depth = max(max_depth, depth + run)
        if max_depth > MAX_DEPTH:
            raise ParseError(f"nesting deeper than {MAX_DEPTH}")


# Harmless variants rewritten before parsing (Ananth's decision, 2026-12-20). Nothing else.
#   1. True / False                      -> true / false
#   2. a quoted option ("splash_goggles") -> splash_goggles, only right after `fact ==` or
#      `fact !=` where fact is a one-of fact and the text is one of its options
#   3. one trailing period at the end of a rule line
#   4. && -> and,  || -> or   (same precedence as and / or)
#   5. AND / OR / NOT -> and / or / not
# Works on Python tokens, so it never touches part of a fact name.
WORD_FIXES = {"True": "true", "False": "false", "AND": "and", "OR": "or", "NOT": "not"}


def normalize_line(line, facts):
    s = line.rstrip()
    if s.endswith(".") and not s.endswith(".."):
        s = s[:-1]
    try:
        toks = list(tokenize.generate_tokens(io.StringIO(s).readline))
    except (tokenize.TokenError, SyntaxError, IndentationError):
        return s                                   # leave it; the parser will reject it
    out, i = [], 0
    while i < len(toks):
        t = toks[i]
        text = t.string
        if t.type == tokenize.NAME and text in WORD_FIXES:
            text = WORD_FIXES[text]
        elif t.type == tokenize.OP and text in ("&", "|") and i + 1 < len(toks) \
                and toks[i + 1].string == text and toks[i + 1].start == t.end:
            text = "and" if text == "&" else "or"
            out.append((t.start[1], toks[i + 1].end[1], f" {text} "))
            i += 2
            continue
        elif t.type == tokenize.STRING and i >= 2 and toks[i - 1].string in ("==", "!="):
            fact = facts.get(toks[i - 2].string, {})
            try:
                val = ast.literal_eval(text)
            except Exception:
                val = None
            if fact.get("type") == "enum" and val in fact["values"]:
                text = val
        if text != t.string:
            out.append((t.start[1], t.end[1], text))
        i += 1
    for start, end, new in reversed(out):          # single-line tokens: columns index the line
        s = s[:start] + new + s[end:]
    return s


def normalize(text, facts):
    return "\n".join(normalize_line(l, facts) for l in text.splitlines())


def parse_answer(text, facts, lenient=True):
    """Parse a model's answer. Any failure at all becomes ParseError (score 0).
    lenient=True applies the five rewrites above first; lenient=False is strict."""
    check_limits(text)
    try:
        if lenient:
            text = normalize(text, facts)
        rules = parse_rules(text, facts)
    except ParseError:
        raise
    except BaseException as e:            # RecursionError, MemoryError, ValueError, anything else
        if isinstance(e, KeyboardInterrupt):
            raise
        raise ParseError(f"could not parse ({type(e).__name__})")
    if not rules:
        raise ParseError("no rules found")
    return rules
