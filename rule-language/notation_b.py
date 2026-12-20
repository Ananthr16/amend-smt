"""Parser for Notation B (JSON).  JSON -> shared tree form.

A condition is one of
  {"fact": F, "op": OP, "value": V}
  {"all": [cond, ...]}   {"any": [cond, ...]}   {"not": cond}
A rule is {"id": ID, "if": cond (optional), "then": cond}.
"""
import json

OPS = {"==", "!=", "<", "<=", ">", ">="}


class ParseError(Exception):
    pass


MAX_ANSWER_CHARS = 20000  # JSON is about 3x longer than Notation A (indented: about 5x)
MAX_RULES = 30
MAX_DEPTH = 40            # bracket depth; real answers use 7 or less


def parse_condition(c, facts):
    if not isinstance(c, dict) or len(c) == 0:
        raise ParseError(f"condition must be an object: {c!r}")
    if set(c) == {"all"} or set(c) == {"any"}:
        key = next(iter(c))
        if not isinstance(c[key], list) or not c[key]:
            raise ParseError(f"{key} needs a non-empty list")
        return ("and" if key == "all" else "or", [parse_condition(x, facts) for x in c[key]])
    if set(c) == {"not"}:
        return ("not", parse_condition(c["not"], facts))
    if set(c) == {"fact", "op", "value"}:
        f, op, v = c["fact"], c["op"], c["value"]
        spec = facts.get(f)
        if spec is None or op not in OPS:
            raise ParseError(f"unknown fact or operator: {f!r} {op!r}")
        t = spec["type"]
        ok = ((t == "int" and type(v) is int) or
              (t == "bool" and type(v) is bool and op in ("==", "!=")) or
              (t == "enum" and v in spec["values"] and op in ("==", "!=")))
        if not ok:
            raise ParseError(f"bad value {v!r} for {t} fact {f} with {op}")
        return ("cmp", f, op, v)
    raise ParseError(f"unknown condition keys: {sorted(c)}")


def parse_rule(r, facts):
    if not isinstance(r, dict) or "id" not in r or "then" not in r or set(r) - {"id", "if", "then"}:
        raise ParseError(f"rule needs id and then (and optional if): {r!r}")
    cond = parse_condition(r["if"], facts) if "if" in r else None
    return (r["id"], cond, parse_condition(r["then"], facts))


def parse_rules(data, facts):
    if isinstance(data, str):
        data = json.loads(data)
    rules = [parse_rule(r, facts) for r in data]
    ids = [r[0] for r in rules]
    if len(ids) != len(set(ids)):
        raise ParseError("duplicate rule id")
    return rules


def check_limits(text):
    if not isinstance(text, str):
        raise ParseError("answer is not text")
    if len(text) > MAX_ANSWER_CHARS:
        raise ParseError(f"answer longer than {MAX_ANSWER_CHARS} characters")
    if any(not (ch.isprintable() or ch in "\n\t\r") for ch in text):
        raise ParseError("answer contains control characters (for example a null byte)")
    depth = max_depth = 0
    for ch in text:                        # counts brackets inside strings too: only ever stricter
        if ch in "[{":
            depth += 1
            max_depth = max(max_depth, depth)
        elif ch in "]}":
            depth -= 1
    if max_depth > MAX_DEPTH:
        raise ParseError(f"nesting deeper than {MAX_DEPTH}")


def parse_answer(text, facts):
    """Parse a model's JSON answer. Any failure at all becomes ParseError (score 0)."""
    check_limits(text)
    try:
        data = json.loads(text)
        if not isinstance(data, list) or not data or len(data) > MAX_RULES:
            raise ParseError(f"answer must be a list of 1 to {MAX_RULES} rules")
        return parse_rules(data, facts)
    except ParseError:
        raise
    except BaseException as e:
        if isinstance(e, KeyboardInterrupt):
            raise
        raise ParseError(f"could not parse ({type(e).__name__})")
